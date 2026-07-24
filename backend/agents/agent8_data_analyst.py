"""
Agent 8: The Strategist.

Runs after every pipeline batch (and can also be triggered standalone on a weekly
cron - see README). Aggregates:
  - which niches were targeted this run
  - response status breakdown (Positive/Negative/Interested/Closed/Pending)
Then asks Groq for a short natural-language insight summary on which niches are
converting best, and saves everything to weekly_reports for the dashboard.
"""
from datetime import datetime, timedelta
from collections import Counter
from groq import Groq
from config import settings
from database.session import SessionLocal
from database.models import Business, Response, WeeklyReport

client = Groq(api_key=settings.GROQ_API_KEY)

SYSTEM_PROMPT = """You are a sharp marketing data analyst. Given a JSON summary of \
cold-email campaign performance by business niche, write a concise (3-5 sentence) \
plain-English insight summary: which niches are converting best/worst, and one \
concrete recommendation for next week's targeting. No markdown, no headers."""


def run_agent8(state: dict) -> dict:
    session = SessionLocal()
    try:
        week_start = datetime.utcnow() - timedelta(days=7)
        week_end = datetime.utcnow()

        sent_businesses = (
            session.query(Business)
            .filter(Business.is_email_sent == True, Business.created_at >= week_start)  # noqa: E712
            .all()
        )
        niche_breakdown = dict(Counter(b.niche for b in sent_businesses))

        responses = (
            session.query(Response)
            .join(Business, Response.business_id == Business.id)
            .filter(Response.updated_at >= week_start)
            .all()
        )
        response_breakdown = dict(Counter(r.status for r in responses))

        summary_input = {
            "total_emails_sent": len(sent_businesses),
            "niche_breakdown": niche_breakdown,
            "response_breakdown": response_breakdown,
        }

        insight = "Not enough data yet to generate insights."
        if sent_businesses:
            completion = client.chat.completions.create(
                model=settings.GROQ_MODEL,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": str(summary_input)},
                ],
                temperature=0.4,
                max_tokens=250,
            )
            insight = completion.choices[0].message.content.strip()

        report = WeeklyReport(
            week_start=week_start,
            week_end=week_end,
            total_emails_sent=len(sent_businesses),
            niche_breakdown=niche_breakdown,
            response_breakdown=response_breakdown,
            ai_insight_summary=insight,
        )
        session.add(report)
        session.commit()

        state["weekly_report"] = {
            "total_emails_sent": len(sent_businesses),
            "niche_breakdown": niche_breakdown,
            "response_breakdown": response_breakdown,
            "ai_insight_summary": insight,
        }
    finally:
        session.close()

    state.setdefault("log", []).append("[Agent8-DataAnalyst] Weekly report generated.")
    return state
