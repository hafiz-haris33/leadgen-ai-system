"""
Agent 5: The Pitcher.

Drafts a cold email using Groq's Llama-3. Two modes:
  - No website: sell them on the growth benefits of having one.
  - Has website: use the loopholes found by Agent 4 to pitch a fix.

On rewrite (rewrite_count > 0), the QA feedback from Agent 6 is included in the
prompt so the model actually addresses what was wrong, rather than regenerating blind.
"""
import json
from groq import Groq
from config import settings

client = Groq(api_key=settings.GROQ_API_KEY)

SYSTEM_PROMPT = """You are an expert cold-email copywriter for a small digital agency \
that builds websites, apps, and booking systems for local businesses. Write short, \
warm, highly personalized, non-spammy cold emails. Never use words like "free", \
"guarantee", "amazing deal", excessive exclamation marks, or ALL CAPS - these trigger \
spam filters. Keep the email under 150 words.

CRITICAL RULE: Always return ONLY valid JSON with keys "subject" and "body". \
To create new lines in the email body, you MUST use the escape character '\\n'. \
Do not use actual line breaks (Enter) inside the JSON string.

End every email body with this EXACT signature using escaped newlines:
\\n\\nBest regards,\\nHARIS ATTIQUE\\nFounder | Ariq AI\\nVisit us: https://ariq-c30rf9cup-ariq-ai.vercel.app/"""


def _build_user_prompt(business: dict, loopholes: list[str], feedback: str | None) -> str:
    name = business.get("name")
    niche = business.get("niche")
    has_website = business.get("has_website")

    if has_website and loopholes:
        angle = (
            f"This business ({name}, a {niche}) HAS a website, but our audit found these issues: "
            f"{', '.join(loopholes)}. Write an email that references 1-2 of these specific issues "
            f"and explains how fixing them will grow their business (more bookings/customers)."
        )
    else:
        angle = (
            f"This business ({name}, a {niche}) has NO website. Write an email explaining, in a "
            f"friendly and specific way, how having a professional website/booking app would help "
            f"them get more customers."
        )

    # Masla yahan tha! Purani 'Alex' wali line ko hata kar Ariq AI ki instruction de di gayi he.
    prompt = f"{angle}\n\nMake sure to sign off with the exact signature provided in the system rules."
    
    if feedback:
        prompt += (
            f"\n\nA previous draft scored below our quality bar. Reviewer feedback to fix: {feedback}\n"
            f"Rewrite the email addressing this feedback directly."
        )
    return prompt


def run_agent5(state: dict) -> dict:
    business = state["current_business"]
    loopholes = state.get("audits", {}).get(business["id"], {}).get("loopholes", [])
    feedback = state.get("qa_feedback")

    completion = client.chat.completions.create(
        model=settings.GROQ_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": _build_user_prompt(business, loopholes, feedback)},
        ],
        temperature=0.7,
        max_tokens=500,
    )
    raw = completion.choices[0].message.content.strip()
    raw = raw.replace("```json", "").replace("```", "").strip()

    try:
        parsed = json.loads(raw)
        subject, body = parsed["subject"], parsed["body"]
    except Exception:
        subject, body = f"Quick idea for {business.get('name')}", raw

    state["draft_subject"] = subject
    state["draft_body"] = body
    state.setdefault("log", []).append(
        f"[Agent5-Copywriter] Drafted email for business_id={business['id']} "
        f"(rewrite #{state.get('rewrite_count', 0)})"
    )
    return state