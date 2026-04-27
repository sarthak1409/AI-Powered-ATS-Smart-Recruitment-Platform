import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
import logging
from dotenv import load_dotenv
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Email Configuration
# You should set these environment variables or replace them with your actual credentials
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SENDER_EMAIL = os.getenv("SENDER_EMAIL", "your_email@gmail.com")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD", "your_app_password")

def send_email(to_email: str, subject: str, body: str):
    """
    Sends an email using the configured SMTP server.
    """
    if not SENDER_EMAIL or not SENDER_PASSWORD or SENDER_EMAIL == "your_email@gmail.com":
        logger.warning("Email credentials not set. Skipping email sending.")
        logger.info(f"Would have sent email to {to_email} with subject: {subject}")
        return False

    try:
        msg = MIMEMultipart()
        msg['From'] = SENDER_EMAIL
        msg['To'] = to_email
        msg['Subject'] = subject

        msg.attach(MIMEText(body, 'plain'))

        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        text = msg.as_string()
        server.sendmail(SENDER_EMAIL, to_email, text)
        server.quit()
        logger.info(f"Email sent successfully to {to_email}")
        return True
    except Exception as e:
        logger.error(f"Failed to send email: {e}")
        return False

def send_status_update_email(candidate_email: str, candidate_name: str, job_title: str, company_name: str, status: str):
    """
    Sends a tailored email to the candidate based on the new status.
    """
    subject = ""
    body = ""

    if status.lower() == "shortlisted":
        subject = f"Update on your application for {job_title}"
        body = f"""Dear {candidate_name},

We are pleased to inform you that you have been shortlisted for the position of {job_title} at {company_name}.

Our team will be in touch shortly with the next steps.

Best regards,
The {company_name} Hiring Team
"""
    elif status.lower() == "rejected":
        subject = f"Update on your application for {job_title}"
        body = f"""Dear {candidate_name},

Thank you for your interest in the {job_title} position at {company_name}.

After careful consideration, we regret to inform you that we will not be moving forward with your application at this time. We received many qualified applications, and this decision was not easy.

We appreciate the time you took to apply and wish you the best in your job search.

Sincerely,
The {company_name} Hiring Team
"""
    else:
        # For other statuses (e.g., pending), we might not want to send an email, 
        # or we can send a generic one. For now, we'll only handle shortlist/reject.
        return False

    return send_email(candidate_email, subject, body)

def send_otp_email(to_email: str, otp_code: str):
    """
    Sends an OTP code for email verification.
    """
    subject = "Verify your email - AI Resume Matcher"
    body = f"""Hello,

Your verification code is: {otp_code}

Please enter this code to verify your email address.

Best regards,
AI Resume Matcher Team
"""
    return send_email(to_email, subject, body)

def send_password_reset_otp_email(to_email: str, otp_code: str):
    """
    Sends an OTP code for password reset.
    """
    subject = "Reset your password - AI Resume Matcher"
    body = f"""Hello,

Your password reset code is: {otp_code}

Please enter this code to reset your password. If you didn't request a password reset, please ignore this email.

Best regards,
AI Resume Matcher Team
"""
    return send_email(to_email, subject, body)

def send_recruiter_verification_email(to_email: str, name: str):
    """
    Sends an email to the recruiter notifying them that they are verified.
    """
    subject = "Account Verified - AI Resume Matcher"
    body = f"""Hello {name},

Great news! Your recruiter account has been successfully verified by our admin team.

You can now log in to the portal and start matching with talent.

Best regards,
AI Resume Matcher Admins
"""
    return send_email(to_email, subject, body)
