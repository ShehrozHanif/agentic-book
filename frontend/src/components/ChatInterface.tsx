/**
 * ChatInterface Component - T042
 *
 * Main chat interface for interacting with the AI tutor.
 * Per Constitution V: Requires authentication.
 * Per Constitution IX: Highlighted context takes precedence.
 */

import React, { useCallback, useEffect, useRef, useState } from 'react';
import {
  ChatMessage,
  ChatRequest,
  createAssistantMessage,
  createUserMessage,
  isRefusal,
  sendChatMessage,
} from '../services/chat';
import { isAuthenticated, useAuth } from '../services/auth';
import { TextSelection } from './TextHighlighter';

interface ChatInterfaceProps {
  /** Whether the chat panel is open */
  isOpen: boolean;
  /** Callback to close the chat panel */
  onClose: () => void;
  /** Current text selection from TextHighlighter */
  selectedText?: TextSelection | null;
  /** Current chapter context */
  chapterId?: string;
  /** Clear the text selection */
  onClearSelection?: () => void;
}

/**
 * ChatInterface provides the main chat UI for the AI tutor.
 *
 * Features:
 * - Authentication-gated access
 * - Highlighted text context display
 * - Message history
 * - Loading states and error handling
 */
export function ChatInterface({
  isOpen,
  onClose,
  selectedText,
  chapterId,
  onClearSelection,
}: ChatInterfaceProps): JSX.Element | null {
  const auth = useAuth();
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);

  // Auto-scroll to bottom when messages change
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  // Focus input when chat opens
  useEffect(() => {
    if (isOpen && inputRef.current) {
      inputRef.current.focus();
    }
  }, [isOpen]);

  // Handle sending a message
  const handleSendMessage = useCallback(async () => {
    if (!inputValue.trim() || isLoading) return;

    // Check authentication
    if (!isAuthenticated(auth)) {
      setError('Please log in to use the AI tutor.');
      return;
    }

    const userMessage = createUserMessage(
      inputValue.trim(),
      selectedText?.text
    );

    setMessages((prev) => [...prev, userMessage]);
    setInputValue('');
    setError(null);
    setIsLoading(true);

    try {
      // Build request with context
      const request: ChatRequest = {
        message: userMessage.content,
        chapter_id: chapterId,
        highlighted_text: selectedText?.text,
      };

      const response = await sendChatMessage(request);
      const assistantMessage = createAssistantMessage(response);

      setMessages((prev) => [...prev, assistantMessage]);

      // Clear selection after successful response
      if (selectedText && onClearSelection) {
        onClearSelection();
      }
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to send message';
      setError(errorMessage);
    } finally {
      setIsLoading(false);
    }
  }, [inputValue, isLoading, auth, selectedText, chapterId, onClearSelection]);

  // Handle keyboard shortcuts
  const handleKeyDown = useCallback(
    (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
      // Enter to send (without shift)
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        handleSendMessage();
      }
    },
    [handleSendMessage]
  );

  // Clear messages
  const handleClearChat = useCallback(() => {
    setMessages([]);
    setError(null);
  }, []);

  if (!isOpen) return null;

  const authenticated = isAuthenticated(auth);

  return (
    <div className="chat-container" role="dialog" aria-label="AI Tutor Chat">
      {/* Header */}
      <div className="chat-header">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <span>AI Tutor</span>
          <div style={{ display: 'flex', gap: '8px' }}>
            {messages.length > 0 && (
              <button
                onClick={handleClearChat}
                style={{
                  background: 'transparent',
                  border: 'none',
                  color: 'var(--ifm-color-emphasis-600)',
                  cursor: 'pointer',
                  fontSize: '0.75rem',
                }}
              >
                Clear
              </button>
            )}
            <button
              onClick={onClose}
              style={{
                background: 'transparent',
                border: 'none',
                color: 'var(--ifm-color-emphasis-600)',
                cursor: 'pointer',
                fontSize: '1.25rem',
                lineHeight: 1,
              }}
              aria-label="Close chat"
            >
              &times;
            </button>
          </div>
        </div>

        {/* Auth Status */}
        <div
          className={`auth-status ${authenticated ? 'authenticated' : 'unauthenticated'}`}
          style={{ marginTop: '8px' }}
        >
          <span
            style={{
              width: '8px',
              height: '8px',
              borderRadius: '50%',
              background: authenticated ? 'var(--ifm-color-success)' : 'var(--ifm-color-warning)',
            }}
          />
          {authenticated ? 'Authenticated' : 'Sign in required'}
        </div>
      </div>

      {/* Selected Text Indicator */}
      {selectedText && (
        <div className="selection-indicator" style={{ margin: '12px 16px 0' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <span style={{ fontWeight: 500 }}>Selected Text:</span>
            {onClearSelection && (
              <button
                onClick={onClearSelection}
                style={{
                  background: 'transparent',
                  border: 'none',
                  color: 'var(--ifm-color-emphasis-600)',
                  cursor: 'pointer',
                  fontSize: '0.875rem',
                }}
              >
                Clear
              </button>
            )}
          </div>
          <p
            style={{
              margin: '4px 0 0',
              fontSize: '0.875rem',
              color: 'var(--ifm-color-emphasis-700)',
              maxHeight: '60px',
              overflow: 'hidden',
              textOverflow: 'ellipsis',
            }}
          >
            "{selectedText.text.length > 100
              ? `${selectedText.text.substring(0, 100)}...`
              : selectedText.text}"
          </p>
        </div>
      )}

      {/* Messages */}
      <div className="chat-messages">
        {messages.length === 0 && !error && (
          <div
            style={{
              textAlign: 'center',
              color: 'var(--ifm-color-emphasis-600)',
              padding: '24px',
            }}
          >
            {selectedText ? (
              <>
                <p>Ask a question about the selected text.</p>
                <p style={{ fontSize: '0.875rem', marginTop: '8px' }}>
                  Your response will be based solely on the highlighted content.
                </p>
              </>
            ) : (
              <>
                <p>Ask a question about the book.</p>
                <p style={{ fontSize: '0.875rem', marginTop: '8px' }}>
                  Highlight text for more specific answers.
                </p>
              </>
            )}
          </div>
        )}

        {messages.map((message) => (
          <MessageBubble key={message.id} message={message} />
        ))}

        {isLoading && (
          <div
            style={{
              padding: '12px',
              color: 'var(--ifm-color-emphasis-600)',
              fontStyle: 'italic',
            }}
          >
            Thinking...
          </div>
        )}

        {error && (
          <div
            style={{
              padding: '12px',
              background: 'rgba(255, 0, 0, 0.1)',
              borderRadius: '8px',
              color: 'var(--ifm-color-danger)',
              marginTop: '12px',
            }}
          >
            {error}
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <div className="chat-input-container">
        {!authenticated ? (
          <div
            style={{
              textAlign: 'center',
              padding: '12px',
              background: 'var(--ifm-color-emphasis-100)',
              borderRadius: '8px',
            }}
          >
            <p style={{ margin: 0, marginBottom: '8px' }}>Sign in to ask questions</p>
            <button
              onClick={() => {
                // Navigate to login - in a real app this would use routing
                window.location.href = '/login';
              }}
              style={{
                background: 'var(--ifm-color-primary)',
                color: 'white',
                border: 'none',
                borderRadius: '4px',
                padding: '8px 16px',
                cursor: 'pointer',
              }}
            >
              Sign In
            </button>
          </div>
        ) : (
          <div style={{ display: 'flex', gap: '8px' }}>
            <textarea
              ref={inputRef}
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder={
                selectedText
                  ? 'Ask about the selected text...'
                  : 'Ask a question about the book...'
              }
              disabled={isLoading}
              style={{
                flex: 1,
                padding: '10px 12px',
                border: '1px solid var(--ifm-color-emphasis-300)',
                borderRadius: '8px',
                resize: 'none',
                minHeight: '44px',
                maxHeight: '120px',
                fontFamily: 'inherit',
                fontSize: '0.9375rem',
              }}
              rows={1}
            />
            <button
              onClick={handleSendMessage}
              disabled={!inputValue.trim() || isLoading}
              style={{
                background: inputValue.trim()
                  ? 'var(--ifm-color-primary)'
                  : 'var(--ifm-color-emphasis-300)',
                color: 'white',
                border: 'none',
                borderRadius: '8px',
                padding: '0 16px',
                cursor: inputValue.trim() && !isLoading ? 'pointer' : 'not-allowed',
                fontWeight: 500,
              }}
            >
              Send
            </button>
          </div>
        )}
      </div>
    </div>
  );
}

/**
 * Individual message bubble component
 */
function MessageBubble({ message }: { message: ChatMessage }): JSX.Element {
  const isUser = message.role === 'user';

  return (
    <div
      style={{
        marginBottom: '12px',
        display: 'flex',
        flexDirection: 'column',
        alignItems: isUser ? 'flex-end' : 'flex-start',
      }}
    >
      {/* Show highlighted text context for user messages */}
      {isUser && message.highlightedText && (
        <div
          style={{
            fontSize: '0.75rem',
            color: 'var(--ifm-color-emphasis-600)',
            marginBottom: '4px',
            maxWidth: '85%',
          }}
        >
          Re: "{message.highlightedText.length > 50
            ? `${message.highlightedText.substring(0, 50)}...`
            : message.highlightedText}"
        </div>
      )}

      <div
        style={{
          maxWidth: '85%',
          padding: '10px 14px',
          borderRadius: isUser ? '16px 16px 4px 16px' : '16px 16px 16px 4px',
          background: isUser
            ? 'var(--ifm-color-primary)'
            : message.isRefusal
            ? 'rgba(255, 152, 0, 0.1)'
            : 'var(--ifm-color-emphasis-100)',
          color: isUser ? 'white' : 'inherit',
        }}
      >
        <div style={{ whiteSpace: 'pre-wrap' }}>{message.content}</div>

        {/* Show metadata for assistant messages */}
        {!isUser && message.metadata && (
          <div
            style={{
              fontSize: '0.75rem',
              color: 'var(--ifm-color-emphasis-500)',
              marginTop: '8px',
              borderTop: '1px solid var(--ifm-color-emphasis-200)',
              paddingTop: '6px',
            }}
          >
            <span>Context: {message.metadata.context_type}</span>
            {message.metadata.processing_time_ms && (
              <span style={{ marginLeft: '12px' }}>
                {Math.round(message.metadata.processing_time_ms)}ms
              </span>
            )}
          </div>
        )}

        {/* Show refusal reason */}
        {message.isRefusal && message.refusalReason && (
          <div
            style={{
              fontSize: '0.75rem',
              color: 'var(--ifm-color-warning-darkest)',
              marginTop: '6px',
            }}
          >
            Reason: {message.refusalReason}
          </div>
        )}
      </div>

      {/* Timestamp */}
      <div
        style={{
          fontSize: '0.6875rem',
          color: 'var(--ifm-color-emphasis-500)',
          marginTop: '4px',
        }}
      >
        {message.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
      </div>
    </div>
  );
}

export default ChatInterface;
