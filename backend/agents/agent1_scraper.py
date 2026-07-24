"""
Agent 1: The Gatherer (Playwright Deep Extraction Edition).
"""
import os
import csv
import requests
import re
from playwright.sync_api import sync_playwright
from config import settings

CSV_FIELDS = ["name", "niche", "location", "address", "phone", "website", "email", "is_email"]

def _scan_website_for_email(url: str) -> str:
    if not url:
        return ""
    try:
        # Standard browser headers taake website firewalls block na karen
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
        resp = requests.get(url, timeout=10, headers=headers)
        match = re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", resp.text)
        
        if match:
            email = match.group(0)
            # Image files ko ignore karne ki logic
            if not email.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp')):
                return email
        return ""
    except Exception:
        return ""

def scrape_google_maps(niche: str, location: str, target_count: int) -> list[dict]:
    results = []
    query = f"{niche} in {location}".replace(' ', '+')
    url = f"https://www.google.com/maps/search/{query}?hl=en"
    
    print(f"[Agent1-Scraper] Starting deep extraction for: '{niche} in {location}'")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True) 
        page = browser.new_page()
        
        try:
            page.goto(url, timeout=60000)
            page.wait_for_timeout(5000)
            
            place_links = []
            stagnant_rounds = 0
            last_count = 0
            
            print("[Agent1-Scraper] Scrolling maps to find leads...")
            
            # Step 1: Sab businesses ke profile links jama karna
            while len(place_links) < target_count and stagnant_rounds < 4:
                elements = page.query_selector_all("a[href*='/maps/place/']")
                for el in elements:
                    href = el.get_attribute("href")
                    if href and href not in place_links:
                        place_links.append(href)
                        
                if len(place_links) == last_count:
                    stagnant_rounds += 1
                else:
                    stagnant_rounds = 0
                    
                last_count = len(place_links)
                
                try:
                    page.mouse.move(500, 500)
                    page.mouse.wheel(0, 3000)
                    page.wait_for_timeout(2000)
                except:
                    pass
            
            place_links = place_links[:target_count]
            print(f"[Agent1-Scraper] Found {len(place_links)} leads. Now extracting websites and emails deeply...")

            # Step 2: Har profile par ja kar website aur email nikalna
            for link in place_links:
                try:
                    page.goto(link, timeout=60000)
                    page.wait_for_timeout(3000)
                    
                    name_el = page.query_selector("h1")
                    name = name_el.inner_text() if name_el else "Unknown"
                    
                    website = ""
                    # Google Maps me external links dhoondne ki trick
                    out_links = page.query_selector_all("a[href^='http']")
                    for out in out_links:
                        href = out.get_attribute("href")
                        if href and "google.com" not in href and "gstatic.com" not in href:
                            website = href
                            break
                            
                    email = _scan_website_for_email(website) if website else ""
                    
                    results.append({
                        "name": name,
                        "niche": niche,
                        "location": location,
                        "address": "", 
                        "phone": "",
                        "website": website,
                        "email": email,
                        "is_email": bool(email)
                    })
                    
                    print(f" -> Scraped: {name} | Website: {'Yes' if website else 'No'} | Email: {'Yes' if email else 'No'}")
                    
                except Exception as e:
                    continue

        except Exception as e:
            print(f"[Agent1-Scraper] Major Error: {e}")
        finally:
            browser.close()
            
    return results

def run_agent1(state: dict) -> dict:
    niche = state.get("niche", "Dentist")
    location = state.get("location", "Austin, TX")
    
    target = getattr(settings, 'SCRAPE_TARGET_COUNT', 20)
    csv_path = getattr(settings, 'CSV_PATH', 'data/leads.csv')

    rows = scrape_google_maps(niche, location, target)

    os.makedirs(os.path.dirname(csv_path) or ".", exist_ok=True)
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    state["csv_path"] = csv_path
    state["scraped_count"] = len(rows)
    state.setdefault("log", []).append(f"[Agent1-Scraper] Scraped {len(rows)} businesses -> {csv_path}")
    
    return state