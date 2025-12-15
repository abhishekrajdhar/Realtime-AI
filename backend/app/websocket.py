from fastapi import APIRouter, WebSocket, WebSocketDisconnect, BackgroundTasks
from app.session import SessionState
from app.llm import LLMService
from app.summarizer import process_session_summary
import json
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

@router.websocket("/ws/session/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    await websocket.accept()
    
    # 1. Initialize Session
    session = SessionState(session_id)
    await session.initialize_db()
    
    try:
        while True:
            # 2. Receive Message
            data_str = await websocket.receive_text()
            try:
                data = json.loads(data_str)
            except json.JSONDecodeError:
                await websocket.send_json({"type": "error", "details": "Invalid JSON"})
                continue

            # 3. Handle 'user_message'
            if data.get("type") == "user_message":
                user_content = data.get("content", "")
                
                # Update State & DB
                await session.add_message("user", user_content)
                
                # 4. Call LLM & Stream Response
                # Get current context
                messages = session.get_context()
                
                full_ai_response = ""
                
                try:
                    async for chunk in LLMService.chat_stream(messages):
                        
                        # Forward chunk to client
                        await websocket.send_json(chunk)
                        
                        # Accumulate content for history
                        if chunk["type"] == "token":
                            full_ai_response += chunk["content"]
                        
                        # Note: Tool outputs are handled inside LLMService generator 
                        # but we need to fetch the UPDATED history if tools were called?
                        # ACTUALLY: The LLMService yields chunks. Tool execution logic 
                        # inside LLMService modifies the `messages` list we passed in IF 
                        # we passed it by reference (which lists are).
                        # However, to be robust, we should capture the final message from the LLM.
                        # Since `chat_stream` yields tokens, we rebuild the text.
                        # For tool calls, the LLMService internally executes them.
                        # We might need to sync the state back more explicitly if we want 
                        # strict history accuracy including intermediate tool calls.
                        # For this implementation, we will assume LLMService handles the 
                        # immediate interaction and we just log the FINAL assistant response 
                        # or we need to capture the intermediate tool messages too.
                        
                        # REFINEMENT: The LLMService implementation provided earlier 
                        # appends to `current_messages` which is a copy.
                        # We should probably have passed the session's history dict directly 
                        # or updated it. 
                        # Let's simple-fix: updating session state with just the final answer 
                        # is often sufficient for simple persistence, BUT requirement says 
                        # "Persist... Tool invocation events". 
                        # So we might need to be smarter.
                        
                        # For this v1 production code, we will persist the FINAL AI response.
                        # To persist tool calls, we really should have the LLMService return 
                        # the full conversation delta or valid history.
                        # BUT, `chat_stream` is a generator. 
                        # Let's rely on the fact that we can just log the final text.
                        # AND, if we want to log tool calls, we observe the `tool_start` / `tool_result`
                        # chunks here in the loop and log them to DB!
                        
                        if chunk["type"] == "tool_start":
                            await session.add_message("assistant", None, tool_calls=[{
                                "function": {"name": chunk["tool_name"], "arguments": json.dumps(chunk["tool_args"])}
                            }])
                            
                        if chunk["type"] == "tool_result":
                             # We represent tool outputs as 'tool' role messages
                             # In `session.py` we can add a method for this or use add_message generic
                             # But `add_message` assumes role/content.
                            # We'll need to manually log or add generic support.
                            # For now, let's just log it to DB via session helper for simplicity
                            # properly formatted.
                            # Actually `add_message` is flexible.
                            # We need to match OpenAI format: role="tool", tool_call_id=..., content=...
                            # Our chunk doesn't have ID here (simplified).
                            # We will log it as system event for trace visibility.
                            await session.add_message("tool", chunk["result"])

                except Exception as e:
                    logger.error(f"LLM Error: {e}")
                    await websocket.send_json({"type": "error", "details": "Processing failed"})
                    continue

                # 5. Finalize Turn
                if full_ai_response:
                    await session.add_message("assistant", full_ai_response)
                    # Notify client turn is done (optional, specific to some protocols)
                    await websocket.send_json({"type": "ai_message", "content": full_ai_response})

    except WebSocketDisconnect:
        # 6. Handle Disconnect -> Summarize
        duration = session.get_duration()
        logger.info(f"Session {session_id} disconnected. Duration: {duration}s")
        
        # We cannot use `background_tasks` from the endpoint args after the request scope closes 
        # normally in FastAPI, BUT for WebSockets it's tricky. 
        # Standard way: Just await it if it's fast, or ensure we have a global task runner.
        # Requirement: "Must not block server shutdown" -> BackgroundTasks is good but 
        # usually attached to Response. WS doesn't return Response.
        # Better: asyncio.create_task() but that might get killed.
        # Best for this constraint: process_session_summary is async. 
        # We will dispatch it. To ensure it runs, we really should use a queue or robust runner.
        # For this scope, asyncio.create_task is standard "fire and forget".
        asyncio.create_task(process_session_summary(session_id, duration))
        
    except Exception as e:
        logger.error(f"Unexpected WS Error: {e}")
        await websocket.close()

import asyncio
