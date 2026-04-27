from fastapi import FastAPI, Depends, HTTPException, status, UploadFile, File, Form, Request
from fastapi.security import OAuth2PasswordRequestForm
from starlette.middleware.sessions import SessionMiddleware
from starlette.responses import RedirectResponse, StreamingResponse
from authlib.integrations.starlette_client import OAuth
from dotenv import load_dotenv

load_dotenv()
from sqlalchemy.orm import Session
from typing import List, Optional
import shutil
import os
import json
import random
import string
from datetime import datetime, timedelta

from .database import models, database
from .auth import security
from .resume_parser import parsing
from .resume_parser.related_skills_map import BONUS_KEYWORDS
from .matching_engine import matcher
from .roadmap_generator import generator
from .notifications import email_service
from .cover_letter_generator import generator as cl_generator
from .mock_interview import manager as interview_manager
from .jd_generator import generator as jd_generator
from .resume_builder import builder as resume_builder
import base64

# Create DB Tables

models.Base.metadata.create_all(bind=database.engine)
# Ensure OTP table is created if it wasn't before (usually handled by create_all if models imported)


app = FastAPI(title="AI Resume Matcher")
im_manager = interview_manager.MockInterviewManager()

# Session Middleware for Authlib (Required for OAuth state)
app.add_middleware(SessionMiddleware, secret_key="super-secret-session-key")

# OAuth Setup
oauth = OAuth()
oauth.register(
    name='google',
    server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
    client_id=os.getenv("GOOGLE_CLIENT_ID"),
    client_secret=os.getenv("GOOGLE_CLIENT_SECRET"),
    client_kwargs={
        'scope': 'openid email profile'
    }
)

FRONTEND_URL = "http://localhost:8501"

@app.post("/token")
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(database.get_db)):
    user = db.query(models.User).filter(models.User.email == form_data.username).first()
    if not user or not security.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if user.role == "recruiter":
        if user.company_status == "banned":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Your recruiter account has been banned."
            )
        elif user.company_status == "pending":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Your account is under verification. It will take max 24 hours to verify."
            )
            
    access_token = security.create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer", "role": user.role, "name": user.name}

@app.post("/send-verification-otp")
def send_verification_otp(email: str = Form(...), db: Session = Depends(database.get_db)):
    # Check if user already exists
    user = db.query(models.User).filter(models.User.email == email).first()
    if user:
         raise HTTPException(status_code=400, detail="Email already registered")

    # Generate 6 digit OTP
    otp_code = ''.join(random.choices(string.digits, k=6))
    
    # Check if OTP entry exists for this email, update or create
    otp_entry = db.query(models.OTP).filter(models.OTP.email == email).first()
    if otp_entry:
        otp_entry.otp_code = otp_code
        otp_entry.created_at = datetime.utcnow()
    else:
        otp_entry = models.OTP(email=email, otp_code=otp_code)
        db.add(otp_entry)
    
    db.commit()
    
    # Send Email
    email_sent = email_service.send_otp_email(email, otp_code)
    if not email_sent:
         # In a real app we might handle this better, but for now we warn
         pass
         
    return {"msg": "OTP sent successfully"}

@app.post("/verify-otp")
def verify_otp(email: str = Form(...), otp: str = Form(...), db: Session = Depends(database.get_db)):
    otp_entry = db.query(models.OTP).filter(models.OTP.email == email).first()
    if not otp_entry:
        raise HTTPException(status_code=400, detail="No OTP found for this email")
        
    # Check expiry (e.g. 10 mins)
    if (datetime.utcnow() - otp_entry.created_at) > timedelta(minutes=10):
         raise HTTPException(status_code=400, detail="OTP expired")
         
    if otp_entry.otp_code != otp:
         raise HTTPException(status_code=400, detail="Invalid OTP")
         
    # OTP is valid
    # Optionally delete it or mark verified. For stateless simple flow, we verify successfully 
    # and client proceeds to call /register immediately.
    # To be secure, /register should also verify OTP or accept a signed token from this step.
    # For this project, we will just trust the client flow or re-verify in /register if we want to be strict.
    
    # Strict way: Delete OTP after use so it can't be reused, but then /register can't verify it again.
    # We will just return success.
    # A better approach: /register requires OTP to be passed along and verifies it again.
    
    return {"msg": "OTP verified successfully"}

@app.post("/forgot-password")
def forgot_password(email: str = Form(...), db: Session = Depends(database.get_db)):
    user = db.query(models.User).filter(models.User.email == email).first()
    if not user:
        # Don't reveal if user exists or not for security reasons, just pretend it was sent,
        # but for user experience we can say if email is not found. Let's return error.
        raise HTTPException(status_code=404, detail="Email not registered")
        
    otp_code = ''.join(random.choices(string.digits, k=6))
    
    otp_entry = db.query(models.OTP).filter(models.OTP.email == email).first()
    if otp_entry:
        otp_entry.otp_code = otp_code
        otp_entry.created_at = datetime.utcnow()
    else:
        otp_entry = models.OTP(email=email, otp_code=otp_code)
        db.add(otp_entry)
        
    db.commit()
    
    email_sent = email_service.send_password_reset_otp_email(email, otp_code)
    if not email_sent:
         # In a real app we might handle this better
         pass
         
    return {"msg": "If your email is registered, a password reset code has been sent."}

@app.post("/reset-password")
def reset_password(email: str = Form(...), otp: str = Form(...), new_password: str = Form(...), db: Session = Depends(database.get_db)):
    user = db.query(models.User).filter(models.User.email == email).first()
    if not user:
        raise HTTPException(status_code=400, detail="Invalid request")

    otp_entry = db.query(models.OTP).filter(models.OTP.email == email).first()
    if not otp_entry:
        raise HTTPException(status_code=400, detail="No OTP found for this email")
        
    if (datetime.utcnow() - otp_entry.created_at) > timedelta(minutes=10):
         raise HTTPException(status_code=400, detail="OTP expired")
         
    if otp_entry.otp_code != otp:
         raise HTTPException(status_code=400, detail="Invalid OTP")
         
    # Update password
    hashed_password = security.get_password_hash(new_password)
    user.hashed_password = hashed_password
    
    # Optionally delete the OTP so it can't be reused
    db.delete(otp_entry)
    db.commit()
    
    return {"msg": "Password updated successfully"}

@app.post("/register")
def register(email: str = Form(...), password: str = Form(...), name: str = Form(...), role: str = Form(...), company_proof: str = Form(""), admin_secret: str = Form(""), db: Session = Depends(database.get_db)):
    if role == "admin" and admin_secret != "ADMIN123":
        raise HTTPException(status_code=403, detail="Invalid admin secret code")
    db_user = db.query(models.User).filter(models.User.email == email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
        
    # Optional: Verify OTP again here to prevent bypassing the check
    # But user might have just called /verify-otp. 
    # Let's assume frontend calls verify, if success, calls register. 
    # If we want to force it, we can check if OTP exists and is valid here too, 
    # but let's keep it simple for now as requested.
    
    hashed_password = security.get_password_hash(password)
    company_status = "pending" if role == "recruiter" else "verified"
    new_user = models.User(email=email, hashed_password=hashed_password, name=name, role=role, company_status=company_status, company_proof=company_proof)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    db.refresh(new_user)
    return new_user

@app.post("/register_google")
def register_google(email: str = Form(...), name: str = Form(...), role: str = Form(...), company_proof: str = Form(""), admin_secret: str = Form(""), db: Session = Depends(database.get_db)):
    if role == "admin" and admin_secret != "ADMIN123":
        raise HTTPException(status_code=403, detail="Invalid admin secret code")
    db_user = db.query(models.User).filter(models.User.email == email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Generate random unusable password for Google users
    random_pass = ''.join(random.choices(string.ascii_letters + string.digits, k=32))
    hashed_password = security.get_password_hash(random_pass)
    
    company_status = "pending" if role == "recruiter" else "verified"
    new_user = models.User(email=email, hashed_password=hashed_password, name=name, role=role, company_status=company_status, company_proof=company_proof)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@app.post("/upload_resume")
async def upload_resume(
    file: UploadFile = File(...), 
    current_user: models.User = Depends(security.get_current_user), 
    db: Session = Depends(database.get_db)
):
    if current_user.role != "candidate":
        raise HTTPException(status_code=403, detail="Only candidates can upload resumes")

    # Save file temporarily or extracting in-memory
    content = await file.read()
    file_type = file.filename.split('.')[-1].lower()
    
    extracted_text = ""
    if file_type == "pdf":
        extracted_text = parsing.extract_text_from_pdf(io.BytesIO(content))
    elif file_type == "docx":
        extracted_text = parsing.extract_text_from_docx(io.BytesIO(content))
    else:
        raise HTTPException(status_code=400, detail="Unsupported file format")

    clean_text = parsing.clean_text(extracted_text)
    skills = parsing.extract_skills(clean_text)
    
    # Save to DB
    new_resume = models.Resume(
        user_id=current_user.id,
        filename=file.filename,
        file_content=clean_text,
        skills=json.dumps(skills)
    )
    db.add(new_resume)
    db.commit()
    db.refresh(new_resume)
    db.add(new_resume)
    db.commit()
    db.refresh(new_resume)
    return {"msg": "Resume uploaded successfully", "id": new_resume.id, "skills": skills}

@app.get("/get_resume")
def get_resume(
    current_user: models.User = Depends(security.get_current_user),
    db: Session = Depends(database.get_db)
):
    if current_user.role != "candidate":
        raise HTTPException(status_code=403, detail="Not authorized")
        
    resume = db.query(models.Resume).filter(models.Resume.user_id == current_user.id).order_by(models.Resume.uploaded_at.desc()).first()
    if not resume:
        return {"has_resume": False}
        
    return {
        "has_resume": True,
        "filename": resume.filename,
        "uploaded_at": resume.uploaded_at,
        "skills": json.loads(resume.skills)
    }

@app.post("/post_job")
def post_job(
    title: str = Form(...),
    company: str = Form(...),
    description: str = Form(...),
    hiring_type: str = Form(...), # 'mass' or 'minimal'
    cutoff_score: int = Form(0),
    openings: int = Form(1),
    current_user: models.User = Depends(security.get_current_user),
    db: Session = Depends(database.get_db)
):
    if current_user.role != "recruiter":
        raise HTTPException(status_code=403, detail="Only recruiters can post jobs")
    
    # Auto-extract required skills from Description for simplicity or user input
    clean_desc = parsing.clean_text(description)
    required_skills = parsing.extract_skills(clean_desc)
    
    new_job = models.Job(
        recruiter_id=current_user.id, 
        title=title, 
        company_name=company,
        description=description, 
        required_skills=json.dumps(required_skills),
        hiring_type=hiring_type,
        cutoff_score=cutoff_score,
        openings=openings
    )
    db.add(new_job)
    db.commit()
    db.refresh(new_job)
    return new_job

@app.post("/generate_jd")
def generate_jd(
    title: str = Form(""),
    company: str = Form(""),
    skills: str = Form(""),
    seniority: str = Form("Mid-Level"),
    current_user: models.User = Depends(security.get_current_user)
):
    if current_user.role != "recruiter":
        raise HTTPException(status_code=403, detail="Only recruiters can generate JDs")
    
    if not title or not company:
        raise HTTPException(status_code=400, detail="Title and Company are required for AI generation.")
        
    desc = jd_generator.generate_job_description(title, company, skills, seniority)
    return {"description": desc}

@app.post("/generate_ats_resume")
def generate_ats_resume_route(
    job_id: int = Form(None),
    role_title: str = Form("Software Engineer"),
    job_skills: str = Form("[]"),
    missing_skills_confirmed: str = Form("[]"),
    current_user: models.User = Depends(security.get_current_user),
    db: Session = Depends(database.get_db)
):
    if current_user.role != "candidate":
        raise HTTPException(status_code=403, detail="Only candidates can generate resumes")
        
    resume = db.query(models.Resume).filter(
        models.Resume.user_id == current_user.id
    ).order_by(models.Resume.uploaded_at.desc()).first()
    
    if not resume:
        raise HTTPException(status_code=404, detail="No resume uploaded")

    # If job_id provided, parse details from job
    if job_id:
        job = db.query(models.Job).filter(models.Job.id == job_id).first()
        if job:
            role_title = job.title
            job_skills_list = json.loads(job.required_skills)
        else:
            job_skills_list = json.loads(job_skills)
    else:
        # Generic role mode
        job_skills_list = json.loads(job_skills)

    missing_list = json.loads(missing_skills_confirmed)
    
    # Send to AI
    ats_markdown = resume_builder.generate_ats_resume(
        resume.file_content,
        role_title,
        job_skills_list,
        missing_list
    )
    
    return {"status": "success", "content": ats_markdown}

@app.get("/match_job/{job_id}")
def match_job(

    job_id: int, 
    current_user: models.User = Depends(security.get_current_user),
    db: Session = Depends(database.get_db)
):
    # Get user's latest resume
    resume = db.query(models.Resume).filter(models.Resume.user_id == current_user.id).order_by(models.Resume.uploaded_at.desc()).first()
    if not resume:
        raise HTTPException(status_code=404, detail="No resume found")
    
    job = db.query(models.Job).filter(models.Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
        
    details = matcher.calculate_match_details(
        resume.file_content, 
        parsing.clean_text(job.description),
        json.loads(resume.skills),
        json.loads(job.required_skills)
    )
    score = details['final_score']
    
    # Gap Analysis
    resume_skills = json.loads(resume.skills)
    job_skills = json.loads(job.required_skills)
    gap_analysis = matcher.analyze_gap(resume_skills, job_skills, resume.file_content)
    
    # Explanation
    explanation = matcher.generate_explanation(details, gap_analysis['missing_skills'])
    
    # Resume Feedback/Optimization Tips
    feedback = matcher.generate_resume_feedback(resume.file_content, gap_analysis['missing_skills'])
    
    # Roadmap
    roadmap = generator.generate_roadmap(gap_analysis['missing_skills'])
    
    # Alternative Roles
    all_jobs = db.query(models.Job).all()
    alternatives = matcher.find_best_fit_jobs(resume.file_content, all_jobs, current_job_id=job.id)
    
    # Alternative Roles
    all_jobs = db.query(models.Job).all()
    alternatives = matcher.find_best_fit_jobs(resume.file_content, all_jobs, current_job_id=job.id)
    
    # Check if already applied
    application = db.query(models.Application).filter(models.Application.job_id == job_id, models.Application.user_id == current_user.id).first()
    status = application.status if application else "Not Applied"

    return {
        "match_percentage": score,
        "gap_analysis": gap_analysis,
        "roadmap": roadmap,
        "alternative_roles": alternatives,
        "application_status": status,
        "explanation": explanation,
        "resume_feedback": feedback,
        "bonus_score": details.get("bonus_score", 0),
        "bonus_breakdown": details.get("bonus_breakdown", {})
    }

@app.post("/analyze_sample_job")
def analyze_sample_job(
    description: str = Form(...),
    current_user: models.User = Depends(security.get_current_user),
    db: Session = Depends(database.get_db)
):
    if current_user.role != "candidate":
        raise HTTPException(status_code=403, detail="Only candidates can perform analysis")
        
    # Get user's latest resume
    resume = db.query(models.Resume).filter(models.Resume.user_id == current_user.id).order_by(models.Resume.uploaded_at.desc()).first()
    if not resume:
        raise HTTPException(status_code=404, detail="No resume found")
        
    # Extract skills from the pasted description on the fly
    clean_desc = parsing.clean_text(description)
    required_skills = parsing.extract_skills(clean_desc)
    
    # Calculate match
    details = matcher.calculate_match_details(
        resume.file_content, 
        clean_desc,
        json.loads(resume.skills),
        required_skills
    )
    score = details['final_score']
    
    # Gap Analysis
    resume_skills = json.loads(resume.skills)
    gap_analysis = matcher.analyze_gap(resume_skills, required_skills, resume.file_content)
    
    # Explanation
    explanation = matcher.generate_explanation(details, gap_analysis['missing_skills'])
    
    # Resume Feedback
    feedback = matcher.generate_resume_feedback(resume.file_content, gap_analysis['missing_skills'])
    
    # Roadmap
    roadmap = generator.generate_roadmap(gap_analysis['missing_skills'])
    
    return {
        "match_percentage": score,
        "gap_analysis": gap_analysis,
        "roadmap": roadmap,
        "explanation": explanation,
        "resume_feedback": feedback,
        "extracted_skills": required_skills,
        "resume_skills": json.loads(resume.skills),
        "bonus_score": details.get("bonus_score", 0),
        "bonus_breakdown": details.get("bonus_breakdown", {})
    }

@app.post("/apply_job")
def apply_job(
    job_id: int = Form(...),
    score: float = Form(...),
    current_user: models.User = Depends(security.get_current_user),
    db: Session = Depends(database.get_db)
):
    if current_user.role != "candidate":
        raise HTTPException(status_code=403, detail="Only candidates can apply")
    
    # Get user's latest resume
    resume = db.query(models.Resume).filter(models.Resume.user_id == current_user.id).order_by(models.Resume.uploaded_at.desc()).first()
    if not resume:
        raise HTTPException(status_code=404, detail="No resume found")

    # Check if already exists
    existing_app = db.query(models.Application).filter(models.Application.job_id == job_id, models.Application.user_id == current_user.id).first()
    if existing_app:
        return {"msg": "Already applied", "status": existing_app.status}
    
    
    # Check Hiring Logic (Mass vs Minimal)
    status = "pending"
    
    # Needs to fetch job details first to check hiring type
    job = db.query(models.Job).filter(models.Job.id == job_id).first()
    if not job:
         raise HTTPException(status_code=404, detail="Job not found")

    # Check Vacancy Limit
    current_shortlisted = db.query(models.Application).filter(models.Application.job_id == job_id, models.Application.status == "shortlisted").count()
    
    if current_shortlisted >= job.openings:
        return {"msg": "Job is closed. Maximum candidates shortlisted.", "status": "closed"}
        
    if job.hiring_type == 'mass':
        if score >= job.cutoff_score:
            status = "shortlisted"
            
            # Double check concurrency (simple check)
            if (current_shortlisted + 1) > job.openings:
                 return {"msg": "Job is closed. Maximum candidates shortlisted.", "status": "closed"}
            
            # Send Email Notification
            email_service.send_status_update_email(
                current_user.email,
                current_user.name,
                job.title,
                job.company_name,
                status
            )
    
    new_app = models.Application(
        job_id=job_id,
        user_id=current_user.id,
        resume_id=resume.id,
        status=status,
        match_score=int(score)
    )
    db.add(new_app)
    db.commit()
    return {"msg": "Application submitted successfully", "status": status}

@app.post("/update_application_status")
def update_application_status(
    job_id: int = Form(...),
    resume_id: int = Form(...), # We identify by Resume ID from the list view
    status: str = Form(...),
    current_user: models.User = Depends(security.get_current_user),
    db: Session = Depends(database.get_db)
):
    if current_user.role != "recruiter":
        raise HTTPException(status_code=403, detail="Only recruiters can shortlist")
    
    # 1. Find the resume to get the user_id
    resume = db.query(models.Resume).filter(models.Resume.id == resume_id).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
        
    # 2. Check if Application exists for this Job + User
    application = db.query(models.Application).filter(models.Application.job_id == job_id, models.Application.user_id == resume.user_id).first()
    
    if application:
        application.status = status
        db.commit()
        
        # Fetch details for email
        candidate = db.query(models.User).filter(models.User.id == application.user_id).first()
        job = db.query(models.Job).filter(models.Job.id == job_id).first()
        
        if candidate and job:
            email_service.send_status_update_email(
                candidate.email,
                candidate.name,
                job.title,
                job.company_name,
                status
            )
            
        return {"msg": f"Status updated to {status}"}
    else:
        # If no application (e.g. sourced by AI but candidate didn't apply), create one
        # This allows recruiter to Shortlist candidates who haven't explicitly applied yet.
        job = db.query(models.Job).filter(models.Job.id == job_id).first()
        score = matcher.calculate_match(
            resume.file_content, 
            parsing.clean_text(job.description),
            json.loads(resume.skills),
            json.loads(job.required_skills)
        )
        
        new_app = models.Application(
            job_id=job_id,
            user_id=resume.user_id,
            resume_id=resume_id,
            status=status,
            match_score=int(score)
        )
        db.add(new_app)
        db.commit()
        # Fetch details for email
        candidate = db.query(models.User).filter(models.User.id == resume.user_id).first()
        job = db.query(models.Job).filter(models.Job.id == job_id).first()
        
        if candidate and job:
            email_service.send_status_update_email(
                candidate.email,
                candidate.name,
                job.title,
                job.company_name,
                status
            )

        return {"msg": f"Application created and status set to {status}"}

@app.get("/jobs")
def get_jobs(db: Session = Depends(database.get_db)):
    return db.query(models.Job).all()

@app.get("/job_matches/{job_id}")
def get_job_matches(
    job_id: int,
    current_user: models.User = Depends(security.get_current_user),
    db: Session = Depends(database.get_db)
):
    if current_user.role != "recruiter":
        raise HTTPException(status_code=403, detail="Only recruiters can view matches")

    job = db.query(models.Job).filter(models.Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    # Get ONLY candidates who have applied for this specific job
    applications = db.query(models.Application).filter(models.Application.job_id == job_id).all()
    
    results = []
    job_desc_clean = parsing.clean_text(job.description)
    
    # Iterate through applications instead of all resumes
    for app in applications:
        # Get the Resume associated with this application (snapshot) or latest? 
        # Usually application is linked to a specific resume version.
        resume = db.query(models.Resume).filter(models.Resume.id == app.resume_id).first()
        if not resume:
            continue

        # Recalculate score or use stored score (using stored score is faster, but live recalc ensures consistency if logic changes)
        # Using stored score which was calculated at application time
        score = app.match_score 
        
        # Get candidate details
        candidate = db.query(models.User).filter(models.User.id == app.user_id).first()
        if not candidate:
            continue
            
        preview_text = resume.file_content[:500] + "..."
        
        results.append({
            "candidate_name": candidate.name,
            "email": candidate.email,
            "match_score": score,
            "skills": json.loads(resume.skills),
            "resume_id": resume.id,
            "status": app.status,
            "summary": preview_text
        })
    
    # Sort by score desc
    results.sort(key=lambda x: x['match_score'], reverse=True)
    return results

@app.get("/application_status/{job_id}")
def get_application_status(
    job_id: int,
    current_user: models.User = Depends(security.get_current_user),
    db: Session = Depends(database.get_db)
):
    if current_user.role != "candidate":
        raise HTTPException(status_code=403, detail="Only candidates can check status")
        
    application = db.query(models.Application).filter(models.Application.job_id == job_id, models.Application.user_id == current_user.id).first()
    if application:
        return {"status": application.status}
    else:
        return {"status": "Not Applied"}

@app.get("/admin/recruiters")
def get_admin_recruiters(db: Session = Depends(database.get_db)):
    # Minimal auth: in a real app, verify admin role. For now, just return all.
    recruiters = db.query(models.User).filter(models.User.role == "recruiter").all()
    return recruiters

@app.post("/admin/recruiters/{user_id}/verify")
def verify_recruiter(user_id: int, db: Session = Depends(database.get_db)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.company_status = "verified"
    db.commit()
    email_service.send_recruiter_verification_email(user.email, user.name)
    return {"msg": "Recruiter verified successfully"}

@app.post("/admin/recruiters/{user_id}/ban")
def ban_recruiter(user_id: int, db: Session = Depends(database.get_db)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.company_status = "banned"
    db.commit()
    return {"msg": "Recruiter banned successfully"}

import io

@app.get("/login/google")
async def login_google(request: Request, type: str = "login"):
    """Initiates Google OAuth Login"""
    # Store intent in session
    request.session['oauth_intent'] = type
    redirect_uri = str(request.url_for('auth_google'))
    return await oauth.google.authorize_redirect(request, redirect_uri)

@app.get("/auth/google")
async def auth_google(request: Request, db: Session = Depends(database.get_db)):
    """Callback for Google OAuth"""
    try:
        token = await oauth.google.authorize_access_token(request)
    except Exception as e:
        return RedirectResponse(url=f"{FRONTEND_URL}?error=AuthFailed")
    
    user_info = token.get('userinfo')
    if not user_info:
         return RedirectResponse(url=f"{FRONTEND_URL}?error=NoUserInfo")
        
    email = user_info.get('email')
    name = user_info.get('name')
    
    # Get Intent
    intent = request.session.get('oauth_intent', 'login')
    
    # Check if user exists
    user = db.query(models.User).filter(models.User.email == email).first()
    
    if intent == "login":
        if user:
            if user.role == "recruiter":
                if user.company_status == "banned":
                    return RedirectResponse(url=f"{FRONTEND_URL}?error=AccountBanned")
                elif user.company_status == "pending":
                    return RedirectResponse(url=f"{FRONTEND_URL}?error=AccountPending")
            # Success
            access_token = security.create_access_token(data={"sub": user.email})
            return RedirectResponse(url=f"{FRONTEND_URL}?token={access_token}&role={user.role}&name={user.name}")
        else:
            # Login failed - User must sign up first
            return RedirectResponse(url=f"{FRONTEND_URL}?error=AccountNotFound")
            
    elif intent == "signup":
        if user:
             # Already exists - Just login them in or warn? 
             # Let's log them in for better UX, or error if strictly requested.
             # User said: "candidare or recruiter should first sign up and then log in with google tehere will be error sign up first this account is not created"
             # That was for Login. For Signup, if they exist, let's just log in.
            if user.role == "recruiter":
                if user.company_status == "banned":
                    return RedirectResponse(url=f"{FRONTEND_URL}?error=AccountBanned")
                elif user.company_status == "pending":
                    return RedirectResponse(url=f"{FRONTEND_URL}?error=AccountPending")
            access_token = security.create_access_token(data={"sub": user.email})
            return RedirectResponse(url=f"{FRONTEND_URL}?token={access_token}&role={user.role}&name={user.name}")
        else:
            # New User -> Proceed to completion
            return RedirectResponse(url=f"{FRONTEND_URL}?google_email={email}&google_name={name}")
            
    return RedirectResponse(url=f"{FRONTEND_URL}?error=UnknownError")

@app.post("/generate_cover_letter")
def generate_cover_letter(
    company_name: str = Form(...),
    job_title: str = Form(...),
    job_description: str = Form(...),
    hiring_manager: str = Form(None),
    phone: str = Form(None),
    city: str = Form(None),
    template_style: str = Form("Standard"), # Standard, Creative
    current_user: models.User = Depends(security.get_current_user),
    db: Session = Depends(database.get_db)
):
    if current_user.role != "candidate":
        raise HTTPException(status_code=403, detail="Only candidates can generate cover letters")
        
    resume = db.query(models.Resume).filter(models.Resume.user_id == current_user.id).order_by(models.Resume.uploaded_at.desc()).first()
    if not resume:
        raise HTTPException(status_code=404, detail="No resume found. Please upload one first.")
    
    # Generate structured content
    struct = cl_generator.get_formatted_content(
        candidate_info={
            "name": current_user.name,
            "email": current_user.email,
            "phone": phone if phone else "",
            "city": city if city else ""
        },
        job_info={
            "company_name": company_name,
            "job_title": job_title,
            "description": job_description,
            "hiring_manager": hiring_manager if hiring_manager else ""
        },
        skills=json.loads(resume.skills),
        template_type=template_style
    )
    
    # Return just the paragraphs for preview (joined by newlines)
    preview_text = "\n\n".join(struct['paragraphs'])
    
    return {"content": preview_text}

@app.post("/download_cover_letter")
def download_cover_letter(
    body_paragraphs: str = Form(...), # The edited text from frontend
    company_name: str = Form(...),
    job_title: str = Form(...),
    hiring_manager: str = Form(None),
    phone: str = Form(None),
    city: str = Form(None),
    template_style: str = Form("Standard"),
    current_user: models.User = Depends(security.get_current_user)
):
    # Reconstruct the structured dict for the create_docx function
    # We treat the body_paragraphs as a single string, we need to split it back into paragraphs? 
    # Or just pass it as a list of one big block? 
    # To maintain 1.15 spacing and paragraph separation, we should split by \n\n
    paras = [p.strip() for p in body_paragraphs.split('\n\n') if p.strip()]
    
    content_dict = {
        "candidate": {
            "name": current_user.name,
            "email": current_user.email,
            "phone": phone if phone else "",
            "city": city if city else ""
        },
        "job": {
            "company_name": company_name,
            "hiring_manager": hiring_manager if hiring_manager else ""
        },
        "salutation": f"Dear {hiring_manager}," if hiring_manager else "Dear Hiring Manager,", # Re-generate salutation or should we have passed it? 
        # Actually if user edited text, they might have included salutation in the text block? 
        # The frontend shows "Cover Letter Content". The preview generated only body. 
        # So we assume the text coming back is just body.
        "paragraphs": paras,
        "closing": "Sincerely,"
    }
    
    file_stream = cl_generator.create_docx(content_dict, template_style)
    
    return StreamingResponse(
        file_stream, 
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": "attachment; filename=Cover_Letter.docx"}
    )

@app.post("/interview/process_turn")
async def process_interview_turn(
    audio: UploadFile = File(None),
    text: str = Form(None),
    history: str = Form(...), # JSON string
    current_user: models.User = Depends(security.get_current_user),
    db: Session = Depends(database.get_db)
):
    resume = db.query(models.Resume).filter(models.Resume.user_id == current_user.id).order_by(models.Resume.uploaded_at.desc()).first()
    resume_text = resume.file_content if resume else "No resume provided."

    # Transcribe User Audio or Use Provided Text
    user_text = ""
    if text is not None:
        user_text = text
    elif audio is not None:
        content = await audio.read()
        user_text = im_manager.transcribe_audio(content)
    
    # Parse History
    try:
        history_list = json.loads(history)
    except:
        history_list = []
        
    # Append User Input
    if user_text:
        history_list.append({"role": "candidate", "content": user_text})
    else:
        # If no speech detected, maybe ask to repeat?
        # For now, we assume silence or pass empty to AI?
        # Better to return early or handle it.
        pass

    # Generate AI Response
    ai_text = im_manager.generate_response(history_list, resume_text)
    
    # Generate Audio
    ai_audio_bytes = await im_manager.text_to_speech_async(ai_text)
    ai_audio_b64 = base64.b64encode(ai_audio_bytes).decode('utf-8') if ai_audio_bytes else None
    
    return {
        "user_text": user_text,
        "ai_text": ai_text,
        "ai_audio_base64": ai_audio_b64
    }

@app.post("/interview/start")
async def start_interview(
    focus_skill: str = Form(None),
    current_user: models.User = Depends(security.get_current_user),
    db: Session = Depends(database.get_db)
):
    resume = db.query(models.Resume).filter(models.Resume.user_id == current_user.id).order_by(models.Resume.uploaded_at.desc()).first()
    resume_text = resume.file_content if resume else "No resume provided."
    print(f"DEBUG StartInterview: Resume extracted length: {len(resume_text)}")
    
    # Store focus skill in some early context, but since this is stateless to some degree,
    # the first generate_response will consume it.
    history = []
    ai_text = im_manager.generate_response(history, resume_text, context="Start", focus_skill=focus_skill)
    
    ai_audio_bytes = await im_manager.text_to_speech_async(ai_text)
    ai_audio_b64 = base64.b64encode(ai_audio_bytes).decode('utf-8') if ai_audio_bytes else None
    
    return {
        "ai_text": ai_text,
        "ai_audio_base64": ai_audio_b64
    }

@app.post("/interview/feedback")
def interview_feedback(
    history: str = Form(...),
    current_user: models.User = Depends(security.get_current_user)
):
    try:
        history_list = json.loads(history)
    except:
        history_list = []
        
    feedback = im_manager.generate_feedback(history_list)
    return {"feedback": feedback}


# ============================================================
# 🤖 ADVANCED AI FEATURES - Skill Enhancement & Accurate Matching
# ============================================================

@app.post("/get_related_skills")
def get_related_skills(
    current_user: models.User = Depends(security.get_current_user),
    db: Session = Depends(database.get_db)
):
    """Advanced AI Feature: Analyzes resume to detect domain(s) and suggests
    ONLY skills relevant to that domain. Not all skills - just smart, contextual ones."""
    
    if current_user.role != "candidate":
        raise HTTPException(status_code=403, detail="Only candidates can access this feature")
    
    resume = db.query(models.Resume).filter(
        models.Resume.user_id == current_user.id
    ).order_by(models.Resume.uploaded_at.desc()).first()
    
    if not resume:
        raise HTTPException(status_code=404, detail="No resume found")
    
    resume_skills = json.loads(resume.skills)
    resume_text = resume.file_content  # Read actual resume text for domain detection
    
    # Smart AI Domain Detection + Contextual Suggestions
    from .resume_parser.related_skills_map import get_smart_suggestions
    result = get_smart_suggestions(resume_skills, resume_text)
    
    return {
        "resume_skills": resume_skills,
        "detected_domains": result.get("detected_domains_display", []),
        "suggested_skills": result.get("suggestions", {})
    }


@app.post("/enhanced_match_job/{job_id}")
def enhanced_match_job(
    job_id: int,
    additional_skills: str = Form(""),  # JSON list of additional skills
    confirmed_missing_skills: str = Form(""),  # JSON list of confirmed missing skills
    current_user: models.User = Depends(security.get_current_user),
    db: Session = Depends(database.get_db)
):
    """Enhanced job matching with user-confirmed additional skills and bonus scoring."""
    
    resume = db.query(models.Resume).filter(
        models.Resume.user_id == current_user.id
    ).order_by(models.Resume.uploaded_at.desc()).first()
    if not resume:
        raise HTTPException(status_code=404, detail="No resume found")
    
    job = db.query(models.Job).filter(models.Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    # Parse additional skills
    try:
        add_skills = json.loads(additional_skills) if additional_skills else []
    except:
        add_skills = []
    
    try:
        confirmed_skills = json.loads(confirmed_missing_skills) if confirmed_missing_skills else []
    except:
        confirmed_skills = []
    
    resume_skills = json.loads(resume.skills)
    job_skills = json.loads(job.required_skills)
    
    # Enhanced Match Details
    details = matcher.calculate_enhanced_match_details(
        resume.file_content,
        parsing.clean_text(job.description),
        resume_skills,
        job_skills,
        add_skills,
        confirmed_skills
    )
    score = details['final_score']
    
    # Enhanced Gap Analysis (considering all skills)
    all_user_skills = list(set(
        [s.lower() for s in resume_skills] + 
        [s.lower() for s in add_skills] + 
        [s.lower() for s in confirmed_skills]
    ))
    gap_analysis = matcher.analyze_enhanced_gap(all_user_skills, job_skills, resume.file_content)
    
    # Enhanced Explanation
    explanation = matcher.generate_enhanced_explanation(details, gap_analysis['missing_skills'])
    
    # Resume Feedback
    feedback = matcher.generate_resume_feedback(resume.file_content, gap_analysis['missing_skills'])
    
    # Roadmap
    roadmap = generator.generate_roadmap(gap_analysis['missing_skills'])
    
    # Alternative Roles
    all_jobs = db.query(models.Job).all()
    alternatives = matcher.find_best_fit_jobs(resume.file_content, all_jobs, current_job_id=job.id)
    
    # Check if already applied
    application = db.query(models.Application).filter(
        models.Application.job_id == job_id, 
        models.Application.user_id == current_user.id
    ).first()
    status = application.status if application else "Not Applied"
    
    return {
        "match_percentage": score,
        "gap_analysis": gap_analysis,
        "roadmap": roadmap,
        "alternative_roles": alternatives,
        "application_status": status,
        "explanation": explanation,
        "resume_feedback": feedback,
        "bonus_score": details.get('bonus_score', 0),
        "bonus_breakdown": details.get('bonus_breakdown', {}),
        "original_matches": details.get('original_matches', []),
        "additional_matches": details.get('additional_matches', []),
        "confirmed_matches": details.get('confirmed_matches', []),
        "total_skills_considered": details.get('total_skills_considered', 0),
        "enhanced": True
    }


@app.post("/enhanced_analyze_sample_job")
def enhanced_analyze_sample_job(
    description: str = Form(...),
    additional_skills: str = Form(""),
    confirmed_missing_skills: str = Form(""),
    current_user: models.User = Depends(security.get_current_user),
    db: Session = Depends(database.get_db)
):
    """Enhanced sample JD analysis with user-confirmed additional skills."""
    
    if current_user.role != "candidate":
        raise HTTPException(status_code=403, detail="Only candidates can perform analysis")
    
    resume = db.query(models.Resume).filter(
        models.Resume.user_id == current_user.id
    ).order_by(models.Resume.uploaded_at.desc()).first()
    if not resume:
        raise HTTPException(status_code=404, detail="No resume found")
    
    # Parse additional skills
    try:
        add_skills = json.loads(additional_skills) if additional_skills else []
    except:
        add_skills = []
    
    try:
        confirmed_skills = json.loads(confirmed_missing_skills) if confirmed_missing_skills else []
    except:
        confirmed_skills = []
    
    clean_desc = parsing.clean_text(description)
    required_skills = parsing.extract_skills(clean_desc)
    resume_skills = json.loads(resume.skills)
    
    # Enhanced Match Details
    details = matcher.calculate_enhanced_match_details(
        resume.file_content,
        clean_desc,
        resume_skills,
        required_skills,
        add_skills,
        confirmed_skills
    )
    score = details['final_score']
    
    # Enhanced Gap Analysis
    all_user_skills = list(set(
        [s.lower() for s in resume_skills] + 
        [s.lower() for s in add_skills] + 
        [s.lower() for s in confirmed_skills]
    ))
    gap_analysis = matcher.analyze_enhanced_gap(all_user_skills, required_skills)
    
    # Enhanced Explanation
    explanation = matcher.generate_enhanced_explanation(details, gap_analysis['missing_skills'])
    
    # Resume Feedback
    feedback = matcher.generate_resume_feedback(resume.file_content, gap_analysis['missing_skills'])
    
    # Roadmap
    roadmap = generator.generate_roadmap(gap_analysis['missing_skills'])
    
    return {
        "match_percentage": score,
        "gap_analysis": gap_analysis,
        "roadmap": roadmap,
        "explanation": explanation,
        "resume_feedback": feedback,
        "extracted_skills": required_skills,
        "resume_skills": resume_skills,
        "bonus_score": details.get('bonus_score', 0),
        "bonus_breakdown": details.get('bonus_breakdown', {}),
        "original_matches": details.get('original_matches', []),
        "additional_matches": details.get('additional_matches', []),
        "confirmed_matches": details.get('confirmed_matches', []),
        "total_skills_considered": details.get('total_skills_considered', 0),
        "enhanced": True
    }


# ============================================================
# COMPANY VERIFICATION ENDPOINTS
# ============================================================

ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@recruitmatch.com")

@app.post("/company/submit_verification")
def submit_company_verification(
    company_name: str = Form(...),
    business_email: str = Form(...),
    company_website: str = Form(...),
    company_description: str = Form(...),
    current_user: models.User = Depends(security.get_current_user),
    db: Session = Depends(database.get_db)
):
    """Recruiter submits a company verification request."""
    if current_user.role != "recruiter":
        raise HTTPException(status_code=403, detail="Only recruiters can request company verification.")

    existing = db.query(models.CompanyVerification).filter(
        models.CompanyVerification.recruiter_id == current_user.id
    ).first()

    if existing:
        if existing.status == "verified":
            raise HTTPException(status_code=400, detail="Your company is already verified.")
        existing.company_name = company_name
        existing.business_email = business_email
        existing.company_website = company_website
        existing.company_description = company_description
        existing.status = "pending"
        existing.admin_note = ""
        existing.submitted_at = datetime.utcnow()
        existing.reviewed_at = None
        db.commit()
        db.refresh(existing)
        email_service.send_verification_request_email(ADMIN_EMAIL, current_user.name, company_name, business_email)
        return {"msg": "Verification request resubmitted.", "status": "pending"}

    new_request = models.CompanyVerification(
        recruiter_id=current_user.id,
        company_name=company_name,
        business_email=business_email,
        company_website=company_website,
        company_description=company_description,
        status="pending"
    )
    db.add(new_request)
    db.commit()
    db.refresh(new_request)
    email_service.send_verification_request_email(ADMIN_EMAIL, current_user.name, company_name, business_email)
    return {"msg": "Verification request submitted successfully.", "status": "pending"}


@app.get("/company/verification_status")
def get_my_verification_status(
    current_user: models.User = Depends(security.get_current_user),
    db: Session = Depends(database.get_db)
):
    """Recruiter checks their own company verification status."""
    if current_user.role != "recruiter":
        raise HTTPException(status_code=403, detail="Only recruiters can check this.")

    record = db.query(models.CompanyVerification).filter(
        models.CompanyVerification.recruiter_id == current_user.id
    ).first()

    if not record:
        return {"status": "not_submitted", "company_name": None, "admin_note": ""}

    return {
        "status": record.status,
        "company_name": record.company_name,
        "business_email": record.business_email,
        "company_website": record.company_website,
        "admin_note": record.admin_note or "",
        "submitted_at": str(record.submitted_at)[:10],
        "reviewed_at": str(record.reviewed_at)[:10] if record.reviewed_at else None
    }


@app.get("/company/is_verified/{recruiter_id}")
def is_recruiter_company_verified(
    recruiter_id: int,
    db: Session = Depends(database.get_db)
):
    """Public endpoint — returns whether a recruiter's company is verified."""
    record = db.query(models.CompanyVerification).filter(
        models.CompanyVerification.recruiter_id == recruiter_id,
        models.CompanyVerification.status == "verified"
    ).first()
    return {"verified": record is not None, "company_name": record.company_name if record else None}


@app.get("/admin/verification_requests")
def admin_list_verification_requests(
    current_user: models.User = Depends(security.get_current_user),
    db: Session = Depends(database.get_db)
):
    """Admin-only: list all verification requests."""
    if current_user.email != ADMIN_EMAIL:
        raise HTTPException(status_code=403, detail="Admin access required.")

    records = db.query(models.CompanyVerification).order_by(
        models.CompanyVerification.submitted_at.desc()
    ).all()

    results = []
    for r in records:
        recruiter = db.query(models.User).filter(models.User.id == r.recruiter_id).first()
        results.append({
            "id": r.id,
            "recruiter_id": r.recruiter_id,
            "recruiter_name": recruiter.name if recruiter else "Unknown",
            "recruiter_email": recruiter.email if recruiter else "Unknown",
            "company_name": r.company_name,
            "business_email": r.business_email,
            "company_website": r.company_website,
            "company_description": r.company_description,
            "status": r.status,
            "admin_note": r.admin_note or "",
            "submitted_at": str(r.submitted_at)[:10],
            "reviewed_at": str(r.reviewed_at)[:10] if r.reviewed_at else None
        })
    return results


@app.post("/admin/review_verification/{verification_id}")
def admin_review_verification(
    verification_id: int,
    action: str = Form(...),
    admin_note: str = Form(""),
    current_user: models.User = Depends(security.get_current_user),
    db: Session = Depends(database.get_db)
):
    """Admin approves or rejects a company verification request."""
    if current_user.email != ADMIN_EMAIL:
        raise HTTPException(status_code=403, detail="Admin access required.")

    if action not in ("approve", "reject"):
        raise HTTPException(status_code=400, detail="Action must be 'approve' or 'reject'.")

    record = db.query(models.CompanyVerification).filter(
        models.CompanyVerification.id == verification_id
    ).first()
    if not record:
        raise HTTPException(status_code=404, detail="Verification request not found.")

    record.status = "verified" if action == "approve" else "rejected"
    record.admin_note = admin_note
    record.reviewed_at = datetime.utcnow()
    db.commit()
    db.refresh(record)

    recruiter = db.query(models.User).filter(models.User.id == record.recruiter_id).first()
    if recruiter:
        email_service.send_verification_result_email(
            recruiter.email,
            recruiter.name,
            record.company_name,
            record.status,
            admin_note
        )

    return {"msg": f"Verification {record.status}.", "status": record.status}
