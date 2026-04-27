import requests
import streamlit as st

API_URL = "http://localhost:8000"

def login_user(email, password):
    try:
        data = {"username": email, "password": password}
        response = requests.post(f"{API_URL}/token", data=data)
        if response.status_code == 200:
            return response.json()
        elif response.status_code in [401, 403]:
            return {"error": response.json().get("detail", "Invalid credentials or server error.")}
        return None
    except:
        return None

def forgot_password(email):
    try:
        data = {"email": email}
        response = requests.post(f"{API_URL}/forgot-password", data=data)
        if response.status_code == 200:
            return True, response.json().get("msg", "")
        return False, response.json().get("detail", "Error")
    except:
        return False, "Connection error"

def reset_password(email, otp, new_password):
    try:
        data = {"email": email, "otp": otp, "new_password": new_password}
        response = requests.post(f"{API_URL}/reset-password", data=data)
        if response.status_code == 200:
            return True, response.json().get("msg", "")
        return False, response.json().get("detail", "Error")
    except:
        return False, "Connection error"

def send_otp(email):
    try:
        data = {"email": email}
        response = requests.post(f"{API_URL}/send-verification-otp", data=data)
        if response.status_code == 200:
            return True
        return False
    except:
        return False

def verify_otp(email, otp):
    try:
        data = {"email": email, "otp": otp}
        response = requests.post(f"{API_URL}/verify-otp", data=data)
        if response.status_code == 200:
            return True
        return False
    except:
        return False

def register_user(email, password, name, role, company_proof="", admin_secret=""):
    try:
        data = {"email": email, "password": password, "name": name, "role": role, "company_proof": company_proof, "admin_secret": admin_secret}
        response = requests.post(f"{API_URL}/register", data=data)
        if response.status_code == 200:
            return response.json()
        return None
    except:
        return None

def register_google_user(email, name, role, company_proof="", admin_secret=""):
    try:
        data = {"email": email, "name": name, "role": role, "company_proof": company_proof, "admin_secret": admin_secret}
        response = requests.post(f"{API_URL}/register_google", data=data)
        if response.status_code == 200:
            return response.json()
        return None
    except:
        return None

def upload_resume(token, file):
    headers = {"Authorization": f"Bearer {token}"}
    files = {"file": file}
    response = requests.post(f"{API_URL}/upload_resume", headers=headers, files=files)
    return response.json()

def fetch_jobs():
    try:
        response = requests.get(f"{API_URL}/jobs")
        return response.json()
    except:
        return []

def post_job(token, title, company, description, hiring_type="minimal", cutoff_score=0, openings=1):
    headers = {"Authorization": f"Bearer {token}"}
    data = {"title": title, "company": company, "description": description, "hiring_type": hiring_type, "cutoff_score": cutoff_score, "openings": openings}
    response = requests.post(f"{API_URL}/post_job", headers=headers, data=data)
    return response.json()

def match_job(token, job_id):
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{API_URL}/match_job/{job_id}", headers=headers)
    if response.status_code == 200:
        return response.json()
    return None

def fetch_job_matches(token, job_id):
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{API_URL}/job_matches/{job_id}", headers=headers)
    if response.status_code == 200:
        return response.json()
    return []

def update_candidate_status_for_job(token, job_id, resume_id, status):
    headers = {"Authorization": f"Bearer {token}"}
    data = {"job_id": job_id, "resume_id": resume_id, "status": status}
    response = requests.post(f"{API_URL}/update_application_status", headers=headers, data=data)
    return response.status_code == 200

def apply_for_job(token, job_id, score):
    headers = {"Authorization": f"Bearer {token}"}
    data = {"job_id": job_id, "score": score}
    response = requests.post(f"{API_URL}/apply_job", headers=headers, data=data)
    if response.status_code == 200:
        return response.json()
    return None

def get_current_resume(token):
    headers = {"Authorization": f"Bearer {token}"}
    try:
        response = requests.get(f"{API_URL}/get_resume", headers=headers)
        if response.status_code == 200:
            return response.json()
    except:
        pass
    return {"has_resume": False}

def fetch_application_status(token, job_id):
    headers = {"Authorization": f"Bearer {token}"}
    try:
        response = requests.get(f"{API_URL}/application_status/{job_id}", headers=headers)
        if response.status_code == 200:
            return response.json().get("status")
    except:
        pass
    return None
    
def analyze_sample_job(token, description):
    headers = {"Authorization": f"Bearer {token}"}
    data = {"description": description}
    response = requests.post(f"{API_URL}/analyze_sample_job", headers=headers, data=data)
    if response.status_code == 200:
        return response.json()
    return None

def generate_cover_letter_preview(token, company, title, description, style, hiring_manager=None, phone=None, city=None):
    headers = {"Authorization": f"Bearer {token}"}
    data = {
        "company_name": company,
        "job_title": title,
        "job_description": description,
        "template_style": style,
        "hiring_manager": hiring_manager,
        "phone": phone,
        "city": city
    }
    response = requests.post(f"{API_URL}/generate_cover_letter", headers=headers, data=data)
    if response.status_code == 200:
        return response.json().get("content")
    return None

def download_cover_letter_docx(token, body_paragraphs, company, title, style="Standard", hiring_manager=None, phone=None, city=None):
    headers = {"Authorization": f"Bearer {token}"}
    data = {
        "body_paragraphs": body_paragraphs,
        "company_name": company, 
        "job_title": title,
        "template_style": style,
        "hiring_manager": hiring_manager,
        "phone": phone,
        "city": city
    }
    try:
        response = requests.post(f"{API_URL}/download_cover_letter", headers=headers, data=data)
        if response.status_code == 200:
            return response.content
    except Exception as e:
        print(f"Error downloading cover letter: {e}")
    return None
import json

def start_interview(token, focus_skill=None):
    headers = {"Authorization": f"Bearer {token}"}
    data = {"focus_skill": focus_skill} if focus_skill else {}
    try:
        response = requests.post(f"{API_URL}/interview/start", headers=headers, data=data)
        if response.status_code == 200:
            return response.json()
    except:
        pass
    return None

def process_interview_turn(token, audio_bytes=None, history=None, text=None):
    headers = {"Authorization": f"Bearer {token}"}
    files = None
    if audio_bytes:
        files = {"audio": ("audio.wav", audio_bytes, "audio/wav")}
    
    data = {"history": json.dumps(history or [])}
    if text is not None:
        data["text"] = text
        
    try:
        response = requests.post(
            f"{API_URL}/interview/process_turn", 
            headers=headers, 
            files=files, 
            data=data
        )
        if response.status_code == 200:
            return response.json()
    except Exception as e:
        print(e)
    return None

def get_interview_feedback(token, history):
    headers = {"Authorization": f"Bearer {token}"}
    data = {"history": json.dumps(history)}
    try:
        response = requests.post(f"{API_URL}/interview/feedback", headers=headers, data=data)
        if response.status_code == 200:
            return response.json().get("feedback")
    except:
        pass
    return "Feedback unavailable."


# ============================================================
# 🤖 ADVANCED AI FEATURES - Skill Enhancement Utils
# ============================================================

def get_related_skills(token):
    """Fetch related/suggested skills based on resume skills."""
    headers = {"Authorization": f"Bearer {token}"}
    try:
        response = requests.post(f"{API_URL}/get_related_skills", headers=headers)
        if response.status_code == 200:
            return response.json()
    except:
        pass
    return {"resume_skills": [], "suggested_skills": {}}

def enhanced_match_job(token, job_id, additional_skills=None, confirmed_missing_skills=None):
    """Enhanced job matching with additional skills and bonus scoring."""
    headers = {"Authorization": f"Bearer {token}"}
    data = {
        "additional_skills": json.dumps(additional_skills or []),
        "confirmed_missing_skills": json.dumps(confirmed_missing_skills or [])
    }
    try:
        response = requests.post(f"{API_URL}/enhanced_match_job/{job_id}", headers=headers, data=data)
        if response.status_code == 200:
            return response.json()
    except:
        pass
    return None

def enhanced_analyze_sample_job(token, description, additional_skills=None, confirmed_missing_skills=None):
    """Enhanced sample JD analysis with additional skills."""
    headers = {"Authorization": f"Bearer {token}"}
    data = {
        "description": description,
        "additional_skills": json.dumps(additional_skills or []),
        "confirmed_missing_skills": json.dumps(confirmed_missing_skills or [])
    }
    try:
        response = requests.post(f"{API_URL}/enhanced_analyze_sample_job", headers=headers, data=data)
        if response.status_code == 200:
            return response.json()
    except:
        pass
    return None

def generate_jd(token, title, company, skills, seniority):
    """Hits the backend to generate a JD via AI."""
    headers = {"Authorization": f"Bearer {token}"}
    data = {"title": title, "company": company, "skills": skills, "seniority": seniority}
    try:
        response = requests.post(f"{API_URL}/generate_jd", headers=headers, data=data)
        if response.status_code == 200:
            return response.json().get("description")
    except:
        pass
    return None

def generate_ats_resume(token, job_id=None, role_title="Software Engineer", job_skills=None, missing_skills_confirmed=None):
    """Calls backend to generate an ATS-optimized resume via AI."""
    headers = {"Authorization": f"Bearer {token}"}
    data = {
        "role_title": role_title,
        "job_skills": json.dumps(job_skills or []),
        "missing_skills_confirmed": json.dumps(missing_skills_confirmed or []),
    }
    if job_id is not None:
        data["job_id"] = job_id
    try:
        response = requests.post(f"{API_URL}/generate_ats_resume", headers=headers, data=data)
        if response.status_code == 200:
            return response.json().get("content")
    except Exception as e:
        print(f"generate_ats_resume error: {e}")
    return None

# ============================================================
# 🛡️ ADMIN FEATURES
# ============================================================

def fetch_admin_recruiters():
    try:
        response = requests.get(f"{API_URL}/admin/recruiters")
        if response.status_code == 200:
            return response.json()
    except:
        pass
    return []

def verify_recruiter(user_id):
    try:
        response = requests.post(f"{API_URL}/admin/recruiters/{user_id}/verify")
        if response.status_code == 200:
            return True
    except:
        pass
    return False

def ban_recruiter(user_id):
    try:
        response = requests.post(f"{API_URL}/admin/recruiters/{user_id}/ban")
        if response.status_code == 200:
            return True
    except:
        pass
    return False
