"""
Agent 7: The Postman.

Sends the QA-approved email via Gmail SMTP using an App Password. 
Includes a SAFE MODE for testing so you don't accidentally email real businesses.
"""
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from config import settings
from database.session import SessionLocal
from database.models import Business, EmailDraft

def _send_smtp_email(to_email: str, subject: str, body: str) -> bool:
    try:
        msg = MIMEMultipart()
        msg["From"] = settings.GMAIL_ADDRESS
        msg["To"] = to_email
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))

        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(settings.GMAIL_ADDRESS, settings.GMAIL_APP_PASSWORD)
            server.sendmail(settings.GMAIL_ADDRESS, to_email, msg.as_string())
        return True
    except Exception as e:
        print(f"[Agent7-EmailSender] SEND FAILED for {to_email}: {e}")
        return False

def run_agent7(state: dict) -> dict:
    business = state["current_business"]
    session = SessionLocal()
    sent_ok = False
    try:
        # --- STRICT SAFE MODE ---
        target_email = business["email"]
        
        # Agar config me test email mojood he, to target change kar do
        if getattr(settings, 'TEST_RECEIVER_EMAIL', None):
            target_email = settings.TEST_RECEIVER_EMAIL
            print(f"🛡️ [SAFE MODE ACTIVE] Rerouting email from {business['email']} to {target_email}")
        # ------------------------

        sent_ok = _send_smtp_email(target_email, state["draft_subject"], state["draft_body"])

        session.add(EmailDraft(
            business_id=business["id"],
            subject=state["draft_subject"],
            body=state["draft_body"],
            qa_score=state.get("qa_score"),
            qa_feedback=state.get("qa_feedback"),
            rewrite_count=state.get("rewrite_count", 0),
            approved=True,
            sent=sent_ok,
        ))

        if sent_ok:
            biz_row = session.query(Business).filter_by(id=business["id"]).first()
            if biz_row:
                biz_row.is_email_sent = True

        session.commit()
    finally:
        session.close()

    state["sent_count"] = state.get("sent_count", 0) + (1 if sent_ok else 0)

    # advance to the next business in the batch, reset per-business fields
    state["batch_index"] = state.get("batch_index", 0) + 1
    state["draft_subject"] = None
    state["draft_body"] = None
    state["qa_score"] = None
    state["qa_feedback"] = None
    state["rewrite_count"] = 0
    state["approved"] = False
    state["current_business"] = None
    state["current_business_id"] = None

    state.setdefault("log", []).append(
        f"[Agent7-EmailSender] business_id={business['id']} sent={sent_ok}"
    )
    return state