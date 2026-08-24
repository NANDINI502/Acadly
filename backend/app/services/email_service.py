import httpx
import logging
from app.config import settings

logger = logging.getLogger(__name__)

def _send_brevo_email(subject: str, html_content: str, to_email: str):
    # Brevo API Key
    # We will use the same RESEND_API_KEY environment variable to avoid changing Render settings if possible,
    # or look for BREVO_API_KEY. For simplicity, we'll check both.
    api_key = getattr(settings, 'BREVO_API_KEY', None) or getattr(settings, 'RESEND_API_KEY', None)
    
    if not api_key:
        logger.info(f"Mock Email: To={to_email}, Subject={subject}")
        return

    url = "https://api.brevo.com/v3/smtp/email"
    headers = {
        "accept": "application/json",
        "api-key": api_key,
        "content-type": "application/json"
    }
    payload = {
        "sender": {
            "name": "Acadly",
            "email": settings.SMTP_FROM_EMAIL or "acadly@example.com"
        },
        "to": [{"email": to_email}],
        "subject": subject,
        "htmlContent": html_content
    }

    try:
        response = httpx.post(url, headers=headers, json=payload, timeout=10.0)
        if response.status_code in (201, 202):
            logger.info(f"Email sent successfully to {to_email}.")
        else:
            logger.error(f"Failed to send email to {to_email}. Brevo API Error: {response.status_code} - {response.text}")
    except Exception as e:
        logger.error(f"Failed to send email to {to_email}: {e}")

def send_assignment_email(student_email: str, student_name: str, assignment_topic: str, access_link: str, deadline: str):
    html_content = f"""
    <html>
        <body style="font-family: Arial, sans-serif; color: #333;">
            <h2>Hello {student_name},</h2>
            <p>You have a new assignment for <strong>{assignment_topic}</strong>.</p>
            <p><strong>Deadline:</strong> {deadline}</p>
            <p>Please use the link below to access your assignment:</p>
            <a href="{access_link}" style="display:inline-block;padding:10px 20px;background-color:#4CAF50;color:white;text-decoration:none;border-radius:5px;margin: 10px 0;">Access Assignment</a>
            <br/><br/>
            <p>Best,<br/>Acadly Team</p>
        </body>
    </html>
    """
    _send_brevo_email(f"New Assignment: {assignment_topic}", html_content, student_email)

def send_evaluation_email(student_email: str, student_name: str, assignment_title: str, score: float, max_score: float, results_link: str):
    html_content = f"""
    <html>
        <body style="font-family: Arial, sans-serif; color: #333;">
            <h2>Hello {student_name},</h2>
            <p>Your submission for <strong>{assignment_title}</strong> has been successfully graded.</p>
            <h3 style="color: #4A6D8A;">Your Score: {score} / {max_score}</h3>
            <p>You can view your detailed AI feedback, identified conceptual gaps, and the authoritative textbook proofs by clicking the link below:</p>
            <a href="{results_link}" style="display:inline-block;padding:10px 20px;background-color:#5A7D9A;color:white;text-decoration:none;border-radius:5px;margin: 10px 0;">View Detailed Results</a>
            <br/><br/>
            <p>Best,<br/>Acadly Team</p>
        </body>
    </html>
    """
    _send_brevo_email(f"Results Available: {assignment_title}", html_content, student_email)

def send_verification_email(professor_email: str, professor_name: str, verify_link: str):
    html_content = f"""
    <html>
        <body style="font-family: Arial, sans-serif; color: #333;">
            <h2>Welcome to Acadly, {professor_name}!</h2>
            <p>Please verify your email address to complete your registration.</p>
            <a href="{verify_link}" style="display:inline-block;padding:10px 20px;background-color:#4CAF50;color:white;text-decoration:none;border-radius:5px;margin: 10px 0;">Verify Email</a>
            <br/><br/>
            <p>If you did not create this account, you can safely ignore this email.</p>
            <p>Best,<br/>Acadly Team</p>
        </body>
    </html>
    """
    _send_brevo_email("Verify your Acadly Account", html_content, professor_email)

def send_password_reset_email(professor_email: str, professor_name: str, reset_link: str):
    html_content = f"""
    <html>
        <body style="font-family: Arial, sans-serif; color: #333;">
            <h2>Hello {professor_name},</h2>
            <p>We received a request to reset your password for your Acadly account.</p>
            <p>Click the button below to reset it. This link is valid for 1 hour.</p>
            <a href="{reset_link}" style="display:inline-block;padding:10px 20px;background-color:#E53E3E;color:white;text-decoration:none;border-radius:5px;margin: 10px 0;">Reset Password</a>
            <br/><br/>
            <p>If you didn't request a password reset, you can ignore this email.</p>
            <p>Best,<br/>Acadly Team</p>
        </body>
    </html>
    """
    _send_brevo_email("Reset your Acadly Password", html_content, professor_email)
