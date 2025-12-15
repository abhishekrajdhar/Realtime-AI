import React, { memo } from 'react';

const MessageBubble = memo(({ role, content, isStreaming }) => {
    const isUser = role === 'user';
    const isSystem = role === 'system';

    if (isSystem) {
        return (
            <div className="flex justify-center my-4">
                <span className="text-xs text-gray-400 bg-gray-100 px-3 py-1 rounded-full">
                    {content}
                </span>
            </div>
        );
    }

    return (
        <div className={`flex w-full mt-2 space-x-3 max-w-3xl mx-auto px-4 py-2 ${isUser ? 'justify-end' : 'justify-start'}`}>
            <div className={`relative max-w-[85%] rounded-lg px-5 py-3.5 shadow-sm leading-relaxed ${isUser
                    ? 'bg-indigo-600 text-white rounded-br-none'
                    : 'bg-white border border-gray-100 text-gray-800 rounded-bl-none shadow-sm'
                }`}>
                <div className="text-sm font-normal whitespace-pre-wrap break-words">
                    {content}
                    {isStreaming && (
                        <span className="inline-block w-2 h-4 ml-1 align-middle bg-indigo-400 animate-pulse"></span>
                    )}
                </div>
            </div>
        </div>
    );
});

export default MessageBubble;
