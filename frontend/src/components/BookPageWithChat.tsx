/**
 * BookPageWithChat Component - T044
 *
 * Integration component combining TextHighlighter and ChatInterface.
 * Provides the complete highlighted-text Q&A experience.
 *
 * Per Constitution IX: Highlighted context takes precedence over chapter context.
 */

import React, { useCallback, useState } from 'react';
import { ChatInterface } from './ChatInterface';
import { TextHighlighter, TextSelection, useTextSelection } from './TextHighlighter';

interface BookPageWithChatProps {
  /** Chapter ID for context */
  chapterId: string;
  /** Chapter title */
  chapterTitle?: string;
  /** Section ID (optional) */
  sectionId?: string;
  /** Book content to display */
  children: React.ReactNode;
}

/**
 * BookPageWithChat wraps book content with text highlighting and chat capabilities.
 *
 * Usage in Docusaurus MDX:
 * ```mdx
 * import { BookPageWithChat } from '@site/src/components';
 *
 * <BookPageWithChat chapterId="chapter_1" chapterTitle="Introduction">
 *
 * # Chapter 1: Introduction
 *
 * Your book content here...
 *
 * </BookPageWithChat>
 * ```
 */
export function BookPageWithChat({
  chapterId,
  chapterTitle,
  sectionId,
  children,
}: BookPageWithChatProps): JSX.Element {
  const { selection, setSelection, clearSelection, hasSelection } = useTextSelection();
  const [isChatOpen, setIsChatOpen] = useState(false);

  // Handle text selection
  const handleTextSelect = useCallback(
    (newSelection: TextSelection | null) => {
      setSelection(newSelection);
    },
    [setSelection]
  );

  // Handle "Ask Tutor" click from text selection popup
  const handleAskAboutSelection = useCallback((newSelection: TextSelection) => {
    setSelection(newSelection);
    setIsChatOpen(true);
  }, [setSelection]);

  // Handle clearing selection
  const handleClearSelection = useCallback(() => {
    clearSelection();
  }, [clearSelection]);

  // Handle closing chat
  const handleCloseChat = useCallback(() => {
    setIsChatOpen(false);
  }, []);

  // Toggle chat panel
  const toggleChat = useCallback(() => {
    setIsChatOpen((prev) => !prev);
  }, []);

  return (
    <div className="book-page-with-chat">
      {/* Floating Chat Toggle Button */}
      {!isChatOpen && (
        <button
          onClick={toggleChat}
          className="chat-toggle-button"
          style={{
            position: 'fixed',
            bottom: '20px',
            right: '20px',
            width: '56px',
            height: '56px',
            borderRadius: '50%',
            background: 'var(--ifm-color-primary)',
            color: 'white',
            border: 'none',
            boxShadow: '0 4px 12px rgba(0, 0, 0, 0.15)',
            cursor: 'pointer',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontSize: '1.5rem',
            zIndex: 999,
            transition: 'transform 0.2s ease, box-shadow 0.2s ease',
          }}
          aria-label={hasSelection ? 'Ask about selected text' : 'Open AI Tutor'}
          title={hasSelection ? 'Ask about selected text' : 'Open AI Tutor'}
          onMouseEnter={(e) => {
            e.currentTarget.style.transform = 'scale(1.05)';
            e.currentTarget.style.boxShadow = '0 6px 16px rgba(0, 0, 0, 0.2)';
          }}
          onMouseLeave={(e) => {
            e.currentTarget.style.transform = 'scale(1)';
            e.currentTarget.style.boxShadow = '0 4px 12px rgba(0, 0, 0, 0.15)';
          }}
        >
          {hasSelection ? (
            // Question mark when text is selected
            <span>?</span>
          ) : (
            // Chat icon when no selection
            <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
              <path d="M20 2H4c-1.1 0-2 .9-2 2v18l4-4h14c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2zm0 14H6l-2 2V4h16v12z" />
            </svg>
          )}
        </button>
      )}

      {/* Selection indicator badge on toggle button */}
      {!isChatOpen && hasSelection && (
        <div
          style={{
            position: 'fixed',
            bottom: '64px',
            right: '20px',
            background: 'var(--ifm-color-success)',
            color: 'white',
            padding: '4px 8px',
            borderRadius: '12px',
            fontSize: '0.75rem',
            fontWeight: 500,
            zIndex: 999,
            boxShadow: '0 2px 8px rgba(0, 0, 0, 0.15)',
          }}
        >
          Text selected
        </div>
      )}

      {/* Book Content with Text Highlighting */}
      <TextHighlighter
        chapterId={chapterId}
        sectionId={sectionId}
        onTextSelect={handleTextSelect}
        onAskAboutSelection={handleAskAboutSelection}
        enabled={true}
      >
        {children}
      </TextHighlighter>

      {/* Chat Interface */}
      <ChatInterface
        isOpen={isChatOpen}
        onClose={handleCloseChat}
        selectedText={selection}
        chapterId={chapterId}
        onClearSelection={handleClearSelection}
      />
    </div>
  );
}

/**
 * Simple hook to manage chat state from outside the component
 */
export function useChatState() {
  const [isOpen, setIsOpen] = useState(false);

  const openChat = useCallback(() => setIsOpen(true), []);
  const closeChat = useCallback(() => setIsOpen(false), []);
  const toggleChat = useCallback(() => setIsOpen((prev) => !prev), []);

  return {
    isOpen,
    openChat,
    closeChat,
    toggleChat,
  };
}

export default BookPageWithChat;
