from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import uuid
from app.db import Database
from app.models import SessionSummary

router = APIRouter(prefix="/api")

# --- Schemas ---
class SessionCreateRequest(BaseModel):
    user_id: Optional[str] = None

class SessionCreateResponse(BaseModel):
    session_id: str
    websocket_url: str

class SessionHistoryResponse(BaseModel):
    session_id: str
    events: List[dict]

# --- Endpoints ---

@router.post("/sessions", response_model=SessionCreateResponse)
async def create_session(request: SessionCreateRequest):
    """
    Creates a new session and returns the ID + WebSocket URL.
    This allows the frontend to have a valid session before connecting.
    """
    session_id = str(uuid.uuid4())
    
    # Pre-create in DB (Optional, but good for validity check)
    await Database.create_session(session_id, request.user_id)
    
    return {
        "session_id": session_id,
        "websocket_url": f"/ws/session/{session_id}" 
        # In production, prefix with full domain from config
    }

@router.get("/sessions/{session_id}/history", response_model=SessionHistoryResponse)
async def get_session_history(session_id: str):
    """
    Fetches the full event log for a session. 
    Useful for re-hydrating chat UI or viewing past conversations.
    """
    try:
        events = await Database.get_session_history(session_id)
        if not events:
            # Check if session exists at all? 
            # For now, empty list is fine or 404 if invalid.
            pass
            
        return {
            "session_id": session_id,
            "events": events
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

class SessionMetadataResponse(BaseModel):
    session_id: str
    duration_seconds: Optional[int] = None
    summary: Optional[str] = None
    created_at: str

@router.get("/sessions/{session_id}", response_model=SessionMetadataResponse)
async def get_session_metadata(session_id: str):
    """
    Fetches session metadata including the generated summary.
    """
    try:
        session = await Database.get_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
            
        return session
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
