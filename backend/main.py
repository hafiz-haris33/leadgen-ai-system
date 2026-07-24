"""
FastAPI entrypoint. Exposes:
  POST /pipeline/run        - kicks off the full 8-agent LangGraph pipeline
  GET  /leads                - list businesses (for CRM table view)
  GET  /leads/{id}/drafts    - email draft history for one business
  GET  /reports/weekly       - latest weekly reports (Agent 8 output)
  POST /responses/{id}       - manually log a reply status (Positive/Negative/etc.)

Run with: uvicorn main:app --reload --port 8000
"""

import sys
import asyncio

# --- YAHAN SE FIX ADD KAREN ---
# Ye Windows par FastAPI aur Playwright ko crash hone se bachata he
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from database.session import SessionLocal
from database.models import Business, EmailDraft, WeeklyReport, Response
from graph import pipeline_app

app = FastAPI(title="Local Business Lead Gen & Cold Email System")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Next.js dev server
    allow_methods=["*"],
    allow_headers=["*"],
)

# in-memory run status (fine for a single-worker demo; swap for Redis in prod)
_run_status = {"running": False, "last_log": []}


class RunRequest(BaseModel):
    niche: str
    location: str


class ResponseUpdate(BaseModel):
    status: str  # Positive / Negative / Interested / Closed
    notes: str | None = None


def _execute_pipeline(niche: str, location: str):
    _run_status["running"] = True
    initial_state = {
        "niche": niche, "location": location,
        "batch_index": 0, "rewrite_count": 0, "approved": False,
        "sent_count": 0, "log": [],
    }
    try:
        final_state = pipeline_app.invoke(initial_state, config={"recursion_limit": 500})
        _run_status["last_log"] = final_state.get("log", [])
    finally:
        _run_status["running"] = False


@app.post("/pipeline/run")
def run_pipeline(req: RunRequest, background_tasks: BackgroundTasks):
    if _run_status["running"]:
        raise HTTPException(409, "A pipeline run is already in progress.")
    background_tasks.add_task(_execute_pipeline, req.niche, req.location)
    return {"status": "started", "niche": req.niche, "location": req.location}


@app.get("/pipeline/status")
def pipeline_status():
    return _run_status


@app.get("/leads")
def list_leads(niche: str | None = None, sent: bool | None = None):
    session = SessionLocal()
    try:
        q = session.query(Business)
        if niche:
            q = q.filter(Business.niche == niche)
        if sent is not None:
            q = q.filter(Business.is_email_sent == sent)
        rows = q.order_by(Business.created_at.desc()).limit(200).all()
        return [
            {
                "id": b.id, "name": b.name, "niche": b.niche, "location": b.location,
                "email": b.email, "website": b.website, "has_website": b.has_website,
                "is_email_sent": b.is_email_sent, "created_at": b.created_at,
            }
            for b in rows
        ]
    finally:
        session.close()


@app.get("/leads/{business_id}/drafts")
def get_drafts(business_id: int):
    session = SessionLocal()
    try:
        drafts = session.query(EmailDraft).filter_by(business_id=business_id).order_by(EmailDraft.created_at).all()
        return [
            {
                "id": d.id, "subject": d.subject, "body": d.body, "qa_score": d.qa_score,
                "qa_feedback": d.qa_feedback, "rewrite_count": d.rewrite_count,
                "approved": d.approved, "sent": d.sent, "created_at": d.created_at,
            }
            for d in drafts
        ]
    finally:
        session.close()


@app.get("/reports/weekly")
def get_weekly_reports(limit: int = 10):
    session = SessionLocal()
    try:
        reports = session.query(WeeklyReport).order_by(WeeklyReport.created_at.desc()).limit(limit).all()
        return [
            {
                "id": r.id, "week_start": r.week_start, "week_end": r.week_end,
                "total_emails_sent": r.total_emails_sent, "niche_breakdown": r.niche_breakdown,
                "response_breakdown": r.response_breakdown, "ai_insight_summary": r.ai_insight_summary,
                "created_at": r.created_at,
            }
            for r in reports
        ]
    finally:
        session.close()


@app.post("/responses/{business_id}")
def log_response(business_id: int, update: ResponseUpdate):
    session = SessionLocal()
    try:
        biz = session.query(Business).filter_by(id=business_id).first()
        if not biz:
            raise HTTPException(404, "Business not found")
        resp = Response(business_id=business_id, status=update.status, notes=update.notes)
        session.add(resp)
        session.commit()
        return {"status": "logged", "business_id": business_id, "response_status": update.status}
    finally:
        session.close()


@app.get("/")
def health():
    return {"status": "ok"}
