import asyncio
import os
import sys

# Ensure backend directory is in python path
sys.path.append(os.getcwd())

from app.db import Database
from app.config import settings

async def test_db():
    print(f"--- DIAGNOSTIC START ---")
    print(f"Url: {settings.SUPABASE_URL}")
    print(f"Key: {settings.SUPABASE_KEY[:5]}...")
    
    print("\n[1] Testing Database Connection...")
    try:
        # Attempt to read from session_events
        # This will fail if table doesn't exist
        events = await Database.get_session_history("00000000-0000-0000-0000-000000000000")
        print("✅ Database Check PASSED: Tables found.")
    except Exception as e:
        print(f"❌ Database Check FAILED.")
        print(f"Error Type: {type(e).__name__}")
        print(f"Error Msg: {e}")
        if "Could not find the table" in str(e) or "PGRST205" in str(e):
            print("\n!!! ROOT CAUSE IDENTIFIED !!!")
            print("The database tables do not exist.")
            print("Please go to Supabase -> SQL Editor and run 'backend/schema.sql'.")

    print("\n[2] Testing LLM Connection...")
    try:
        from app.llm import client, settings
        print(f"Model: {settings.LLM_MODEL}")
        print(f"Base URL: {client.base_url}")
        
        response = await client.chat.completions.create(
            model=settings.LLM_MODEL,
            messages=[{"role": "user", "content": "Hello"}],
            max_tokens=5
        )
        print(f"✅ LLM Check PASSED. Response: {response.choices[0].message.content}")
    except Exception as e:
        print(f"❌ LLM Check FAILED.")
        print(f"Error: {e}")

if __name__ == "__main__":
    try:
        asyncio.run(test_db())
    except Exception as emain:
        print(f"Critical Script Error: {emain}")
