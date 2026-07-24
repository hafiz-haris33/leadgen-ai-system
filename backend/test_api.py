import os
import requests
from dotenv import load_dotenv

# .env file se API key load kar rahe hen
load_dotenv()

API_KEY = os.getenv("GOOGLE_PLACES_API_KEY")

if not API_KEY:
    print("❌ ERROR: .env file me GOOGLE_PLACES_API_KEY nahi mili!")
else:
    print("✅ API Key mil gayi. Google API ko test kar rahe hen...")
    
    # Direct Google ko request bhej rahe hen
    url = f"https://maps.googleapis.com/maps/api/place/textsearch/json?query=Dentist+in+Austin+TX&key={API_KEY}"
    response = requests.get(url)
    data = response.json()
    
    if "error_message" in data:
        print("\n❌ GOOGLE API ERROR:")
        print("Status:", data.get("status"))
        print("Message:", data["error_message"])
    else:
        results_count = len(data.get("results", []))
        print(f"\n🎉 API SUCCESS! {results_count} results found.")
        if results_count == 0:
            print("Status:", data.get("status"), "- Lekin results 0 aaye hen (Shayad query theek nai).")