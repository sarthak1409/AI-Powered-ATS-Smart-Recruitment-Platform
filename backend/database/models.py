from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    role = Column(String)  # 'candidate', 'recruiter', or 'admin'
    company_status = Column(String, default="verified")  # 'pending', 'verified', 'banned' - mostly for recruiters    
    company_proof = Column(String, default="")  # URL or ID to verify the company
    resumes = relationship("Resume", back_populates="owner")
    jobs_posted = relationship("Job", back_populates="recruiter")
    applications = relationship("Application", back_populates="candidate")

class Resume(Base):
    __tablename__ = "resumes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    filename = Column(String)
    file_content = Column(Text) # storing extracted text
    skills = Column(String) # JSON string or comma-separated
    match_percentage = Column(Integer, default=0)
    uploaded_at = Column(DateTime, default=datetime.utcnow)

    owner = relationship("User", back_populates="resumes")

class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    recruiter_id = Column(Integer, ForeignKey("users.id"))
    title = Column(String, index=True)
    company_name = Column(String, index=True)
    description = Column(Text)
    required_skills = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # New Fields for Mass Hiring
    hiring_type = Column(String, default="minimal") # 'minimal' or 'mass'
    cutoff_score = Column(Integer, default=0) # Only used if hiring_type is 'mass'
    openings = Column(Integer, default=1) # Vacancy count

    recruiter = relationship("User", back_populates="jobs_posted")
    applications = relationship("Application", back_populates="job")

class Application(Base):
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, ForeignKey("jobs.id"))
    user_id = Column(Integer, ForeignKey("users.id"))
    resume_id = Column(Integer, ForeignKey("resumes.id"))
    status = Column(String, default="pending") # pending, shortlisted, rejected
    match_score = Column(Integer)
    applied_at = Column(DateTime, default=datetime.utcnow)

    job = relationship("Job", back_populates="applications")
    candidate = relationship("User", back_populates="applications")
    resume = relationship("Resume")

class OTP(Base):
    __tablename__ = "otps"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, index=True)
    otp_code = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
