# Realtime AI Backend (with React Frontend)

A high-performance, full-stack conversational AI application demonstrating **Realtime WebSockets**, **LLM Streaming**, **Tool Calling**, and **Asynchronous Persistence**.

## 🚀 Features

- **Realtime Communication**: Bi-directional WebSocket streaming for low-latency chat.
- **LLM Streaming**: Tokens are streamed instantly from Gemini (via OpenAI adapter) to the client.
- **Stateful Sessions**: Conversation history is maintained in memory for speed and persisted to Supabase for durability.
- **Tool Use**: The AI can "pause" generation to execute server-side tools (e.g., `fetch_internal_data`) and resume.
- **Async Architecture**: Built with FastAPI and asyncio to handle concurrent connections non-blocking.
- **Auto-Summarization**: Automatically generates a session summary when the user disconnects.
- **Modern Frontend**: React + Vite + Tailwind CSS UI for a professional chat experience.

## 🛠 Tech Stack

### Backend
- **Framework**: FastAPI (Python 3.10+)
- **Database**: Supabase (PostgreSQL)
- **LLM**: Gemini 2.0 Flash (via OpenAI SDK)
- **Server**: Uvicorn (ASGI)

### Frontend
- **Library**: React 18
- **Build Tool**: Vite
- **Styling**: Tailwind CSS
- **Protocol**: Raw WebSockets

## 📋 Prerequisites

- **Python 3.10+**
- **Node.js 18+**
- **Supabase Account**: You need a project URL and Service Role Key.
- **Gemini API Key**: From Google AI Studio.

## ⚙️ Installation & Setup

### 1. Database Setup (Supabase)
1.  Go to your Supabase Dashboard -> **SQL Editor**.
2.  Copy the content of `backend/schema.sql` and run it.
    - This creates the `sessions` and `session_events` tables.

### 2. Backend Setup
Navigate to the backend folder:
```bash
cd backend
```

Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

Install dependencies:
```bash
pip install -r requirements.txt
```

Configure Environment:
Create a `.env` file in `backend/` with the following:
```env
SUPABASE_URL="https://your-project.supabase.co"
SUPABASE_KEY="your-service-role-key"
GEMINI_API_KEY="your-gemini-key"
LLM_MODEL="gemini-2.0-flash-exp"
CORS_ORIGINS=["http://localhost:5173"]
```

Run the Server:
```bash
uvicorn app.main:app --reload
```
*Server runs at `http://localhost:8000`*

### 3. Frontend Setup
Open a **new terminal** and navigate to the frontend folder:
```bash
cd frontend
```

Install dependencies:
```bash
npm install
```

Run the Development Server:
```bash
npm run dev
```
*Frontend runs at `http://localhost:5173`*

## 🔗 How It Works (Workflow)

1.  **Session Creation**: 
    - Frontend calls `POST /api/sessions` -> Backend creates record in DB -> Returns `session_id`.
2.  **Socket Connect**: 
    - Frontend connects to `ws://localhost:8000/ws/session/{session_id}`.
    - Backend loads session state.
3.  **Realtime Loop**:
    - User sends message -> Backend logs to DB.
    - Backend sends context to LLM.
    - LLM streams tokens -> Backend forwards to Client.
    - **Tool Handling**: If LLM calls a tool, Backend executes it, logs result, and feeds back to LLM.
4.  **Disconnect**:
    - Client closes tab.
    - Backend triggers background task -> Generates Summary -> Updates Session Record.

### ✨ Session Summaries
When a session ends (user clicks "End Session" or disconnects), the backend automatically generates a concise summary of the conversation using the LLM. 
- **Frontend**: The "End Session" button disconnects the chat and polls for this summary, displaying it in a modal overlay.
- **Backend**: The `summarizer.py` module handles this asynchronously to ensure no blocking.

## 📁 Project Structure

```
├── backend/
│   ├── app/
│   │   ├── main.py        # FastAPI Entrypoint
│   │   ├── websocket.py   # WS Handler
│   │   ├── llm.py         # LLM Logic
│   │   ├── db.py          # Database Layer
│   │   └── ...
│   ├── schema.sql         # DB Schema
│   └── requirements.txt
└── frontend/             # React App
    ├── src/
    │   ├── api/          # WS Logic
    │   ├── components/   # UI Components
    │   └── ...
    └── vite.config.js
```

## 🛡 Design Choices

- **Gemini via OpenAI SDK**: We use the OpenAI Client library but point it to Google's endpoint. This allows us to use robust, standard libraries while leveraging Gemini's cost/speed.
- **Upsert Logic**: We use `upsert` for session creation to gracefully handle cases where the WebSocket reconnects to an existing session ID.
- **Async Wrapper**: Supabase's Python client is synchronous. We wrapped calls in `asyncio.to_thread` to ensure the WebSocket server remains non-blocking under load.
