import json
import asyncio
from typing import Dict, Any, Callable

# --- Mock Internal Data Tool ---

async def fetch_internal_data(query: str) -> str:
    """
    Simulates fetching data from an internal company knowledge base or API.
    In production, this would make an HTTP request to an internal microservice.
    """
    # Simulate network latency
    await asyncio.sleep(0.5) 
    
    # Mock Logic
    if "pricing" in query.lower():
        return json.dumps({"item": "Premium Subscription", "price": "$199/month", "currency": "USD"})
    elif "status" in query.lower():
        return json.dumps({"system_status": "Operational", "uptime": "99.98%"})
    else:
        return json.dumps({"error": "No data found for query", "query": query})

# --- Tool Registry ---
# Definition schema compatible with OpenAI Function Calling
TOOLS_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "fetch_internal_data",
            "description": "Fetch specific internal data about pricing, system status, or other company info.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The search query or topic to look up (e.g., 'pricing', 'system status')."
                    }
                },
                "required": ["query"]
            }
        }
    }
]

# Map function names to actual callables
AVAILABLE_TOOLS: Dict[str, Callable] = {
    "fetch_internal_data": fetch_internal_data
}
