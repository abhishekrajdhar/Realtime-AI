import React, { useRef, useEffect } from 'react';
import MessageBubble from './MessageBubble';

const ChatWindow = ({ messages, isStreaming }) => {
    const bottomRef = useRef(null);

    useEffect(() => {
        bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
    }, [messages, isStreaming]);

    return (
        <div className="flex-1 w-full bg-slate-50 pt-20 pb-24 overflow-y-auto chat-scroll min-h-screen">
            <div className="max-w-4xl mx-auto px-2">
                {messages.map((msg, index) => (
                    <MessageBubble
                        key={index}
                        role={msg.role}
                        content={msg.content}
                        isStreaming={index === messages.length - 1 && isStreaming && msg.role === 'assistant'}
                    />
                ))}
                {messages.length === 0 && (
                    <div className="text-center text-gray-400 mt-20">
                        <p>Start the conversation...</p>
                    </div>
                )}
                <div ref={bottomRef} className="h-4" />
            </div>
        </div>
    );
};

export default ChatWindow;
