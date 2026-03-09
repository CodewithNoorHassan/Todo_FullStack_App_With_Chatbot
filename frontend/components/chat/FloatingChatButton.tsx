'use client';

import React, { useState, useEffect } from 'react';
import { Bot } from 'lucide-react';
import PremiumChatContainer from '@/components/chat/PremiumChatContainer';

interface FloatingChatButtonProps {
  userId: string;
}

const FloatingChatButton: React.FC<FloatingChatButtonProps> = ({ userId }) => {
  const [isOpen, setIsOpen] = useState(false);
  const [isMounted, setIsMounted] = useState(false);

  useEffect(() => { setIsMounted(true); }, []);
  if (!isMounted) return null;

  return (
    <>
      {/* ── TRIGGER BUTTON ── */}
      {!isOpen && (
        <button
          onClick={() => setIsOpen(true)}
          className="fixed bottom-6 right-6 z-[100] w-14 h-14 bg-gradient-to-br from-blue-600 to-indigo-700 hover:from-blue-500 hover:to-indigo-600 rounded-[18px] flex items-center justify-center shadow-[0_8px_30px_rgba(59,130,246,0.4)] hover:shadow-[0_12px_40px_rgba(59,130,246,0.5)] transition-all duration-300 hover:scale-110 active:scale-95"
        >
          <Bot className="w-6 h-6 text-white" />
        </button>
      )}

      {/* ── SIDE DRAWER ── */}
      {isOpen && (
        <>
          {/* Backdrop (mobile only) */}
          <div
            className="sm:hidden fixed inset-0 bg-black/60 backdrop-blur-sm z-[998]"
            onClick={() => setIsOpen(false)}
          />

          {/* Panel */}
          <div className="fixed right-0 top-0 bottom-0 z-[999] w-full sm:w-[420px] flex flex-col shadow-[−30px_0_80px_rgba(0,0,0,0.6)] border-l border-[#1a2333]">
            <PremiumChatContainer userId={userId} onClose={() => setIsOpen(false)} />
          </div>
        </>
      )}
    </>
  );
};

export default FloatingChatButton;