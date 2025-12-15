import React from 'react';
import StatusIndicator from './StatusIndicator';

const Header = ({ connected, onEndSession }) => {
    return (
        <header className="fixed top-0 left-0 right-0 bg-white/80 backdrop-blur-md border-b border-gray-100 z-50 h-16">
            <div className="max-w-4xl mx-auto px-4 h-full flex items-center justify-between">
                <div className="flex items-center space-x-3">
                    <div className="w-8 h-8 bg-indigo-600 rounded-lg flex items-center justify-center">
                        <span className="text-white font-bold text-lg">AI</span>
                    </div>
                    <h1 className="text-lg font-bold text-slate-800 tracking-tight">Enterprise Chat</h1>
                </div>

                <div className="flex items-center space-x-4">
                    <StatusIndicator connected={connected} />
                    <button
                        onClick={onEndSession}
                        className="text-sm font-medium text-gray-500 hover:text-red-600 transition-colors"
                        title="End Session"
                    >
                        <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor" className="w-5 h-5">
                            <path strokeLinecap="round" strokeLinejoin="round" d="M15.75 9V5.25A2.25 2.25 0 0013.5 3h-6a2.25 2.25 0 00-2.25 2.25v13.5A2.25 2.25 0 007.5 21h6a2.25 2.25 0 002.25-2.25V15m3 0l3-3m0 0l-3-3m3 3H9" />
                        </svg>
                    </button>
                </div>
            </div>
        </header>
    );
};

export default Header;
