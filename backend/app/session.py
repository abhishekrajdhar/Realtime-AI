import time
from typing import List, Dict, Any, Optional
from app.db import Database

class SessionState:
    def __init__(self, session_id: str, user_id: Optional[str] = None):
        self.session_id = session_id
        self.user_id = user_id
        self.start_time = time.time()
        self.history: List[Dict[str, Any]] = [
            {"role": "system", "content": "You are a helpful AI assistant."}
        ]
        
    async def initialize_db(self):
        """Creates the initial session record in DB."""
        await Database.create_session(self.session_id, self.user_id)

    async def add_message(self, role: str, content: Optional[str], tool_calls: Optional[List] = None):
        """Adds a message to memory and logs it to DB."""
        msg = {"role": role, "content": content}
        if tool_calls:
            msg["tool_calls"] = tool_calls
        
        self.history.append(msg)
        
        # Log to DB (Async, fire-and-forget-ish but await for safety)
        # For 'tool' role or complex objects, we might store JSON string in content
        db_content = content
        if tool_calls:
            import json
            db_content = json.dumps(tool_calls)
        
        await Database.log_event(self.session_id, f"{role}_message", str(db_content))

    def get_context(self) -> List[Dict[str, Any]]:
        return self.history

    def get_duration(self) -> int:
        return int(time.time() - self.start_time)
