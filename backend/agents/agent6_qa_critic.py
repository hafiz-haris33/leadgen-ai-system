"""
Agent 6: The Judge (crucial agent).

Scores the Agent-5 draft out of 100 on:
  1. No spam words / spam-trigger phrasing
  2. Personalization quality (does it actually reference this specific business?)
  3. Conversion potential (clear, low-friction call to action)

If score >= QA_SCORE_THRESHOLD (default 90): approved, proceed to send.
If score < threshold: feedback is written back into state and LangGraph's conditional
edge routes back to Agent 5 for a rewrite - up to QA_MAX_REWRITES times, after which
the best-so-far draft is force-approved to avoid an infinite loop.
"""
import json
from groq import Groq
from config import settings

client = Groq(api_key=settings.GROQ_API_KEY)

SYSTEM_PROMPT = """You are a strict, expert email deliverability and copywriting QA \
reviewer. Score the given cold email from 0-100 based on:
1. No spam words/phrasing (30 pts)
2. Personalization quality - specific to this business, not generic (40 pts)
3. Conversion potential - clear, low-pressure call to action (30 pts)
Return ONLY valid JSON: {"score": <int 0-100>, "feedback": "<specific, actionable \
feedback for what to improve, 1-2 sentences>"}. No markdown fences, no preamble."""


def run_agent6(state: dict) -> dict:
    business = state["current_business"]
    subject = state["draft_subject"]
    body = state["draft_body"]

    user_prompt = (
        f"Business: {business.get('name')} ({business.get('niche')})\n"
        f"Subject: {subject}\nBody:\n{body}"
    )

    completion = client.chat.completions.create(
        model=settings.GROQ_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.2,
        max_tokens=250,
    )
    raw = completion.choices[0].message.content.strip().replace("```json", "").replace("```", "").strip()

    try:
        parsed = json.loads(raw)
        score, feedback = int(parsed["score"]), parsed["feedback"]
    except Exception:
        score, feedback = 70, "Could not parse QA response - defaulting to mid score for manual review."

    rewrite_count = state.get("rewrite_count", 0)
    approved = score >= settings.QA_SCORE_THRESHOLD or rewrite_count >= settings.QA_MAX_REWRITES

    state["qa_score"] = score
    state["qa_feedback"] = feedback
    state["approved"] = approved
    if not approved:
        state["rewrite_count"] = rewrite_count + 1

    state.setdefault("log", []).append(
        f"[Agent6-QACritic] business_id={business['id']} score={score} approved={approved}"
    )
    return state


def route_after_qa(state: dict) -> str:
    """LangGraph conditional edge function: 'approved' -> Agent 7, else -> back to Agent 5."""
    return "approved" if state.get("approved") else "rewrite"
