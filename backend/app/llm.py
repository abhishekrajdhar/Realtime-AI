import json
from openai import AsyncOpenAI
from app.config import settings
from app.tools import TOOLS_DEFINITIONS, AVAILABLE_TOOLS
from typing import AsyncGenerator, List, Dict, Any, Optional

client = AsyncOpenAI(
    api_key=settings.GEMINI_API_KEY,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

class LLMService:
    @staticmethod
    async def chat_stream(messages: List[Dict[str, Any]]) -> AsyncGenerator[Dict[str, Any], None]:
        """
        Streams response from LLM. Handles Function Calling internally using recursion or loop.
        Yields chunks of data: {"type": "token", "content": "..."} or {"type": "tool_start", ...}
        """
        # We need a loop to handle potential multiple tool calls in sequence
        current_messages = messages.copy()
        
        while True:
            stream = await client.chat.completions.create(
                model=settings.LLM_MODEL,
                messages=current_messages,
                tools=TOOLS_DEFINITIONS,
                tool_choice="auto",
                stream=True
            )

            tool_calls = []
            current_tool_call = None
            
            async for chunk in stream:
                delta = chunk.choices[0].delta
                
                # 1. Handle Text Content
                if delta.content:
                    yield {"type": "token", "content": delta.content}
                
                # 2. Handle Tool Calls (streaming)
                if delta.tool_calls:
                    for tc in delta.tool_calls:
                        if tc.index is not None:
                            # If new tool call index, likely initializing or switching
                            if len(tool_calls) <= tc.index:
                                tool_calls.append({"id": "", "function": {"name": "", "arguments": ""}})
                            
                            t_call = tool_calls[tc.index]
                            
                            if tc.id:
                                t_call["id"] += tc.id
                            
                            if tc.function:
                                if tc.function.name:
                                    t_call["function"]["name"] += tc.function.name
                                if tc.function.arguments:
                                    t_call["function"]["arguments"] += tc.function.arguments

            # If tool calls were detected during the stream
            if tool_calls:
                # Add the assistant's request to history
                current_messages.append({
                    "role": "assistant", 
                    "content": None, 
                    "tool_calls": tool_calls
                })
                
                for tool_call in tool_calls:
                    func_name = tool_call["function"]["name"]
                    func_args_str = tool_call["function"]["arguments"]
                    call_id = tool_call["id"]
                    
                    try:
                        func_args = json.loads(func_args_str)
                    except json.JSONDecodeError:
                        func_args = {}
                    
                    # Notify Client of Tool Execution
                    yield {
                        "type": "tool_start", 
                        "tool_name": func_name, 
                        "tool_args": func_args
                    }
                    
                    # Execute Tool
                    function_to_call = AVAILABLE_TOOLS.get(func_name)
                    if function_to_call:
                        tool_output = await function_to_call(**func_args)
                    else:
                        tool_output = json.dumps({"error": f"Tool {func_name} not found"})
                    
                    # Notify Client of Result (Optional, but good for UX)
                    yield {
                        "type": "tool_result",
                        "tool_name": func_name,
                        "result": tool_output
                    }
                    
                    # Add result to history
                    current_messages.append({
                        "tool_call_id": call_id,
                        "role": "tool",
                        "name": func_name,
                        "content": tool_output
                    })
                
                # Loop continues to send tool outputs back to LLM for final response
                continue
            
            # If no tool calls, we are done with this turn
            break

    @staticmethod
    async def generate_summary(history_text: str) -> str:
        """
        Non-streaming call to summarize a session.
        """
        response = await client.chat.completions.create(
            model=settings.LLM_MODEL,
            messages=[
                {"role": "system", "content": "Summarize the following conversation concisely in 2-3 sentences."},
                {"role": "user", "content": history_text}
            ],
            stream=False
        )
        return response.choices[0].message.content
