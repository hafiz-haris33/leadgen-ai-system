"""
Agent 4: The Auditor.

For every business in this batch that has a website, uses Playwright to check:
  - load time (seconds)
  - mobile responsiveness (viewport meta tag presence + no horizontal overflow at 375px)
  - broken links (sample of <a href> links, HEAD-checked)
  - presence of a booking/appointment feature (keyword heuristic in page text/links)

Results are written to the website_audits table. Businesses with no website simply
get no audit row - Agent 5 treats "no audit" as "no website, sell them one."
"""
import time
import asyncio
import requests
from playwright.async_api import async_playwright
from database.session import SessionLocal
from database.models import WebsiteAudit, Business

BOOKING_KEYWORDS = ["book now", "book an appointment", "schedule", "reservation", "reserve a table", "booking"]


async def _audit_one_site(url: str) -> dict:
    result = {
        "load_time_seconds": None,
        "is_mobile_responsive": None,
        "has_booking_feature": False,
        "broken_links_count": 0,
        "loopholes": [],
    }
    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)

            # --- load time + desktop content ---
            page = await browser.new_page()
            start = time.time()
            await page.goto(url, timeout=20000, wait_until="load")
            result["load_time_seconds"] = round(time.time() - start, 2)
            body_text = (await page.inner_text("body")).lower()
            result["has_booking_feature"] = any(k in body_text for k in BOOKING_KEYWORDS)

            if result["load_time_seconds"] > 3:
                result["loopholes"].append("Slow page load time (>3s) hurts SEO and conversions")
            if not result["has_booking_feature"]:
                result["loopholes"].append("No online booking/appointment feature detected")

            # sample first 8 links for broken-link check
            hrefs = await page.eval_on_selector_all("a[href^='http']", "els => els.map(e => e.href)")
            broken = 0
            for href in hrefs[:8]:
                try:
                    r = requests.head(href, timeout=5, allow_redirects=True)
                    if r.status_code >= 400:
                        broken += 1
                except Exception:
                    broken += 1
            result["broken_links_count"] = broken
            if broken > 0:
                result["loopholes"].append(f"{broken} broken link(s) found on the homepage")

            # --- mobile responsiveness check ---
            mobile_page = await browser.new_page(viewport={"width": 375, "height": 812})
            await mobile_page.goto(url, timeout=20000, wait_until="load")
            has_viewport_meta = await mobile_page.eval_on_selector(
                "head", "el => !!el.querySelector('meta[name=viewport]')"
            )
            scroll_width = await mobile_page.evaluate("document.documentElement.scrollWidth")
            is_responsive = bool(has_viewport_meta) and scroll_width <= 400
            result["is_mobile_responsive"] = is_responsive
            if not is_responsive:
                result["loopholes"].append("Site is not mobile-responsive - most traffic is on mobile")

            await browser.close()
    except Exception as e:
        result["loopholes"].append(f"Could not fully audit site ({str(e)[:80]})")

    return result


def run_agent4(state: dict) -> dict:
    session = SessionLocal()
    audits = {}
    try:
        businesses = session.query(Business).filter(Business.id.in_(state["batch_business_ids"])).all()
        for biz in businesses:
            if not biz.website:
                continue
            audit_data = asyncio.run(_audit_one_site(biz.website))

            existing = session.query(WebsiteAudit).filter_by(business_id=biz.id).first()
            if existing:
                for k, v in audit_data.items():
                    setattr(existing, k, v)
            else:
                session.add(WebsiteAudit(business_id=biz.id, **audit_data))

            audits[biz.id] = audit_data
        session.commit()
    finally:
        session.close()

    state["audits"] = audits
    state.setdefault("log", []).append(f"[Agent4-WebsiteAnalyzer] Audited {len(audits)} websites.")
    return state
