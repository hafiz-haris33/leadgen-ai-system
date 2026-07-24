from agents.agent2_email_finder import run_agent2
import pandas as pd

print("Starting Agent 2 (The Detective)...")
print("Reading leads.csv to find missing emails...")

# Agent 2 ko input state de rahe hen (isay sirf CSV file ka path chahiye hota he)
state = {
    'csv_path': 'data/leads.csv',
    'log': []
}

# Agent 2 ko run kar rahe hen
final_state = run_agent2(state)

print("\nDetective Work Completed!")

# Ab check karte hen ke CSV me update hua ya nai
try:
    df = pd.read_csv('data/leads.csv')
    total = len(df)
    with_email = len(df[df['is_email'] == True])
    print(f"Total Leads: {total}")
    print(f"Emails Found Now: {with_email} (Pehle sirf 1 thi)")
except Exception as e:
    print(f"CSV parhne me masla hua: {e}")

# Logs print karwa rahe hen taake pata chale usne kya kiya
print("\n--- Agent 2 Logs ---")
for log_entry in final_state.get('log', []):
    print(log_entry)