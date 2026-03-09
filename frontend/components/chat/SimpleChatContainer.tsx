'use client';

import React, { useState, useEffect, useRef } from 'react';
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent } from "@/components/ui/card";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";
import { Separator } from "@/components/ui/separator";
import ChatErrorBoundary from './ErrorBoundary';
import {
  Send,
  RotateCcw,
  Loader2,
  Bot,
  User
} from "lucide-react";

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
}

interface Conversation {
  id: string;
  title: string | null;
  created_at: string;
  updated_at: string;
  message_count: number;
}

interface SimpleChatContainerProps {
  userId: string;
  initialMessages?: Message[];
  onClose?: () => void;
}

const SimpleChatContainer: React.FC<SimpleChatContainerProps> = ({ userId, initialMessages = [], onClose }) => {
  const [messages, setMessages] = useState<Message[]>(initialMessages);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [selectedConversationId, setSelectedConversationId] = useState<string | null>(null);
  const scrollAreaRef = useRef<HTMLDivElement>(null);

  // Load conversations on component mount
  useEffect(() => {
    const loadConversations = async () => {
      try {
        const response = await fetch(`/api/${userId}/conversations`, {
          headers: {
            'Authorization': `Bearer ${localStorage.getItem('auth_token') || ''}`
          }
        });

        if (!response.ok) {
          const errorData = await response.json().catch(() => ({}));
          throw new Error(errorData.detail || `Server responded with status ${response.status}`);
        }

        const data = await response.json();
        setConversations(data.conversations);
      } catch (err: any) {
        console.error('Error loading conversations:', err);
        // Don't show error for conversation loading since it's not critical for basic chat functionality
      }
    };

    loadConversations();
  }, [userId]);

  // Auto-scroll to bottom when messages change
  useEffect(() => {
    if (scrollAreaRef.current) {
      scrollAreaRef.current.scrollTop = scrollAreaRef.current.scrollHeight;
    }
  }, [messages]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputValue.trim() || isLoading) return;

    try {
      setIsLoading(true);
      setError(null);

      // Add user message to UI immediately
      const userMessage: Message = {
        id: Date.now().toString(),
        role: 'user',
        content: inputValue,
        timestamp: new Date()
      };

      setMessages(prev => [...prev, userMessage]);
      const currentValue = inputValue;
      setInputValue('');

      // Call the backend API
      const response = await fetch(`/api/${userId}/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('auth_token') || ''}` // Token is stored with this key in the auth system
        },
        body: JSON.stringify({
          message: currentValue,
          conversation_id: selectedConversationId // Use selected conversation ID if exists, otherwise null for new conversation
        })
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || `Server responded with status ${response.status}`);
      }

      const data = await response.json();

      // Add assistant response to messages
      const assistantMessage: Message = {
        id: data.messages[data.messages.length - 1].id,
        role: 'assistant',
        content: data.response,
        timestamp: new Date()
      };

      setMessages(prev => [...prev, assistantMessage]);

      // Update conversation list if this was a new conversation
      if (!selectedConversationId) {
        const newConversation = {
          id: data.conversation_id,
          title: currentValue.substring(0, 30) + (currentValue.length > 30 ? '...' : ''),
          created_at: new Date().toISOString(),
          updated_at: new Date().toISOString(),
          message_count: 2 // user message + assistant response
        };

        setConversations(prev => [newConversation, ...prev]);
        setSelectedConversationId(data.conversation_id);
      }
    } catch (err: any) {
      console.error('Error sending message:', err);
      setError(err.message || 'Failed to send message. Please try again.');

      // Add error message to the chat
      const errorMessage: Message = {
        id: `error-${Date.now()}`,
        role: 'assistant',
        content: err.message || 'Sorry, I encountered an error processing your request. Please try again.',
        timestamp: new Date()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleSelectConversation = async (conversationId: string) => {
    try {
      setIsLoading(true);
      const response = await fetch(`/api/${userId}/conversations/${conversationId}`, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('auth_token')}`
        }
      });

      if (response.ok) {
        const data = await response.json();
        setSelectedConversationId(conversationId);

        // Format messages for the UI
        const formattedMessages: Message[] = data.messages.map((msg: any) => ({
          id: msg.id,
          role: msg.role as 'user' | 'assistant',
          content: msg.content,
          timestamp: new Date(msg.timestamp)
        }));

        setMessages(formattedMessages);
      } else {
        throw new Error(`Server responded with status ${response.status}`);
      }
    } catch (err) {
      console.error('Error loading conversation:', err);
      setError('Failed to load conversation. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleNewConversation = () => {
    setMessages([]);
    setSelectedConversationId(null);
  };

  const handleRetry = () => {
    // For simplicity, we'll just clear the error message
    // In a real implementation, you might want to retry the last failed request
    setMessages(prev => prev.filter(msg => !msg.id.startsWith('error-')));
  };

  const formatTime = (date: Date) => {
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };

  return (
    <Card className="h-full flex flex-col border-0 shadow-none bg-transparent">
      <CardContent className="flex-1 flex flex-col p-0 h-full">
        <div className="flex flex-1 overflow-hidden flex-col h-full">
          {/* Messages Area */}
          <div className="flex-1 flex flex-col">
            <ScrollArea className="flex-1 p-4" ref={scrollAreaRef}>
              {messages.length === 0 ? (
                <div className="h-full flex flex-col items-center justify-center text-muted-foreground">
                  <div className="bg-gradient-to-br from-blue-500 to-indigo-500 p-3 rounded-full mb-4">
                    <Bot className="h-12 w-12 text-white" />
                  </div>
                  <h3 className="text-xl font-semibold text-white mb-2">AI Assistant</h3>
                  <p className="text-center">How can I help you today?</p>
                </div>
              ) : (
                <div className="space-y-4">
                  {messages.map((message) => (
                    <div
                      key={message.id}
                      className={`flex gap-3 ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
                    >
                      {message.role !== 'user' && (
                        <Avatar className="h-9 w-9 mt-1 flex-shrink-0">
                          <AvatarImage 
                            src="/placeholder-avatar.jpg" 
                            alt="AI Assistant" 
                            onError={(e) => {
                              const target = e.target as HTMLImageElement;
                              target.src = `https://api.dicebear.com/6.x/bottts-neutral/svg?seed=${encodeURIComponent('AI')}?backgroundColor=ffdfbf`;
                            }}
                          />
                          <AvatarFallback className="bg-gradient-to-br from-blue-500 to-indigo-500 text-white">
                            <Bot className="h-4 w-4" />
                          </AvatarFallback>
                        </Avatar>
                      )}

                      <div
                        className={`max-w-[80%] rounded-2xl px-4 py-3 ${
                          message.role === 'user'
                            ? 'bg-gradient-to-r from-blue-600 to-indigo-600 text-white rounded-br-none'
                            : 'bg-slate-800 text-white rounded-bl-none'
                        }`}
                      >
                        <div className="whitespace-pre-wrap">{message.content}</div>
                        <div className={`text-xs mt-1 ${message.role === 'user' ? 'text-blue-200' : 'text-slate-400'}`}>
                          {formatTime(message.timestamp)}
                        </div>
                      </div>

                      {message.role === 'user' && (
                        <Avatar className="h-9 w-9 mt-1 flex-shrink-0">
                          <AvatarImage 
                            src="/placeholder-avatar.jpg" 
                            alt="User" 
                            onError={(e) => {
                              const target = e.target as HTMLImageElement;
                              target.src = `https://api.dicebear.com/6.x/bottts-neutral/svg?seed=${encodeURIComponent('User')}?backgroundColor=ffdfbf`;
                            }}
                          />
                          <AvatarFallback className="bg-gradient-to-br from-slate-600 to-slate-700 text-white">
                            <User className="h-4 w-4" />
                          </AvatarFallback>
                        </Avatar>
                      )}
                    </div>
                  ))}

                  {isLoading && (
                    <div className="flex gap-3 justify-start">
                      <Avatar className="h-9 w-9 mt-1 flex-shrink-0">
                        <AvatarImage 
                          src="/placeholder-avatar.jpg" 
                          alt="AI Assistant" 
                          onError={(e) => {
                            const target = e.target as HTMLImageElement;
                            target.src = `https://api.dicebear.com/6.x/bottts-neutral/svg?seed=${encodeURIComponent('AI')}?backgroundColor=ffdfbf`;
                          }}
                        />
                        <AvatarFallback className="bg-gradient-to-br from-blue-500 to-indigo-500 text-white">
                          <Bot className="h-4 w-4" />
                        </AvatarFallback>
                      </Avatar>
                      <div className="bg-slate-800 rounded-2xl rounded-bl-none px-4 py-3">
                        <div className="flex items-center gap-2">
                          <Loader2 className="h-4 w-4 animate-spin text-blue-400" />
                          <span className="text-white">Thinking...</span>
                        </div>
                      </div>
                    </div>
                  )}
                </div>
              )}
            </ScrollArea>

            {/* Input Area */}
            <div className="border-t border-slate-700 p-4 bg-slate-900/50">
              {error && (
                <div className="mb-3 flex items-center justify-between bg-red-500/20 p-3 rounded-lg border border-red-500/30">
                  <span className="text-sm text-red-300">{error}</span>
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={handleRetry}
                    className="ml-2 border-red-500/30 hover:bg-red-500/10"
                  >
                    <RotateCcw className="h-4 w-4 mr-2" />
                    Retry
                  </Button>
                </div>
              )}

              <form onSubmit={handleSubmit} className="flex gap-2">
                <Input
                  value={inputValue}
                  onChange={(e) => setInputValue(e.target.value)}
                  placeholder="Message AI assistant..."
                  disabled={isLoading}
                  className="flex-1 bg-slate-800 border-slate-700 text-white placeholder:text-slate-500 focus-visible:ring-blue-500"
                />
                <Button
                  type="submit"
                  disabled={!inputValue.trim() || isLoading}
                  className="h-full bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700"
                >
                  {isLoading ? (
                    <Loader2 className="h-4 w-4 animate-spin" />
                  ) : (
                    <Send className="h-4 w-4" />
                  )}
                </Button>
              </form>
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  );
};

// Wrap the SimpleChatContainer with the error boundary
const SimpleChatContainerWithErrorBoundary: React.FC<SimpleChatContainerProps> = (props) => (
  <ChatErrorBoundary>
    <SimpleChatContainer {...props} />
  </ChatErrorBoundary>
);

export default SimpleChatContainerWithErrorBoundary;