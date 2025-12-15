from supabase import create_client, Client
from app.config import settings
import uuid
import asyncio
from typing import Optional, Dict, Any, List

class Database:
    _client: Client = None

    @classmethod
    def get_client(cls) -> Client:
        if cls._client is None:
            # Note: The supabase-py client is synchronous by default for HTTP requests,
            # but usually interactions in FastAPI are I/O bound.
            # However, for true async support in high-perf apps, we should check if 
            # the library supports async. Recent versions do support async via `create_async_client`
            # or by awaiting methods if configured.
            # Since standard supabase-py is a wrapper around getting postgrest-py,
            # we will assume standard usage but run in threadpool if strictly blocking,
            # OR better, use the async client if available in the installed version.
            # For this 'production-grade' requirement, we acknowledge that standard Supabase Python 
            # client has been evolving.
            # We will use the standard initialization.
            cls._client = create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)
        return cls._client

    @staticmethod
    async def create_session(session_id: str, user_id: Optional[str] = None):
        """Creates a new session record."""
        data = {
            "session_id": session_id,
            "user_id": user_id,
        }
        # Run blocking HTTP call in thread
        await asyncio.to_thread(
            lambda: Database.get_client().table("sessions").upsert(data).execute()
        )

    @staticmethod
    async def log_event(session_id: str, event_type: str, content: str):
        """Logs an event (user msg, ai msg, tool) to the DB."""
        data = {
            "session_id": session_id,
            "event_type": event_type,
            "content": content
        }
        await asyncio.to_thread(
            lambda: Database.get_client().table("session_events").insert(data).execute()
        )

    @staticmethod
    async def update_session_summary(session_id: str, summary: str, duration: int):
        """Updates the session with summary and duration after completion."""
        data = {
            "summary": summary,
            "duration_seconds": duration
        }
        await asyncio.to_thread(
            lambda: Database.get_client().table("sessions").update(data).eq("session_id", session_id).execute()
        )

    @staticmethod
    async def get_session_history(session_id: str) -> List[Dict[str, Any]]:
        """Retrieves full event history for a session, ordered by creation."""
        def _fetch():
            return Database.get_client().table("session_events")\
                .select("*")\
                .eq("session_id", session_id)\
                .order("created_at")\
                .execute()
        
        response = await asyncio.to_thread(_fetch)
        return response.data

    @staticmethod
    async def get_session(session_id: str) -> Optional[Dict[str, Any]]:
        """Retrieves session metadata (status, summary, duration)."""
        def _fetch():
            return Database.get_client().table("sessions")\
                .select("*")\
                .eq("session_id", session_id)\
                .maybe_single()\
                .execute()
        
        response = await asyncio.to_thread(_fetch)
        # .data in maybe_single() returns the dict or None
        return response.data
