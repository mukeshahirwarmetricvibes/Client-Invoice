"""Email service - Send notifications via SMTP."""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
from sqlalchemy.orm import Session
from app.core.config import settings
from app.models.email_log import EmailLog


def send_email(
    db: Session, to_email: str, subject: str, html_body: str,
    template: Optional[str] = None, entity_type: Optional[str] = None, entity_id: Optional[int] = None,
) -> bool:
    """Send an email via SMTP and log it."""
    log = EmailLog(recipient_email=to_email, subject=subject, template=template,
                   related_entity_type=entity_type, related_entity_id=entity_id, status="pending")
    db.add(log)

    if not settings.SMTP_USER or not settings.SMTP_PASSWORD:
        log.status = "failed"
        log.error_message = "SMTP credentials not configured"
        db.commit()
        return False

    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = f"{settings.SMTP_FROM_NAME} <{settings.SMTP_FROM_EMAIL or settings.SMTP_USER}>"
        msg["To"] = to_email
        msg.attach(MIMEText(html_body, "html"))

        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            if settings.SMTP_USE_TLS:
                server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.sendmail(settings.SMTP_USER, to_email, msg.as_string())

        log.status = "sent"
        db.commit()
        return True
    except Exception as e:
        log.status = "failed"
        log.error_message = str(e)
        db.commit()
        return False


def send_submission_link_email(db: Session, client_email: str, company_name: str, submission_url: str) -> bool:
    subject = f"Invoice Submission Link - {settings.APP_NAME}"
    html = f"""
    <div style="font-family:Arial,sans-serif;max-width:600px;margin:0 auto;padding:20px;">
        <h2 style="color:#4F46E5;">Invoice Submission Request</h2>
        <p>Dear {company_name},</p>
        <p>Please use the link below to submit your invoice:</p>
        <div style="text-align:center;margin:30px 0;">
            <a href="{submission_url}" style="background:#4F46E5;color:#fff;padding:14px 28px;
               text-decoration:none;border-radius:8px;font-size:16px;">Submit Invoice</a>
        </div>
        <p style="color:#666;font-size:14px;">If the button doesn't work, copy and paste this URL:</p>
        <p style="word-break:break-all;color:#4F46E5;">{submission_url}</p>
        <hr style="border:none;border-top:1px solid #eee;margin:30px 0;">
        <p style="color:#999;font-size:12px;">{settings.APP_NAME}</p>
    </div>"""
    return send_email(db, client_email, subject, html, "submission_link", "client", None)


def send_submission_confirmation_email(db: Session, client_email: str, company_name: str, reference_id: str) -> bool:
    subject = f"Invoice Received - Reference: {reference_id}"
    html = f"""
    <div style="font-family:Arial,sans-serif;max-width:600px;margin:0 auto;padding:20px;">
        <h2 style="color:#10B981;">Invoice Submitted Successfully</h2>
        <p>Dear {company_name},</p>
        <p>Your invoice has been received and is under review.</p>
        <div style="background:#F0FDF4;padding:20px;border-radius:8px;margin:20px 0;">
            <p style="margin:0;"><strong>Reference ID:</strong> {reference_id}</p>
        </div>
        <p>You will be notified once your invoice has been processed.</p>
        <hr style="border:none;border-top:1px solid #eee;margin:30px 0;">
        <p style="color:#999;font-size:12px;">{settings.APP_NAME}</p>
    </div>"""
    return send_email(db, client_email, subject, html, "submission_confirmation", "invoice", None)


def send_admin_notification_email(db: Session, admin_email: str, company_name: str, reference_id: str, amount: str) -> bool:
    subject = f"New Invoice Submission - {reference_id}"
    html = f"""
    <div style="font-family:Arial,sans-serif;max-width:600px;margin:0 auto;padding:20px;">
        <h2 style="color:#4F46E5;">New Invoice Submission</h2>
        <div style="background:#EEF2FF;padding:20px;border-radius:8px;margin:20px 0;">
            <p><strong>Company:</strong> {company_name}</p>
            <p><strong>Reference:</strong> {reference_id}</p>
            <p><strong>Amount:</strong> {amount}</p>
        </div>
        <p>Please review the invoice in the admin dashboard.</p>
    </div>"""
    return send_email(db, admin_email, subject, html, "admin_notification", "invoice", None)
