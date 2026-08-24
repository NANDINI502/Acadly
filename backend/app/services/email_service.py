import smtplib
import ssl
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app.config import settings

logger = logging.getLogger(__name__)

def _send_email(subject: str, html_content: str, to_email: str):
    """Send email directly via SMTP from the backend."""
    smtp_user = settings.SMTP_USERNAME
    smtp_pass = settings.SMTP_PASSWORD
    smtp_server = settings.SMTP_SERVER
    smtp_port = settings.SMTP_PORT
    smtp_from = settings.SMTP_FROM_EMAIL

    if not smtp_user or not smtp_pass:
        logger.info(f"[MOCK EMAIL] To={to_email}, Subject={subject}")
        logger.info(f"[MOCK EMAIL] SMTP_USERNAME and SMTP_PASSWORD not set. Skipping real email.")
        return

    message = MIMEMultipart("alternative")
    message["Subject"] = subject
    message["From"] = f"Acadly <{smtp_from}>"
    message["To"] = to_email

    html_part = MIMEText(html_content, "html")
    message.attach(html_part)

    try:
        logger.info(f"✅ EMAIL DEBUG: Attempting to send email to {to_email} via {smtp_server}:{smtp_port}")
        if smtp_port == 465:
            # SSL connection
            context = ssl.create_default_context()
            with smtplib.SMTP_SSL(smtp_server, smtp_port, context=context) as server:
                server.login(smtp_user, smtp_pass)
                server.sendmail(smtp_from, to_email, message.as_string())
        else:
            # TLS connection (port 587)
            context = ssl.create_default_context()
            with smtplib.SMTP(smtp_server, smtp_port) as server:
                server.ehlo()
                server.starttls(context=context)
                server.ehlo()
                server.login(smtp_user, smtp_pass)
                server.sendmail(smtp_from, to_email, message.as_string())

        logger.info(f"✅ EMAIL DEBUG: Successfully sent email to {to_email}")
    except Exception as e:
        logger.error(f"❌ EMAIL DEBUG: FAILED to send email to {to_email}. Error details: {str(e)}")
        import traceback
        logger.error(f"❌ EMAIL DEBUG: Traceback: {traceback.format_exc()}")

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
    _send_email(f"New Assignment: {assignment_topic}", html_content, student_email)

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
    _send_email(f"Results Available: {assignment_title}", html_content, student_email)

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
    _send_email("Verify your Acadly Account", html_content, professor_email)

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
    _send_email("Reset your Acadly Password", html_content, professor_email)

import time

def send_bulk_assignment_emails(emails_data: list):
    """
    Send bulk emails reusing a single SMTP connection to avoid rate limiting.
    emails_data should be a list of dicts:
    [{"student_email": "...", "student_name": "...", "assignment_topic": "...", "access_link": "...", "deadline": "..."}]
    """
    smtp_user = settings.SMTP_USERNAME
    smtp_pass = settings.SMTP_PASSWORD
    smtp_server = settings.SMTP_SERVER
    smtp_port = settings.SMTP_PORT
    smtp_from = settings.SMTP_FROM_EMAIL

    if not smtp_user or not smtp_pass:
        logger.info(f"[MOCK EMAIL] Bulk send skipped. Credentials not set. ({len(emails_data)} emails)")
        return

    logger.info(f"✅ EMAIL DEBUG: Starting bulk send for {len(emails_data)} emails via {smtp_server}:{smtp_port}")
    success_count = 0
    fail_count = 0

    try:
        context = ssl.create_default_context()
        # Open ONE connection for the entire loop
        if smtp_port == 465:
            server = smtplib.SMTP_SSL(smtp_server, smtp_port, context=context)
            server.login(smtp_user, smtp_pass)
        else:
            server = smtplib.SMTP(smtp_server, smtp_port)
            server.ehlo()
            server.starttls(context=context)
            server.ehlo()
            server.login(smtp_user, smtp_pass)

        # Loop through emails using the shared connection
        for data in emails_data:
            to_email = data["student_email"]
            try:
                html_content = f"""
                <html>
                    <body style="font-family: Arial, sans-serif; color: #333;">
                        <h2>Hello {data["student_name"]},</h2>
                        <p>You have a new assignment for <strong>{data["assignment_topic"]}</strong>.</p>
                        <p><strong>Deadline:</strong> {data["deadline"]}</p>
                        <p>Please use the link below to access your assignment:</p>
                        <a href="{data["access_link"]}" style="display:inline-block;padding:10px 20px;background-color:#4CAF50;color:white;text-decoration:none;border-radius:5px;margin: 10px 0;">Access Assignment</a>
                        <br/><br/>
                        <p>Best,<br/>Acadly Team</p>
                    </body>
                </html>
                """
                
                message = MIMEMultipart("alternative")
                message["Subject"] = f"New Assignment: {data['assignment_topic']}"
                message["From"] = f"Acadly <{smtp_from}>"
                message["To"] = to_email
                message.attach(MIMEText(html_content, "html"))

                server.sendmail(smtp_from, to_email, message.as_string())
                logger.info(f"✅ EMAIL DEBUG (Bulk): Successfully sent to {to_email}")
                success_count += 1
                
                # Sleep to avoid Gmail rate-limiting (1.5 seconds)
                time.sleep(1.5)
                
            except Exception as e:
                logger.error(f"❌ EMAIL DEBUG (Bulk): Failed to send to {to_email}. Error: {str(e)}")
                fail_count += 1

        server.quit()
        logger.info(f"✅ EMAIL DEBUG: Bulk send complete. Success: {success_count}, Failed: {fail_count}")

    except Exception as e:
        logger.error(f"❌ EMAIL DEBUG (Bulk connection): Failed to establish bulk connection or auth. Error: {str(e)}")
        import traceback
        logger.error(f"❌ EMAIL DEBUG: Traceback: {traceback.format_exc()}")

