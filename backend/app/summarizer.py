from app.db import Database
from app.llm import LLMService

async def process_session_summary(session_id: str, duration: int):
    """
    Background task to generate a summary for a completed session.
    """
    try:
        # 1. Fetch full history from DB
        events = await Database.get_session_history(session_id)
        
        # 2. Format history for LLM
        # We only care about user and ai messages for summarization
        # event_type is usually 'user_message' or 'assistant_message'
        conversation_text = ""
        for event in events:
            role_map = {
                "user_message": "User",
                "assistant_message": "AI",
                "tool_message": "System", # or Tool
            }
            # Default to checking if it looks like a standard message role
            etype = event.get('event_type', '')
            sender = role_map.get(etype, etype)
            content = event.get('content', '')
            
            conversation_text += f"{sender}: {content}\n"

        if not conversation_text.strip():
            # Nothing to summarize
            return

        # 3. Generate Summary
        summary = await LLMService.generate_summary(conversation_text)
        
        # 4. Update Session Record
        await Database.update_session_summary(session_id, summary, duration)
        
    except Exception as e:
        # Log error in a real production system
        print(f"Error summarizing session {session_id}: {e}")
