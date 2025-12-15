import React from 'react';

const StatusIndicator = ({ connected }) => {
    return (
        <div className="flex items-center space-x-2 bg-gray-50 px-3 py-1.5 rounded-full border border-gray-200">
            <div className={`w-2.5 h-2.5 rounded-full ${connected ? 'bg-emerald-500' : 'bg-rose-500 animate-pulse'}`}></div>
            <span className={`text-xs font-medium ${connected ? 'text-gray-600' : 'text-rose-600'}`}>
                {connected ? 'Live Configured' : 'Disconnected'}
            </span>
        </div>
    );
};

export default StatusIndicator;
