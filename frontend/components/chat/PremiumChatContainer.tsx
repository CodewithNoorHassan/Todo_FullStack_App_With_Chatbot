'use client';

import React, { useState, useEffect, useRef, useCallback } from 'react';
import {
  Bot, User, Send, Loader2, X, Sparkles, Maximize2, Minimize2,
  Plus, List, CheckCircle, HelpCircle, FileText, Lightbulb, Zap,
  ChevronRight, Trash2, MessageSquare, ArrowDown,
} from 'lucide-react';
import { toast } from 'sonner';
import { apiClient } from '@/lib/api/api-client';

/* ────────────────────── Types ────────────────────── */
interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: string | Date;
}

interface PremiumChatContainerProps {
  userId: string;
  onClose?: () => void;
}

/* ────────────────────── Data ────────────────────── */
const QUICK_ACTIONS = [
  { label: 'Help me', icon: HelpCircle, msg: 'How can you help me?', color: '#fbbf24' },
  { label: 'Summarize', icon: FileText, msg: 'Summarize my current tasks.', color: '#818cf8' },
  { label: 'Explain', icon: Lightbulb, msg: 'Explain how to use the dashboard.', color: '#34d399' },
  { label: 'Suggest', icon: Zap, msg: 'Suggest productive things I can do.', color: '#f472b6' },
];

const SUGGESTIONS = [
  { id: '1', label: 'What can you do?', icon: Sparkles, gradient: 'from-violet-500/20 to-purple-600/20' },
  { id: '2', label: 'Add a new task', icon: Plus, gradient: 'from-blue-500/20 to-cyan-500/20' },
  { id: '3', label: 'Show my tasks', icon: List, gradient: 'from-emerald-500/20 to-green-500/20' },
  { id: '4', label: 'Complete a task', icon: CheckCircle, gradient: 'from-amber-500/20 to-orange-500/20' },
];

/* ────────────────────── Component ────────────────────── */
const PremiumChatContainer: React.FC<PremiumChatContainerProps> = ({ userId, onClose }) => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [showScrollBtn, setShowScrollBtn] = useState(false);
  const scrollRef = useRef<HTMLDivElement>(null);
  const bottomRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  /* Auto-scroll */
  const scrollToBottom = useCallback(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, []);

  useEffect(() => { scrollToBottom(); }, [messages, isLoading, scrollToBottom]);

  /* Scroll-to-bottom button visibility */
  const handleScroll = useCallback(() => {
    const el = scrollRef.current;
    if (!el) return;
    const distFromBottom = el.scrollHeight - el.scrollTop - el.clientHeight;
    setShowScrollBtn(distFromBottom > 120);
  }, []);

  /* ── Send Message ── */
  const sendMessage = useCallback(async (text: string) => {
    if (!text.trim() || isLoading) return;
    const content = text.trim();
    setInputValue('');

    // optimistic user bubble
    const userMsg: Message = {
      id: `u-${Date.now()}`,
      role: 'user',
      content,
      timestamp: new Date().toISOString(),
    };
    setMessages(prev => [...prev, userMsg]);
    setIsLoading(true);

    try {
      const resp = await apiClient.sendChatMessage(userId, content, conversationId || undefined);
      if (!conversationId) setConversationId(resp.conversation_id);
      setMessages(resp.messages as Message[]);
      
      // Check if assistant response mentions a task operation and dispatch event
      const assistantMsg = resp.messages[resp.messages.length - 1];
      if (assistantMsg && assistantMsg.role === 'assistant') {
        const lower = assistantMsg.content.toLowerCase();
        if (
          lower.includes('created your task') ||
          lower.includes('task deleted') ||
          lower.includes('task marked') ||
          lower.includes('your tasks') ||
          lower.includes('task updated')
        ) {
          window.dispatchEvent(new CustomEvent('chat:task-operation', { 
            detail: { message: assistantMsg.content, operation: 'task_modified' } 
          }));
        }
      }
    } catch (err: any) {
      console.error('Chat error:', err);
      // Show error but keep messages visible
      const errMsg: Message = {
        id: `e-${Date.now()}`,
        role: 'assistant',
        content: '⚠️ ' + (err?.message || 'Connection failed. Please log out and log in again, then retry.'),
        timestamp: new Date().toISOString(),
      };
      setMessages(prev => [...prev, errMsg]);
    } finally {
      setIsLoading(false);
      inputRef.current?.focus();
    }
  }, [userId, conversationId, isLoading]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    sendMessage(inputValue);
  };

  const clearChat = () => {
    setMessages([]);
    setConversationId(null);
    toast.success('Chat cleared');
  };

  const hasMessages = messages.length > 0;

  /* ────────────────────── RENDER ────────────────────── */
  return (
    <div className="flex flex-col h-full w-full overflow-hidden" style={{ background: 'linear-gradient(180deg, #0c1222 0%, #0a0f1a 100%)' }}>

      {/* ═══════════════ HEADER ═══════════════ */}
      <div className="shrink-0 relative z-10" style={{ background: 'linear-gradient(135deg, #111827 0%, #1e293b 100%)', borderBottom: '1px solid rgba(148,163,184,0.08)' }}>
        {/* Top bar */}
        <div className="flex items-center justify-between px-5 pt-5 pb-3">
          <div className="flex items-center gap-3">
            {/* Logo */}
            <div className="relative">
              <div className="w-11 h-11 rounded-2xl flex items-center justify-center shadow-lg" style={{ background: 'linear-gradient(135deg, #6366f1 0%, #8b5cf6 50%, #a78bfa 100%)', boxShadow: '0 8px 24px rgba(99,102,241,0.35)' }}>
                <Bot size={22} className="text-white" strokeWidth={2.5} />
              </div>
              <div className="absolute -bottom-0.5 -right-0.5 w-3.5 h-3.5 rounded-full border-[2.5px]" style={{ background: '#10b981', borderColor: '#111827' }} />
            </div>
            <div>
              <h1 className="text-[15px] font-bold text-white tracking-tight">TaskMaster AI</h1>
              <div className="flex items-center gap-1.5">
                <span className="w-[5px] h-[5px] rounded-full bg-emerald-400 animate-pulse" />
                <span className="text-[11px] font-semibold text-emerald-400 tracking-wide">MCP Connected</span>
              </div>
            </div>
          </div>
          <div className="flex items-center gap-0.5">
            {hasMessages && (
              <button onClick={clearChat} className="p-2.5 rounded-xl text-slate-500 hover:text-white hover:bg-white/[0.06] transition-all duration-200" title="Clear chat">
                <Trash2 size={15} />
              </button>
            )}
            {onClose && (
              <button onClick={onClose} className="p-2.5 rounded-xl text-slate-500 hover:text-red-400 hover:bg-red-400/[0.08] transition-all duration-200">
                <X size={16} />
              </button>
            )}
          </div>
        </div>

        {/* Quick Action pills */}
        <div className="flex items-center gap-2 px-4 pb-4 overflow-x-auto" style={{ scrollbarWidth: 'none', msOverflowStyle: 'none' }}>
          {QUICK_ACTIONS.map(action => {
            const Icon = action.icon;
            return (
              <button
                key={action.label}
                onClick={() => sendMessage(action.msg)}
                disabled={isLoading}
                className="flex items-center gap-1.5 shrink-0 px-3.5 py-[7px] rounded-full border transition-all duration-200 active:scale-[0.96] disabled:opacity-40 disabled:cursor-not-allowed hover:border-opacity-60"
                style={{ background: 'rgba(255,255,255,0.03)', borderColor: 'rgba(148,163,184,0.12)' }}
              >
                <Icon size={13} style={{ color: action.color }} strokeWidth={2.5} />
                <span className="text-[12px] text-slate-300 font-medium whitespace-nowrap">{action.label}</span>
              </button>
            );
          })}
        </div>
      </div>

      {/* ═══════════════ MESSAGES AREA ═══════════════ */}
      <div ref={scrollRef} onScroll={handleScroll} className="flex-1 min-h-0 overflow-y-auto relative" style={{ scrollbarWidth: 'thin', scrollbarColor: 'rgba(148,163,184,0.15) transparent' }}>
        <div className="px-4 py-5 space-y-4 min-h-full flex flex-col">

          {/* EMPTY STATE */}
          {!hasMessages && (
            <div className="flex-1 flex flex-col items-center justify-center py-6">
              {/* Glowing orb */}
              <div className="relative mb-8">
                <div className="w-20 h-20 rounded-3xl flex items-center justify-center" style={{ background: 'linear-gradient(135deg, #6366f1 0%, #8b5cf6 50%, #a78bfa 100%)', boxShadow: '0 0 60px rgba(99,102,241,0.25), 0 0 120px rgba(99,102,241,0.1)' }}>
                  <MessageSquare size={32} className="text-white" strokeWidth={1.8} />
                </div>
                <div className="absolute -inset-4 rounded-3xl opacity-30 blur-xl" style={{ background: 'linear-gradient(135deg, #6366f1, #a78bfa)' }} />
              </div>

              <h2 className="text-lg font-bold text-white mb-1 tracking-tight">How can I help you?</h2>
              <p className="text-[13px] text-slate-500 mb-8 text-center max-w-[260px]">
                I can manage your tasks, answer questions, and help you stay productive.
              </p>

              {/* Suggestion cards */}
              <div className="w-full max-w-[320px] space-y-2.5">
                {SUGGESTIONS.map(s => {
                  const Icon = s.icon;
                  return (
                    <button
                      key={s.id}
                      onClick={() => sendMessage(s.label)}
                      disabled={isLoading}
                      className="w-full flex items-center justify-between px-4 py-3.5 rounded-2xl border transition-all duration-200 group active:scale-[0.98] disabled:opacity-40"
                      style={{ background: 'rgba(255,255,255,0.02)', borderColor: 'rgba(148,163,184,0.08)' }}
                    >
                      <div className="flex items-center gap-3">
                        <div className={`w-9 h-9 rounded-xl bg-gradient-to-br ${s.gradient} flex items-center justify-center transition-transform duration-200 group-hover:scale-110`}>
                          <Icon size={16} className="text-white" strokeWidth={2} />
                        </div>
                        <span className="text-[13px] font-semibold text-slate-300 group-hover:text-white transition-colors">{s.label}</span>
                      </div>
                      <ChevronRight size={14} className="text-slate-700 group-hover:text-slate-400 transition-colors" />
                    </button>
                  );
                })}
              </div>

              <p className="text-[10px] text-slate-700 mt-6 font-medium tracking-wide">POWERED BY MCP PROTOCOL</p>
            </div>
          )}

          {/* MESSAGES */}
          {hasMessages && messages.map((msg, i) => {
            const isUser = msg.role === 'user';
            return (
              <div key={msg.id || i} className={`flex gap-2.5 ${isUser ? 'flex-row-reverse' : 'flex-row'} items-end`}>
                {/* Avatar */}
                <div className={`shrink-0 w-7 h-7 rounded-lg flex items-center justify-center ${isUser ? 'bg-slate-700/80' : ''
                  }`} style={!isUser ? { background: 'linear-gradient(135deg, #6366f1, #8b5cf6)' } : {}}>
                  {isUser ? <User size={13} className="text-slate-300" /> : <Bot size={13} className="text-white" />}
                </div>

                {/* Bubble */}
                <div className={`max-w-[80%] ${isUser ? 'items-end' : 'items-start'} flex flex-col`}>
                  <div
                    className={`px-4 py-2.5 text-[13.5px] leading-[1.65] whitespace-pre-wrap break-words ${isUser
                        ? 'rounded-2xl rounded-br-md text-white shadow-lg'
                        : 'rounded-2xl rounded-bl-md text-slate-200 border'
                      }`}
                    style={
                      isUser
                        ? { background: 'linear-gradient(135deg, #4f46e5, #6366f1)', boxShadow: '0 4px 20px rgba(79,70,229,0.25)' }
                        : { background: 'rgba(255,255,255,0.03)', borderColor: 'rgba(148,163,184,0.08)' }
                    }
                  >
                    {msg.content}
                  </div>
                  <span className="text-[10px] text-slate-700 mt-1 mx-2">
                    {new Date(msg.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                  </span>
                </div>
              </div>
            );
          })}

          {/* Typing indicator */}
          {isLoading && (
            <div className="flex gap-2.5 items-end">
              <div className="w-7 h-7 rounded-lg flex items-center justify-center" style={{ background: 'linear-gradient(135deg, #6366f1, #8b5cf6)' }}>
                <Bot size={13} className="text-white" />
              </div>
              <div className="px-4 py-3 rounded-2xl rounded-bl-md border" style={{ background: 'rgba(255,255,255,0.03)', borderColor: 'rgba(148,163,184,0.08)' }}>
                <div className="flex gap-1 items-center h-4">
                  <span className="w-[6px] h-[6px] bg-indigo-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                  <span className="w-[6px] h-[6px] bg-indigo-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                  <span className="w-[6px] h-[6px] bg-indigo-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
                </div>
              </div>
            </div>
          )}

          <div ref={bottomRef} className="h-1" />
        </div>

        {/* Scroll to bottom FAB */}
        {showScrollBtn && (
          <button
            onClick={scrollToBottom}
            className="sticky bottom-3 left-1/2 -translate-x-1/2 w-8 h-8 rounded-full bg-indigo-600/90 backdrop-blur-md flex items-center justify-center shadow-lg transition-all hover:bg-indigo-500"
          >
            <ArrowDown size={14} className="text-white" />
          </button>
        )}
      </div>

      {/* ═══════════════ INPUT BAR ═══════════════ */}
      <div className="shrink-0 px-4 pb-4 pt-3" style={{ borderTop: '1px solid rgba(148,163,184,0.06)' }}>
        <form onSubmit={handleSubmit}>
          <div
            className="flex items-center gap-2 rounded-2xl px-4 py-2.5 transition-all duration-300"
            style={{
              background: 'rgba(255,255,255,0.03)',
              border: inputValue
                ? '1.5px solid rgba(99,102,241,0.5)'
                : '1.5px solid rgba(148,163,184,0.08)',
              boxShadow: inputValue ? '0 0 0 4px rgba(99,102,241,0.06)' : 'none',
            }}
          >
            <input
              ref={inputRef}
              autoFocus
              type="text"
              placeholder="Ask me anything..."
              value={inputValue}
              onChange={e => setInputValue(e.target.value)}
              disabled={isLoading}
              className="flex-1 bg-transparent text-[13.5px] text-white placeholder:text-slate-600 focus:outline-none disabled:opacity-50 min-w-0"
            />
            <button
              type="submit"
              disabled={!inputValue.trim() || isLoading}
              className="shrink-0 w-8 h-8 rounded-xl flex items-center justify-center text-white transition-all duration-200 active:scale-90 disabled:opacity-30"
              style={{
                background: inputValue.trim() && !isLoading
                  ? 'linear-gradient(135deg, #6366f1, #8b5cf6)'
                  : 'rgba(148,163,184,0.08)',
                boxShadow: inputValue.trim() && !isLoading
                  ? '0 4px 12px rgba(99,102,241,0.3)'
                  : 'none',
              }}
            >
              {isLoading ? <Loader2 size={14} className="animate-spin" /> : <Send size={14} />}
            </button>
          </div>
        </form>
        <p className="text-[10px] text-slate-700 text-center mt-2 font-medium tracking-wider">TaskMaster AI · MCP Protocol</p>
      </div>
    </div>
  );
};

export default PremiumChatContainer;