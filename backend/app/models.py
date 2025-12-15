from pydantic import BaseModel, Field
from typing import Optional, Literal, Dict, Any, Union

# --- WebSocket Message Models (Client -> Server) ---

class WSMessage(BaseModel):
    type: str

class UserTextMessage(WSMessage):
    type: Literal["user_message"]
    content: str

class KeepAlive(WSMessage):
    type: Literal["ping"]

# --- WebSocket Message Models (Server -> Client) ---

class ServerMessage(BaseModel):
    type: str

class TokenStream(ServerMessage):
    """Real-time token chunk from LLM."""
    type: Literal["token"]
    content: str

class ToolCallStart(ServerMessage):
    """Notify client that a tool is being executed."""
    type: Literal["tool_start"]
    tool_name: str
    tool_args: Dict[str, Any]

class ToolResult(ServerMessage):
    """Result of the tool execution."""
    type: Literal["tool_result"]
    tool_name: str
    result: str

class AIMessageFull(ServerMessage):
    """Final aggregated response (optional, or for state sync)."""
    type: Literal["ai_message"]
    content: str
    
class ErrorMessage(ServerMessage):
    type: Literal["error"]
    details: str

# --- Internal Models ---

class SessionSummary(BaseModel):
    session_id: str
    summary: str
    duration_seconds: float
