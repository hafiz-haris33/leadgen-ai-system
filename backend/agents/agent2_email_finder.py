"""
Agent 2: The Detective (Web Scraper Edition).

Reads the CSV produced by Agent 1. For every row where is_email == False, tries to
find an email by scraping the business website using requests & BeautifulSoup and Regex.
It checks the homepage, and if not found, tries to find a 'Contact' page to check there.

Rule: if an email is still not found after the search, the row is DELETED entirely
(a lead with no email is worthless for a cold-email pipeline).
"""
import pandas as pd
import requests
from bs4 import BeautifulSoup
import re
from urllib.parse import urlparse, urljoin

# Standard Regex pattern to find valid email addresses
EMAIL_REGEX = r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+'

def _find_email_via_scraping(website: str) -> str:
    if not website or pd.isna(website) or str(website).strip() == "":
        return ""
        
    url = website if website.startswith("http") else f"https://{website}"
    
    # Using a standard User-Agent to prevent getting blocked by basic security
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36"
    }

    try:
        # 1. Scrape Homepage
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")

        # Approach A: Look for explicit 'mailto:' links (Most accurate)
        for a in soup.find_all('a', href=True):
            if a['href'].lower().startswith('mailto:'):
                email = a['href'].replace('mailto:', '').split('?')[0].strip()
                if email and re.match(EMAIL_REGEX, email):
                    return email

        # Approach B: Regex search on the entire page text
        text = soup.get_text(separator=' ')
        emails = re.findall(EMAIL_REGEX, text)
        
        # Filter out common false positives (like png, jpg endings)
        valid_emails = [e for e in emails if not e.endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp'))]
        if valid_emails:
            return valid_emails[0]

        # 2. Scrape Contact Page (If not found on homepage)
        contact_links = []
        for a in soup.find_all('a', href=True):
            href = a['href'].lower()
            if 'contact' in href or 'about' in href:
                contact_links.append(a['href'])

        if contact_links:
            # Build the full absolute URL for the contact page
            contact_url = urljoin(url, contact_links[0])
            
            resp_contact = requests.get(contact_url, headers=headers, timeout=10)
            soup_contact = BeautifulSoup(resp_contact.text, "html.parser")
            text_contact = soup_contact.get_text(separator=' ')
            
            emails_contact = re.findall(EMAIL_REGEX, text_contact)
            valid_emails_contact = [e for e in emails_contact if not e.endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp'))]
            
            if valid_emails_contact:
                return valid_emails_contact[0]

        return ""

    except Exception as e:
        # Silently fail and return empty string if the website is down or blocking requests
        return ""


def run_agent2(state: dict) -> dict:
    df = pd.read_csv(state["csv_path"])
    
    if "is_email" not in df.columns:
        df["is_email"] = False

    found_count = 0
    # Iterate over rows where email is not yet found
    for idx, row in df[df["is_email"] == False].iterrows():  # noqa: E712
        website = row.get("website", "")
        email = _find_email_via_scraping(website)
        
        if email:
            df.at[idx, "email"] = email
            df.at[idx, "is_email"] = True
            found_count += 1

    before_count = len(df)
    # Drop rows that still don't have an email
    df = df[df["is_email"] == True]  # noqa: E712
    dropped_count = before_count - len(df)

    # Save the updated CSV
    df.to_csv(state["csv_path"], index=False)

    # Update LangGraph state variables
    state["enriched_count"] = found_count
    state["dropped_no_email_count"] = dropped_count
    state.setdefault("log", []).append(
        f"[Agent2-EmailFinder] Scraped {found_count} new emails, dropped {dropped_count} email-less rows, "
        f"{len(df)} rows remain in CSV."
    )
    return state