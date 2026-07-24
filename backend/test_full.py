from graph import pipeline_app

print("🚀 Starting Full AI Lead Gen Pipeline...")

# System ko initial details (state) de rahe hen
state = {
    'niche': 'Real Estate Agents', 
    'location': 'Austin, TX',
    'batch_index': 0, 
    'rewrite_count': 0, 
    'approved': False,
    'sent_count': 0, 
    'log': [],
}

# LangGraph pipeline ko invoke (start) kar rahe hen
# recursion_limit: 500 is liye he taake agar agents lambi loops me jayen to code crash na ho
final = pipeline_app.invoke(state, config={'recursion_limit': 500})

print("\n✅ Pipeline Completed! Logs:")
print('\n'.join(final.get('log', [])))