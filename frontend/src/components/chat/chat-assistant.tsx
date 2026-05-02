'use client';

import { useState, useRef, useEffect, useCallback } from 'react';
import { useSession } from '@/hooks/use-session';
import { getSessionSync } from '@/lib/auth-client';

/**
 * Chat Assistant Widget
 *
 * A floating chat button that opens a compact chat panel anchored
 * to the bottom-right corner of the /tasks page. Does not cover
 * page content — slides in alongside.
 *
 * Features:
 * - Floating action button (FAB) in bottom-right corner
 * - Expandable chat panel with message bubbles
 * - Tool call badges below assistant messages
 * - Loading indicator while agent runs
 * - New conversation button
 * - Error state display
 * - Matches the /tasks page dark color palette
 */

interface ToolCall {
  tool: string;
  args: Record<string, unknown>;
}

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  tool_calls?: ToolCall[];
  timestamp: Date;
}

interface ChatApiResponse {
  success: boolean;
  data: {
    conversation_id: string;
    response: string;
    tool_calls: ToolCall[];
  };
  error?: {
    code: string;
    message: string;
  };
}

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

/**
 * Get auth token from the Better Auth session
 * Matches the pattern used in api-client.ts (user.id as token in dev)
 */
function getToken(): string | null {
  if (typeof window === 'undefined') return null;
  const session = getSessionSync();
  if (!session) return null;
  // In dev mode, user.id is used as the bearer token (matches api-client.ts)
  return session.user.id;
}

/**
 * Tool call badge component
 */
function ToolCallBadge({ tool }: { tool: string }) {
  const labels: Record<string, string> = {
    add_task: '✅ Task created',
    list_tasks: '📋 Tasks listed',
    complete_task: '✔️ Task completed',
    delete_task: '🗑️ Task deleted',
    update_task: '✏️ Task updated',
  };

  return (
    <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-medium bg-blue-500/10 text-blue-300 border border-blue-500/20">
      {labels[tool] || tool}
    </span>
  );
}

/**
 * Loading dots animation
 */
function LoadingDots() {
  return (
    <span className="inline-flex items-center gap-1 px-3 py-2 text-sm text-slate-400">
      <span className="animate-pulse">●</span>
      <span className="animate-pulse" style={{ animationDelay: '0.15s' }}>●</span>
      <span className="animate-pulse" style={{ animationDelay: '0.3s' }}>●</span>
    </span>
  );
}

export function ChatAssistant() {
  const { session, isAuthenticated } = useSession();
  const userId = session?.user?.id as string | undefined;
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  // Auto-scroll to bottom on new messages
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isLoading]);

  // Focus input when opened
  useEffect(() => {
    if (isOpen) {
      setTimeout(() => inputRef.current?.focus(), 100);
    }
  }, [isOpen]);

  /**
   * Send a message to the backend
   */
  const sendMessage = useCallback(async (message: string) => {
    if (!userId || !message.trim()) return;

    const token = getToken();
    if (!token) {
      setError('Please log in to use the chat assistant.');
      return;
    }

    setIsLoading(true);
    setError(null);

    // Add user message immediately
    const userMsg: Message = {
      id: `user-${Date.now()}`,
      role: 'user',
      content: message,
      timestamp: new Date(),
    };
    setMessages((prev) => [...prev, userMsg]);
    setInput('');

    try {
      const res = await fetch(`${API_URL}/api/${userId}/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          conversation_id: conversationId,
          message,
        }),
      });

      if (!res.ok) {
        const errData = await res.json().catch(() => null);
        throw new Error(
          errData?.error?.message || `Server error (${res.status})`
        );
      }

      const data: ChatApiResponse = await res.json();

      if (!data.success || !data.data) {
        throw new Error(data.error?.message || 'Unexpected response');
      }

      // Save conversation ID for continuation
      setConversationId(data.data.conversation_id);

      // Add assistant response
      const assistantMsg: Message = {
        id: `assistant-${Date.now()}`,
        role: 'assistant',
        content: data.data.response,
        tool_calls: data.data.tool_calls || [],
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, assistantMsg]);
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : 'An unexpected error occurred';
      setError(message);

      // Add error as assistant message
      const errMsg: Message = {
        id: `error-${Date.now()}`,
        role: 'assistant',
        content: `Sorry, something went wrong: ${message}`,
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, errMsg]);
    } finally {
      setIsLoading(false);
    }
  }, [userId, conversationId]);

  /**
   * Start a new conversation
   */
  const startNewConversation = useCallback(() => {
    setMessages([]);
    setConversationId(null);
    setError(null);
    inputRef.current?.focus();
  }, []);

  /**
   * Handle form submit
   */
  const handleSubmit = useCallback(
    (e: React.FormEvent) => {
      e.preventDefault();
      if (input.trim() && !isLoading) {
        sendMessage(input.trim());
      }
    },
    [input, isLoading, sendMessage]
  );

  if (!isAuthenticated || !userId) return null;

  return (
    <div className="fixed bottom-6 right-6 z-50 flex flex-col items-end gap-3">
      {/* Chat Panel */}
      {isOpen && (
        <div className="w-80 sm:w-96 max-h-[32rem] flex flex-col rounded-2xl bg-slate-900/95 backdrop-blur-xl border border-white/10 shadow-2xl shadow-black/40 overflow-hidden">
          {/* Panel Header */}
          <div className="flex items-center justify-between px-4 py-3 border-b border-white/10 bg-white/5">
            <div className="flex items-center gap-2">
              <div className="w-2 h-2 rounded-full bg-green-400 animate-pulse" />
              <h3 className="text-sm font-semibold text-white">Task Assistant</h3>
            </div>
            <div className="flex items-center gap-1">
              <button
                type="button"
                onClick={startNewConversation}
                className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-white/10 transition-colors"
                title="New conversation"
                aria-label="Start a new conversation"
              >
                <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M12 4v16m8-8H4" />
                </svg>
              </button>
              <button
                type="button"
                onClick={() => setIsOpen(false)}
                className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-white/10 transition-colors"
                title="Close chat"
                aria-label="Close chat panel"
              >
                <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>
          </div>

          {/* Messages Area */}
          <div className="flex-1 overflow-y-auto px-4 py-3 space-y-3 min-h-0" style={{ maxHeight: '20rem' }}>
            {messages.length === 0 && !isLoading && (
              <div className="text-center py-8">
                <div className="w-10 h-10 rounded-xl bg-blue-500/20 flex items-center justify-center mx-auto mb-3">
                  <svg className="w-5 h-5 text-blue-400" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                    <path strokeLinecap="round" strokeLinejoin="round" d="M8 10h.01M12 10h.01M16 10h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 14.593 3 12.845 3 11c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
                  </svg>
                </div>
                <p className="text-sm text-slate-400">Ask me to manage your tasks</p>
                <p className="text-xs text-slate-500 mt-1">
                  Try &ldquo;Add a task to review the budget&rdquo;
                </p>
              </div>
            )}

            {messages.map((msg) => (
              <div
                key={msg.id}
                className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
              >
                <div className="max-w-[85%]">
                  <div
                    className={`rounded-2xl px-3 py-2 text-sm ${
                      msg.role === 'user'
                        ? 'bg-gradient-to-r from-blue-600 to-blue-500 text-white rounded-br-md'
                        : 'bg-white/5 text-slate-200 border border-white/10 rounded-bl-md'
                    }`}
                  >
                    {msg.content}
                  </div>
                  {/* Tool call badges */}
                  {msg.tool_calls && msg.tool_calls.length > 0 && (
                    <div className="flex flex-wrap gap-1 mt-1.5">
                      {msg.tool_calls.map((tc, i) => (
                        <ToolCallBadge key={i} tool={tc.tool} />
                      ))}
                    </div>
                  )}
                </div>
              </div>
            ))}

            {isLoading && (
              <div className="flex justify-start">
                <div className="bg-white/5 border border-white/10 rounded-2xl rounded-bl-md">
                  <LoadingDots />
                </div>
              </div>
            )}

            {error && (
              <div className="rounded-xl bg-red-500/10 border border-red-500/20 p-2 text-xs text-red-300">
                {error}
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>

          {/* Input Area */}
          <form
            onSubmit={handleSubmit}
            className="flex items-center gap-2 px-4 py-3 border-t border-white/10 bg-white/5"
          >
            <input
              ref={inputRef}
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask about your tasks..."
              disabled={isLoading}
              className="flex-1 bg-white/5 border border-white/10 rounded-xl px-3 py-2 text-sm text-white placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-blue-500/50 focus:border-blue-500/50 disabled:opacity-50 transition-all"
              aria-label="Type your message to the task assistant"
            />
            <button
              type="submit"
              disabled={isLoading || !input.trim()}
              className="p-2 rounded-xl bg-gradient-to-r from-blue-600 to-blue-500 text-white shadow-lg shadow-blue-500/20 hover:from-blue-500 hover:to-blue-400 disabled:opacity-40 disabled:shadow-none transition-all duration-300"
              aria-label="Send message"
            >
              <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
              </svg>
            </button>
          </form>
        </div>
      )}

      {/* Floating Action Button */}
      <button
        type="button"
        onClick={() => setIsOpen(!isOpen)}
        className="w-14 h-14 rounded-full bg-gradient-to-r from-blue-600 to-blue-500 text-white shadow-lg shadow-blue-500/30 hover:from-blue-500 hover:to-blue-400 hover:scale-110 transition-all duration-300 flex items-center justify-center"
        aria-label={isOpen ? 'Close chat assistant' : 'Open chat assistant'}
      >
        {isOpen ? (
          <svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M19 9l-7 7-7-7" />
          </svg>
        ) : (
          <svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M8 10h.01M12 10h.01M16 10h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 14.593 3 12.845 3 11c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
          </svg>
        )}
      </button>
    </div>
  );
}
