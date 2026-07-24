import os
from dotenv import load_dotenv

# Pehle credentials load kar rahe hen
load_dotenv()

if not os.getenv("SUPABASE_URL") or not os.getenv("SUPABASE_ANON_KEY"):
    print("❌ ERROR: .env file me SUPABASE_URL ya SUPABASE_ANON_KEY nahi mili!")
else:
    print("✅ Supabase credentials mil gaye.")
    
    try:
        # NOTE: Agar aapki file ka naam 'agent3_database.py' ya kuch aur he, to yahan naam change kar len
        from agents.agent3_db_ingestion import run_agent3
        
        print("Starting Agent 3 (Supabase Uploader)...")
        
        # Agent 3 ko wohi leads.csv file pass kar rahe hen
        state = {
            'csv_path': 'data/leads.csv',
            'log': []
        }
        
        # Agent run karen
        final_state = run_agent3(state)
        
        print("\n🎉 Database Upload Completed!")
        print("\n--- Agent 3 Logs ---")
        for log_entry in final_state.get('log', []):
            print(log_entry)
            
    except ModuleNotFoundError as e:
        print(f"\n❌ Module Error: {e}")
        print("Agar aapki Agent 3 wali file ka naam 'agent3_database.py' nai he, to import line me theek naam likhen.")
    except Exception as e:
        print(f"\n❌ Ek error aya: {e}")