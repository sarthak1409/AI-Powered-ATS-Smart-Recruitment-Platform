<div align="center">

# 🧠 AI Resume Matcher & Smart Recruitment Platform
*A Next-Generation AI-powered ATS and Job Matching platform aiming to bridge the gap between Top Talent and Recruiters through intelligent automation.*

[![Python](https://img.shields.io/badge/Python-3.12+-blue.svg?logo=python&logoColor=white)](#)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-009688.svg?logo=fastapi&logoColor=white)](#)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.31+-FF4B4B.svg?logo=streamlit&logoColor=white)](#)
[![Google Gemini](https://img.shields.io/badge/Powered_by-Gemini_AI-orange.svg)](#)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](#)

</div>

---

## 📖 Overview

The **AI Resume Matcher** is a state-of-the-art recruitment platform built for Final Year Project requirements. It utilizes modern Artificial Intelligence (Google Gemini), Natural Language Processing, and a robust micro-architecture to automate, enhance, and secure the hiring workflow. 

It provides personalized, AI-driven experiences for **Candidates** (building resumes, practicing interviews, finding skill gaps) and **Recruiters** (generating Job Descriptions, screening thousands of resumes instantly, and automated matching).

---

## ✨ Features Highlight

### 🧑‍💻 For Candidates
- **AI-Powered Resume Matcher:** Upload your resume and get an instant match score against any Job Description.
- **Skill Gap Analysis & Roadmap:** Understand *why* you didn't score 100% and get an auto-generated learning roadmap to acquire missing skills.
- **ATS Resume Builder:** Restructure your resume mathematically to bypass modern Applicant Tracking Systems.
- **Cover Letter Generator:** Generate highly personalized, creative or standard cover letters tailored to a specific job in seconds.
- **Mock Interview Assistant:** Simulate a live interview with an AI agent using **audio recordings** and text, complete with feedback on your responses!

### 🏢 For Recruiters
- **Automated AI Screening & Shortlisting:** Rank hundreds of applicants based on contextual semantic matching, avoiding generic keyword-matching pitfalls.
- **JD Auto-Generator:** Input a role, seniority, and required skills, and the AI crafts a compelling Job Description instantly.
- **Mass vs Minimal Hiring Modes:** Customize hiring thresholds. Automatically fire off rejection or progression emails.

### 🔐 System & Security (Admin)
- **Role-based Access Control:** Strict segregation between Candidate, Recruiter, and Admin portals.
- **Recruiter Verification:** A dedicated flow for Admins to verify new recruiters via Company Proof before they can post jobs, preventing spam.
- **OTP & Google SSO:** Highly secure authentication powered by Email OTPs, secure token hashing, and Google OAuth.

---

## 🏗️ System Architecture & Workflow

Below is a brief visualization of the interaction flow between the Frontend, Backend, and AI systems.

```mermaid
graph TD;
    A[User UI - Streamlit] -->|REST API Calls| B(FastAPI Backend)
    B -->|User Auth / Access Tokens| C[(SQLite Database)]
    B -->|Job Data & Analytics| C
    B -->|Send Prompts / Audio| D{Google Gemini SDK}
    D -->|AI Inferences & Text| B
    B -->|SMTP Trigger| E[Email Notifications]
```

---

## 📂 Folder Structure

A clean, modular division between the UI and API logic.

```text
FINAL_YEAR_PROJECT/
├── backend/                  # FastAPI Application Logic
│   ├── auth/                 # OAuth, JWT Security & Hashing
│   ├── database/             # SQLAlchemy Models & DB Connection
│   ├── jd_generator/         # AI Job Description Generator
│   ├── matching_engine/      # Core Resume-to-Job matcher logic
│   ├── mock_interview/       # Voice/Text mock interview handling
│   ├── notifications/        # SMTP Email handling (OTPs, statuses)
│   ├── resume_builder/       # ATS Resume restructurer
│   ├── resume_parser/        # Extracting semantic data from PDFs
│   ├── roadmap_generator/    # Missing skills learning path generator
│   └── main.py               # Main API Router & Endpoints
│
├── frontend/                 # Streamlit UI Framework
│   ├── components/           # UI Modules (Admin, Auth, Candidate, Recruiter)
│   └── app.py                # Main Entry Point for User Interface
│
├── data/                     # Local data/templates
├── .env                      # Environment Variables (Ignored in Git)
├── requirements.txt          # Python Dependencies
├── test_v2.db                # SQLite Database File
└── README.md                 # Project Documentation (You are here!)
```

---

## 🛠️ Technology Stack

| Category         | Technology / Framework Used               |
|------------------|-------------------------------------------|
| **Frontend**     | Streamlit, Vanilla CSS, Material Icons    |
| **Backend**      | FastAPI, Pydantic, Python 3.12            |
| **Database**     | SQLite, SQLAlchemy (ORM)                  |
| **AI Integration**| Google Generative AI (`google.genai`)    |
| **Security**     | Passlib, Authlib, JWT Tokens              |

---

## 🚀 Installation & Setup

Follow these instructions to run the project locally on your machine.

### 1. Clone & Setup Environment
Ensure you have Python 3.10+ installed.

```bash
# Clone the repository (if applicable)
git clone <your-repo-link>
cd FINAL_YEAR_PROJECT

# Create a virtual environment
python -m venv venv

# Activate Virtual Environment (Windows)
.\venv\Scripts\activate
# For Mac/Linux: source venv/bin/activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables
Create a file named `.env` in the root folder and configure the following parameters:
```env
# Database
DATABASE_URL=sqlite:///./test_v2.db

# Authentication
SECRET_KEY=your_super_secret_key_here
GOOGLE_CLIENT_ID=your_google_id
GOOGLE_CLIENT_SECRET=your_google_secret

# AI
GEMINI_API_KEY=your_gemini_api_key_here

# Services
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SENDER_EMAIL=your_email@gmail.com
SENDER_PASSWORD=your_app_password
```

### 4. Run the Servers

You need to run both the FastAPI Backend and the Streamlit Frontend simultaneously. Open **two separate terminal windows**.

**Terminal 1 (Backend):**
```bash
python -m uvicorn backend.main:app --reload
# API runs on http://127.0.0.1:8000
```

**Terminal 2 (Frontend):**
```bash
python -m streamlit run frontend/app.py
# Web App runs on http://127.0.0.1:8501
```

---

## 👨‍💻 Administrative Setup

To utilize the Admin panel without modifying the database manually, follow the secure Admin registration flow:
1. Open the UI, navigate to **Sign Up**.
2. Verify an email address using the OTP system.
3. In the final step, change the **Account Type** to `admin`.
4. The system will ask for the **Admin Secret Key**. Use the designated secret key (Default: `ADMIN123`) to successfully secure your Admin account.

---

## 📝 License

This project is licensed under the **MIT License**. You are free to use, modify, and distribute this software, as per the terms of the License.

---

## 🤝 Author
Created with ❤️ by Sarthak Bhaskar Maddi for Academic Excellence. 
Designed and Implemented for Final Year Project requirements.
