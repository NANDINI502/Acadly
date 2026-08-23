import resend
import logging
from app.config import settings

logger = logging.getLogger(__name__)

if hasattr(settings, 'RESEND_API_KEY') and settings.RESEND_API_KEY:
    resend.api_key = settings.RESEND_API_KEY
else:
    logger.warning("RESEND_API_KEY not found in environment variables. Emails will not be sent.")

def _send_resend_email(subject: str, html_content: str, to_email: str):
    if not hasattr(settings, 'RESEND_API_KEY') or not settings.RESEND_API_KEY:
        logger.info(f"Mock Email: To={to_email}, Subject={subject}")
        return

    try:
        r = resend.Emails.send({
            "from": settings.SMTP_FROM_EMAIL or "onboarding@resend.dev",
            "to": to_email,
            "subject": subject,
            "html": html_content
        })
        logger.info(f"Email sent successfully to {to_email}. ID: {r.get('id', 'unknown')}")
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
    _send_resend_email(f"New Assignment: {assignment_topic}", html_content, student_email)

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
    _send_resend_email(f"Results Available: {assignment_title}", html_content, student_email)
