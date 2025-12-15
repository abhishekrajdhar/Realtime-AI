import React, { useState, useEffect, useCallback, useRef } from 'react';
import { createSession } from '../utils/session';
import { WebSocketClient } from '../api/websocket';
import Header from '../components/Header';
import ChatWindow from '../components/ChatWindow';

// Add Fetch Summary function
async function fetchSummary(sessionId) {
    try {
        const res = await fetch(`/api/sessions/${sessionId}`);
        if (!res.ok) return null;
        return await res.json();
    } catch (e) {
        return null;
    }
}

const ChatPage = () => {
    const [sessionId, setSessionId] = useState(null);
    const [connected, setConnected] = useState(false);
    const [statusText, setStatusText] = useState('Initializing...');
    const [messages, setMessages] = useState([]);
    const [inputText, setInputText] = useState('');
    const [isStreaming, setIsStreaming] = useState(false);
    const [summary, setSummary] = useState(null);
    const wsRef = useRef(null);

    // Initial Setup
    useEffect(() => {
        const init = async () => {
            try {
                setStatusText('Creating Session...');
                const sid = await createSession();
                setSessionId(sid);

                setStatusText(`Connecting to WS (${sid.slice(0, 4)})...`);

                wsRef.current = new WebSocketClient(sid, {
                    onOpen: () => {
                        setConnected(true);
                        setStatusText('Connected');
                    },
                    onClose: () => {
                        setConnected(false);
                        setStatusText('Disconnected (Socket Closed)');
                    },
                    onError: (err) => {
                        setConnected(false);
                        setStatusText('Connection Error');
                        console.error("WS Error:", err);
                    },
                    onMessage: handleWsMessage
                });

                wsRef.current.connect();

                // Add System Start
                addMessage({ role: 'system', content: `Session Started: ${sid.slice(0, 8)}...` });
            } catch (e) {
                console.error("Init Error", e);
                setStatusText(`Failed: ${e.message}`);
                addMessage({ role: 'system', content: `Failed to initialize: ${e.message}` });
            }
        };
        init();

        return () => {
            if (wsRef.current) wsRef.current.disconnect();
        };
    }, []);

    // Summary Polling
    useEffect(() => {
        let interval;
        if (!connected && sessionId && statusText.includes("Disconnected")) {
            // Start polling for summary if not already present
            if (summary) return;

            setStatusText('Fetching Summary...');
            interval = setInterval(async () => {
                console.log("Polling for summary...");
                const data = await fetchSummary(sessionId);
                if (data && data.summary) {
                    setSummary(data.summary);
                    setStatusText('Session Ended. Summary Available.');
                    clearInterval(interval);
                }
            }, 3000);
        }
        return () => clearInterval(interval);
    }, [connected, sessionId, statusText, summary]);

    const handleWsMessage = useCallback((data) => {
        if (data.type === 'token') {
            setIsStreaming(true);
            setMessages(prev => {
                const last = prev[prev.length - 1];
                if (last && last.role === 'assistant') {
                    // Update existing bubble
                    return [
                        ...prev.slice(0, -1),
                        { ...last, content: last.content + data.content }
                    ];
                } else {
                    // New bubble
                    return [...prev, { role: 'assistant', content: data.content }];
                }
            });
        } else if (data.type === 'ai_message') {
            setIsStreaming(false);
        } else if (data.type === 'tool_start') {
            addMessage({ role: 'system', content: `Using tool: ${data.tool_name}...` });
        } else if (data.type === 'error') {
            addMessage({ role: 'system', content: `Error: ${data.details}` });
        }
    }, []);

    const addMessage = (msg) => {
        setMessages(prev => [...prev, msg]);
    };

    const handleSend = (e) => {
        e.preventDefault();
        if (!inputText.trim() || !connected) return;

        // Optimistic UI update
        addMessage({ role: 'user', content: inputText });
        wsRef.current.send('user_message', inputText);
        setInputText('');
    };

    const handleEndSession = async () => {
        if (wsRef.current) {
            wsRef.current.disconnect();
            // Manually update state to ensure polling triggers immediately
            setConnected(false);
            setStatusText('Disconnected (Socket Closed)');
        }
    };

    const handleNewSession = () => {
        window.location.reload();
    };

    return (
        <div className="flex flex-col h-screen bg-white relative">
            <Header connected={connected} onEndSession={handleEndSession} />

            {/* Status Bar for Debugging */}
            {!connected && (
                <div className="bg-amber-100 text-amber-800 text-xs text-center py-1">
                    Status: {statusText}
                </div>
            )}

            {/* Summary Modal/Overlay */}
            {summary && (
                <div className="absolute inset-0 z-50 bg-black/50 flex items-center justify-center p-4">
                    <div className="bg-white rounded-xl shadow-2xl max-w-2xl w-full p-8 space-y-4 animate-in fade-in zoom-in duration-300">
                        <div className="flex items-center justify-between border-b pb-4">
                            <h2 className="text-2xl font-bold text-gray-800">Session Summary</h2>
                            <button onClick={handleNewSession} className="text-gray-400 hover:text-gray-600">
                                <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={2} stroke="currentColor" className="w-6 h-6">
                                    <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
                                </svg>
                            </button>
                        </div>
                        <div className="prose prose-indigo max-w-none text-gray-600 leading-relaxed">
                            {summary}
                        </div>
                        <div className="pt-4 flex justify-end">
                            <button
                                onClick={handleNewSession}
                                className="bg-indigo-600 text-white px-6 py-2 rounded-lg hover:bg-indigo-700 transition"
                            >
                                Start New Session
                            </button>
                        </div>
                    </div>
                </div>
            )}

            <ChatWindow messages={messages} isStreaming={isStreaming} />

            <div className="fixed bottom-0 left-0 right-0 bg-white/90 backdrop-blur border-t border-gray-100 p-4">
                <form onSubmit={handleSend} className="max-w-4xl mx-auto relative flex items-center">
                    <input
                        type="text"
                        value={inputText}
                        onChange={(e) => setInputText(e.target.value)}
                        placeholder={connected ? "Type a message..." : statusText}
                        disabled={!connected}
                        className="w-full bg-slate-100 text-slate-800 rounded-full pl-6 pr-14 py-4 focus:outline-none focus:ring-2 focus:ring-indigo-500 transition-all font-medium disabled:opacity-50"
                    />
                    <button
                        type="submit"
                        disabled={!connected || !inputText.trim()}
                        className="absolute right-2 p-2 bg-indigo-600 rounded-full text-white hover:bg-indigo-700 disabled:bg-gray-300 transition-colors"
                    >
                        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" className="w-5 h-5">
                            <path d="M3.478 2.405a.75.75 0 00-.926.94l2.832 10.457 14.12 1.34-14.12 1.341-2.832 10.457a.75.75 0 00.926.94 20.219 20.219 0 0011.598-6.427 19.985 19.985 0 004.97-10.473.75.75 0 00-.01-.397A19.985 19.985 0 0015.076 2.41a20.219 20.219 0 00-11.598-.005z" />
                        </svg>
                    </button>
                </form>
            </div>
        </div>
    );
};

export default ChatPage;
