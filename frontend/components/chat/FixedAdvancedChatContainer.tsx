'use client';

import React, { useState, useEffect, useRef, useCallback } from 'react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Card, CardContent } from '@/components/ui/card';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Badge } from '@/components/ui/badge';
import { Bot, User, Send, RotateCcw, Loader2, Copy, Sparkles, MessageSquarePlus, X } from 'lucide-react';
import { toast } from 'sonner';
import CustomAvatar from './CustomAvatar';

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

interface AdvancedChatContainerProps {
  userId: string;
  initialMessages?: Message[];
  onClose?: () => void;
}

const FixedAdvancedChatContainer: React.FC<AdvancedChatContainerProps> = ({ userId, initialMessages = [], onClose }) => {
  const [messages, setMessages] = useState<Message[]>(initialMessages);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [selectedConversationId, setSelectedConversationId] = useState<string | null>(null);
  const [showConversations, setShowConversations] = useState(false);
  const [isTyping, setIsTyping] = useState(false);
  const [dimensions, setDimensions] = useState({ width: 380, height: 600 });
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const containerRef = useRef<HTMLDivElement>(null);
  const isResizingRef = useRef(false);

  // Load conversations on component mount (using mock data for now)
  useEffect(() => {
    const loadConversations = async () => {
      try {
        // Mock API call - in a real implementation, this would fetch from the backend
        // const response = await fetch(`/api/${userId}/conversations`, {
        //   headers: {
        //     'Authorization': `Bearer ${localStorage.getItem('auth_token') || ''}`
        //   }
        // });
        //
        // if (!response.ok) {
        //   const errorData = await response.json().catch(() => ({}));
        //   throw new Error(errorData.detail || `Server responded with status ${response.status}`);
        // }
        //
        // const data = await response.json();
        // setConversations(data.conversations);

        // For now, using mock data
        const mockConversations: Conversation[] = [
          {
            id: 'mock-conv-1',
            title: 'Project Ideas',
            created_at: new Date().toISOString(),
            updated_at: new Date().toISOString(),
            message_count: 5
          },
          {
            id: 'mock-conv-2',
            title: 'Task Management Tips',
            created_at: new Date(Date.now() - 86400000).toISOString(), // 1 day ago
            updated_at: new Date(Date.now() - 86400000).toISOString(),
            message_count: 3
          }
        ];

        setConversations(mockConversations);
      } catch (err: any) {
        console.error('Error loading conversations:', err);
        // Don't show error for conversation loading since it's not critical for basic chat functionality
      }
    };

    loadConversations();
  }, [userId]);

  // Auto-scroll to bottom when messages change
  const scrollToBottom = useCallback(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [messages, isTyping, scrollToBottom]);

  // Handle resizing
  useEffect(() => {
    const handleMouseMove = (e: MouseEvent) => {
      if (!isResizingRef.current || !containerRef.current) return;
      
      const containerRect = containerRef.current.getBoundingClientRect();
      const newWidth = Math.max(320, containerRect.right - e.clientX);
      const newHeight = Math.max(400, containerRect.bottom - e.clientY);
      
      setDimensions({
        width: Math.min(window.innerWidth - 20, newWidth),
        height: Math.min(window.innerHeight - 20, newHeight)
      });
    };

    const handleMouseUp = () => {
      isResizingRef.current = false;
      document.body.style.userSelect = '';
    };

    if (isResizingRef.current) {
      document.addEventListener('mousemove', handleMouseMove);
      document.addEventListener('mouseup', handleMouseUp);
      document.body.style.userSelect = 'none';
    }

    return () => {
      document.removeEventListener('mousemove', handleMouseMove);
      document.removeEventListener('mouseup', handleMouseUp);
      document.body.style.userSelect = '';
    };
  }, []);

  const startResizing = (e: React.MouseEvent) => {
    e.preventDefault();
    isResizingRef.current = true;
  };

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

      // Show typing indicator
      setIsTyping(true);

      // Simulate API delay
      await new Promise(resolve => setTimeout(resolve, 1000));

      // Mock API response - in a real implementation, this would call the backend
      // const response = await fetch(`/api/${userId}/chat`, {
      //   method: 'POST',
      //   headers: {
      //     'Content-Type': 'application/json',
      //     'Authorization': `Bearer ${localStorage.getItem('auth_token') || ''}`
      //   },
      //   body: JSON.stringify({
      //     message: currentValue,
      //     conversation_id: selectedConversationId
      //   })
      // });
      //
      // if (!response.ok) {
      //   const errorData = await response.json().catch(() => ({}));
      //   throw new Error(errorData.detail || `Server responded with status ${response.status}`);
      // }
      //
      // const data = await response.json();

      // Generate mock response based on user input
      let mockResponse = '';
      if (currentValue.toLowerCase().includes('hello') || currentValue.toLowerCase().includes('hi')) {
        mockResponse = "Hello there! 👋 How can I assist you with your tasks today?";
      } else if (currentValue.toLowerCase().includes('help')) {
        mockResponse = "I'd be happy to help! You can ask me about managing tasks, getting productivity tips, or brainstorming project ideas.";
      } else if (currentValue.toLowerCase().includes('task')) {
        mockResponse = "For managing tasks effectively, I recommend breaking large tasks into smaller, actionable items. Prioritize them by importance and deadline, and consider using the Eisenhower Matrix to categorize tasks by urgency and importance.";
      } else {
        mockResponse = `I understand you're saying: "${currentValue}". This is a simulated response since the backend API is not currently available. In a full implementation, I would connect to an AI service to provide a meaningful response.`;
      }

      // Add assistant response to messages
      const assistantMessage: Message = {
        id: `mock-response-${Date.now()}`,
        role: 'assistant',
        content: mockResponse,
        timestamp: new Date()
      };

      setMessages(prev => [...prev, assistantMessage]);

      // Update conversation list if this was a new conversation
      if (!selectedConversationId) {
        const newConversation = {
          id: `mock-conversation-${Date.now()}`,
          title: currentValue.substring(0, 30) + (currentValue.length > 30 ? '...' : ''),
          created_at: new Date().toISOString(),
          updated_at: new Date().toISOString(),
          message_count: 2
        };

        setConversations(prev => [newConversation, ...prev]);
        setSelectedConversationId(newConversation.id);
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
      setIsTyping(false);
    }
  };

  const handleSelectConversation = async (conversationId: string) => {
    try {
      setIsLoading(true);

      // Mock API call - in a real implementation, this would fetch from the backend
      // const response = await fetch(`/api/${userId}/conversations/${conversationId}`, {
      //   headers: {
      //     'Authorization': `Bearer ${localStorage.getItem('auth_token') || ''}`
      //   }
      // });
      //
      // if (!response.ok) {
      //   const errorData = await response.json().catch(() => ({}));
      //   throw new Error(errorData.detail || `Server responded with status ${response.status}`);
      // }
      //
      // const data = await response.json();
      // setSelectedConversationId(conversationId);
      //
      // // Format messages for the UI
      // const formattedMessages: Message[] = data.messages.map((msg: any) => ({
      //   id: msg.id,
      //   role: msg.role as 'user' | 'assistant',
      //   content: msg.content,
      //   timestamp: new Date(msg.timestamp)
      // }));
      //
      // setMessages(formattedMessages);

      // For now, using mock data based on conversation ID
      const mockMessages: Message[] = [
        {
          id: `mock-msg-1-${Date.now()}`,
          role: 'assistant',
          content: conversationId.includes('project')
            ? "Here are some project ideas: 1) Personal finance tracker, 2) Workout planner, 3) Recipe organizer, 4) Habit tracker."
            : "Task management tips: 1) Use the two-minute rule, 2) Apply time-blocking, 3) Set clear deadlines, 4) Break large tasks into smaller ones.",
          timestamp: new Date(Date.now() - 300000) // 5 minutes ago
        },
        {
          id: `mock-msg-2-${Date.now()}`,
          role: 'user',
          content: "That's helpful! Can you elaborate on time-blocking?",
          timestamp: new Date(Date.now() - 180000) // 3 minutes ago
        },
        {
          id: `mock-msg-3-${Date.now()}`,
          role: 'assistant',
          content: "Time-blocking is a technique where you dedicate specific blocks of time to particular tasks or activities. This helps minimize distractions and improves focus. For example, you might block 9-11 AM for deep work, 11-12 PM for emails, etc.",
          timestamp: new Date(Date.now() - 60000) // 1 minute ago
        }
      ];

      setSelectedConversationId(conversationId);
      setMessages(mockMessages);
      setShowConversations(false);
    } catch (err: any) {
      console.error('Error loading conversation:', err);
      setError('Failed to load conversation. Please try again.');
      toast.error('Failed to load conversation');
    } finally {
      setIsLoading(false);
    }
  };

  const handleNewConversation = () => {
    setMessages([]);
    setSelectedConversationId(null);
    setShowConversations(false);
    toast.success('New conversation started');
  };

  const handleRetry = () => {
    setMessages(prev => prev.filter(msg => !msg.id.startsWith('error-')));
  };

  const handleCopyMessage = (content: string) => {
    navigator.clipboard.writeText(content);
    toast.success('Copied to clipboard!');
  };

  const formatTime = (date: Date) => {
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };

  const quickActions = [
    { id: 'help', label: 'Help me', icon: '🤝' },
    { id: 'summarize', label: 'Summarize', icon: '📝' },
    { id: 'explain', label: 'Explain', icon: '💡' },
    { id: 'suggest', label: 'Suggest', icon: '✨' },
  ];

  const handleQuickAction = (action: string) => {
    switch(action) {
      case 'help':
        setInputValue('Can you help me with...');
        break;
      case 'summarize':
        setInputValue('Can you summarize...');
        break;
      case 'explain':
        setInputValue('Can you explain...');
        break;
      case 'suggest':
        setInputValue('Can you suggest...');
        break;
      default:
        setInputValue('');
    }
  };

  return (
    <Card 
      ref={containerRef}
      className="w-full flex flex-col border border-slate-700 shadow-xl bg-slate-900 rounded-2xl overflow-hidden relative"
      style={{ 
        width: `${dimensions.width}px`,
        height: `${dimensions.height}px`,
        maxWidth: '100vw',
        maxHeight: '100vh',
        minHeight: '400px',
        minWidth: '320px'
      }}
    >
      {/* Resizer element for top-left corner */}
      <div 
        className="absolute top-0 left-0 w-6 h-6 cursor-nw-resize z-10 bg-transparent"
        onMouseDown={startResizing}
        style={{ 
          clipPath: 'polygon(0 0, 16px 0, 0 16px)', 
          backgroundColor: 'transparent' 
        }}
      />
      
      <CardContent className="flex-1 flex flex-col p-0 h-full">
        <div className="flex flex-1 overflow-hidden flex-col h-full">
          {/* Header */}
          <div className="p-3 sm:p-4 border-b border-slate-700 bg-gradient-to-r from-slate-800 to-slate-900 flex-shrink-0">
            <div className="flex flex-col sm:flex-row sm:justify-between sm:items-center gap-2 sm:gap-0">
              <div className="flex items-center gap-2 sm:gap-3">
                <div className="bg-gradient-to-br from-blue-600 to-indigo-700 p-2 rounded-full">
                  <Bot className="h-4 w-4 sm:h-5 sm:w-5 text-white" />
                </div>
                <h3 className="font-semibold text-white text-sm sm:text-base">AI Assistant</h3>
                {selectedConversationId && (
                  <Badge variant="secondary" className="bg-blue-500/20 text-blue-300 text-xs">
                    Active
                  </Badge>
                )}
              </div>
              <div className="flex gap-1 sm:gap-2 self-start sm:self-auto">
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={handleNewConversation}
                  className="text-slate-300 hover:bg-slate-700 hover:text-white h-8 w-8 p-0 sm:h-9 sm:w-9"
                  aria-label="New conversation"
                >
                  <MessageSquarePlus className="h-3 w-3 sm:h-4 sm:w-4" />
                </Button>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => setShowConversations(!showConversations)}
                  className="text-slate-300 hover:bg-slate-700 hover:text-white h-8 w-8 p-0 sm:h-9 sm:w-9"
                  aria-label="Toggle conversations"
                >
                  <Sparkles className="h-3 w-3 sm:h-4 sm:w-4" />
                </Button>
                {/* Close button with improved UX */}
                {onClose && (
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={onClose}
                    className="text-slate-300 hover:bg-slate-700 hover:text-white h-8 w-8 p-0 sm:h-9 sm:w-9 ml-1"
                    aria-label="Close chat"
                  >
                    <X className="h-4 w-4 sm:h-5 sm:w-5" />
                  </Button>
                )}
              </div>
            </div>
          </div>

          {/* Main Content Area */}
          <div className="flex flex-1 overflow-hidden">
            {/* Conversations Sidebar */}
            {showConversations && (
              <div className="w-64 border-r border-slate-700 p-3 sm:p-4 flex flex-col bg-slate-800/80 backdrop-blur-sm flex-shrink-0">
                <div className="flex justify-between items-center mb-3 sm:mb-4">
                  <h3 className="font-semibold text-white text-sm sm:text-base">Conversations</h3>
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => setShowConversations(false)}
                    className="text-slate-300 hover:bg-slate-700 hover:text-white h-7 w-7 p-0 sm:h-8 sm:w-8"
                  >
                    <X className="h-4 w-4" />
                  </Button>
                </div>
                <Button
                  onClick={handleNewConversation}
                  className="mb-3 sm:mb-4 bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 text-white text-sm"
                >
                  <MessageSquarePlus className="h-3 w-3 sm:h-4 sm:w-4 mr-1 sm:mr-2" />
                  <span className="text-xs sm:text-sm">New Chat</span>
                </Button>
                <ScrollArea className="flex-1">
                  {conversations.length === 0 ? (
                    <p className="text-xs sm:text-sm text-slate-400">No conversations yet</p>
                  ) : (
                    <div className="space-y-2">
                      {conversations.map((conv) => (
                        <div
                          key={conv.id}
                          className={`p-2 sm:p-3 rounded-lg cursor-pointer ${
                            selectedConversationId === conv.id
                              ? 'bg-gradient-to-r from-blue-600/40 to-indigo-600/40 border border-blue-500/50'
                              : 'hover:bg-slate-700/50'
                          }`}
                          onClick={() => handleSelectConversation(conv.id)}
                        >
                          <div className="font-medium text-white truncate flex items-center text-xs sm:text-sm">
                            <span className="truncate">
                              {conv.title || `Conversation ${conv.id.slice(0, 8)}...`}
                            </span>
                          </div>
                          <div className="text-xs text-slate-400 flex justify-between mt-1">
                            <span>{conv.message_count} messages</span>
                            <span>{new Date(conv.updated_at).toLocaleDateString()}</span>
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </ScrollArea>
              </div>
            )}

            {/* Messages Area */}
            <div className="flex-1 flex flex-col min-w-0">
              {/* Quick Actions */}
              <div className="p-2 sm:p-3 bg-slate-800/50 border-b border-slate-700 flex-shrink-0">
                <div className="flex gap-1 sm:gap-2 overflow-x-auto pb-1">
                  {quickActions.map((action) => (
                    <Button
                      key={action.id}
                      variant="secondary"
                      size="sm"
                      onClick={() => handleQuickAction(action.id)}
                      className="flex items-center gap-1 whitespace-nowrap bg-slate-700/80 hover:bg-slate-600 border border-slate-600 text-slate-200 text-xs sm:text-sm px-2 py-1 sm:px-3 sm:py-2 flex-shrink-0"
                    >
                      <span className="text-xs sm:text-sm">{action.icon}</span>
                      <span className="text-xs sm:text-sm">{action.label}</span>
                    </Button>
                  ))}
                </div>
              </div>

              {/* Messages */}
              <ScrollArea className="flex-1 p-3 sm:p-4 bg-slate-800/30 min-h-0 custom-scrollbar">
                {messages.length === 0 ? (
                  <div className="h-full flex flex-col items-center justify-center text-slate-400">
                    <div className="bg-gradient-to-br from-blue-600 to-indigo-700 p-3 sm:p-4 rounded-full mb-4 sm:mb-6">
                      <Bot className="h-8 w-8 sm:h-12 sm:w-12 text-white" />
                    </div>
                    <h3 className="text-lg sm:text-xl font-semibold text-white mb-1 sm:mb-2">AI Assistant</h3>
                    <p className="text-center mb-4 sm:mb-6 max-w-xs sm:max-w-md text-slate-300 text-sm sm:text-base">
                      Ask me anything! I can help with tasks, ideas, explanations, and more.
                    </p>

                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 sm:gap-4 w-full max-w-xs sm:max-w-md">
                      <Button
                        variant="outline"
                        className="border-slate-600 text-slate-200 hover:bg-slate-700 text-xs sm:text-sm p-2 sm:p-3"
                        onClick={() => setInputValue('What can you help me with?')}
                      >
                        What can you do?
                      </Button>
                      <Button
                        variant="outline"
                        className="border-slate-600 text-slate-200 hover:bg-slate-700 text-xs sm:text-sm p-2 sm:p-3"
                        onClick={() => setInputValue('How do I manage my tasks?')}
                      >
                        Task management
                      </Button>
                      <Button
                        variant="outline"
                        className="border-slate-600 text-slate-200 hover:bg-slate-700 text-xs sm:text-sm p-2 sm:p-3"
                        onClick={() => setInputValue('Explain productivity tips')}
                      >
                        Productivity tips
                      </Button>
                      <Button
                        variant="outline"
                        className="border-slate-600 text-slate-200 hover:bg-slate-700 text-xs sm:text-sm p-2 sm:p-3"
                        onClick={() => setInputValue('Suggest project ideas')}
                      >
                        Project ideas
                      </Button>
                    </div>
                  </div>
                ) : (
                  <div className="space-y-3 sm:space-y-6">
                    {messages.map((message) => (
                      <div
                        key={message.id}
                        className={`flex gap-2 sm:gap-3 ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
                      >
                        {message.role !== 'user' && (
                          <CustomAvatar
                            role="assistant"
                            alt="AI Assistant"
                            className="mt-1 flex-shrink-0"
                          />
                        )}

                        <div className="flex flex-col max-w-[70%] sm:max-w-[65%] overflow-hidden">
                          <div
                            className={`rounded-2xl px-3 py-2 sm:px-4 sm:py-3 ${
                              message.role === 'user'
                                ? 'bg-gradient-to-r from-blue-600 to-indigo-600 text-white rounded-br-none'
                                : 'bg-slate-700 text-white rounded-bl-none'
                            }`}
                          >
                            <div className="whitespace-pre-wrap break-words text-sm sm:text-base">{message.content}</div>
                            <div className={`text-xs mt-1 sm:mt-2 ${message.role === 'user' ? 'text-blue-100' : 'text-slate-300'}`}>
                              {formatTime(message.timestamp)}
                            </div>
                          </div>

                          {/* Action buttons for assistant messages */}
                          {message.role === 'assistant' && (
                            <div className="flex gap-1 mt-1 opacity-0 group-hover:opacity-100 transition-opacity">
                              <Button
                                variant="ghost"
                                size="sm"
                                onClick={() => handleCopyMessage(message.content)}
                                className="h-6 w-6 p-0 text-slate-400 hover:text-white flex-shrink-0"
                              >
                                <Copy className="h-3 w-3" />
                              </Button>
                            </div>
                          )}
                        </div>

                        {message.role === 'user' && (
                          <CustomAvatar
                            role="user"
                            alt="User"
                            className="mt-1 flex-shrink-0"
                          />
                        )}
                      </div>
                    ))}

                    {(isLoading || isTyping) && (
                      <div className="flex gap-2 sm:gap-3 justify-start">
                        <CustomAvatar
                          role="assistant"
                          alt="AI Assistant"
                          className="mt-1 flex-shrink-0"
                        />
                        <div className="bg-slate-700 rounded-2xl rounded-bl-none px-3 py-2 sm:px-4 sm:py-3">
                          <div className="flex items-center gap-2">
                            <Loader2 className="h-4 w-4 animate-spin text-blue-400" />
                            <span className="text-white text-sm sm:text-base">Thinking...</span>
                          </div>
                        </div>
                      </div>
                    )}
                  </div>
                )}
                <div ref={messagesEndRef} />
              </ScrollArea>

              {/* Input Area */}
              <div className="border-t border-slate-700 p-3 sm:p-4 bg-slate-800/80 backdrop-blur-sm flex-shrink-0">
                {error && (
                  <div className="mb-2 sm:mb-3 flex items-center justify-between bg-red-500/20 p-2 sm:p-3 rounded-lg border border-red-500/30">
                    <span className="text-xs sm:text-sm text-red-300">{error}</span>
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={handleRetry}
                      className="ml-2 border-red-500/30 hover:bg-red-500/10 h-7 w-7 p-0 sm:h-8 sm:w-8"
                    >
                      <RotateCcw className="h-3 w-3 sm:h-4 sm:w-4" />
                      Retry
                    </Button>
                  </div>
                )}

                <form onSubmit={handleSubmit} className="flex gap-1 sm:gap-2">
                  <Input
                    value={inputValue}
                    onChange={(e) => setInputValue(e.target.value)}
                    placeholder="Message AI assistant..."
                    disabled={isLoading}
                    className="flex-1 bg-slate-700/80 border-slate-600 text-white placeholder:text-slate-400 focus-visible:ring-blue-500 text-sm"
                  />
                  <Button
                    type="submit"
                    disabled={!inputValue.trim() || isLoading}
                    className="h-9 w-9 sm:h-full sm:w-auto bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 px-3 flex-shrink-0"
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
        </div>
      </CardContent>
    </Card>
  );
};

export default FixedAdvancedChatContainer;