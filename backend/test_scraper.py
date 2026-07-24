from agents.agent1_scraper import run_agent1

print("Starting Agent 1 (Google Maps Scraper)...")

# Agent ko input de rahe hen ke kya dhoondna he
state = {
    'niche': 'Restaurants', 
    'location': 'Austin, TX'
}

# Agent run kar rahe hen
final_state = run_agent1(state)

# Result print karwa rahe hen
print("Scraping Completed!")
print(f"Total Leads Found: {final_state.get('scraped_count', 0)}")
print(f"File Saved At: {final_state.get('csv_path', 'Not found')}")