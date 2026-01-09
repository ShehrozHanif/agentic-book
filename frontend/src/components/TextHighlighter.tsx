/**
 * TextHighlighter Component - T041
 *
 * Handles text selection and highlighting for Q&A context.
 * Per Constitution IX: Highlighted context takes precedence over chapter context.
 */

import React, { useCallback, useEffect, useState } from 'react';

export interface TextSelection {
  text: string;
  startOffset: number;
  endOffset: number;
  chapterId?: string;
  sectionId?: string;
}

interface TextHighlighterProps {
  /** Chapter ID for context */
  chapterId?: string;
  /** Section ID for context */
  sectionId?: string;
  /** Callback when text is selected */
  onTextSelect: (selection: TextSelection | null) => void;
  /** Callback to trigger chat with selection */
  onAskAboutSelection?: (selection: TextSelection) => void;
  /** Whether highlighting is enabled */
  enabled?: boolean;
  /** Children content to enable highlighting on */
  children: React.ReactNode;
}

/**
 * TextHighlighter wraps content and enables text selection for Q&A.
 *
 * Usage:
 * ```tsx
 * <TextHighlighter
 *   chapterId="chapter_1"
 *   onTextSelect={(selection) => setSelectedText(selection)}
 *   onAskAboutSelection={(selection) => openChatWithSelection(selection)}
 * >
 *   <p>Book content here...</p>
 * </TextHighlighter>
 * ```
 */
export function TextHighlighter({
  chapterId,
  sectionId,
  onTextSelect,
  onAskAboutSelection,
  enabled = true,
  children,
}: TextHighlighterProps): JSX.Element {
  const [currentSelection, setCurrentSelection] = useState<TextSelection | null>(null);
  const [showPopup, setShowPopup] = useState(false);
  const [popupPosition, setPopupPosition] = useState({ x: 0, y: 0 });

  const handleMouseUp = useCallback(() => {
    if (!enabled) return;

    const selection = window.getSelection();
    if (!selection || selection.isCollapsed || !selection.toString().trim()) {
      // No selection or empty selection
      setCurrentSelection(null);
      setShowPopup(false);
      onTextSelect(null);
      return;
    }

    const selectedText = selection.toString().trim();
    if (selectedText.length < 3) {
      // Selection too short
      return;
    }

    const range = selection.getRangeAt(0);
    const rect = range.getBoundingClientRect();

    const newSelection: TextSelection = {
      text: selectedText,
      startOffset: range.startOffset,
      endOffset: range.endOffset,
      chapterId,
      sectionId,
    };

    setCurrentSelection(newSelection);
    onTextSelect(newSelection);

    // Position popup above selection
    setPopupPosition({
      x: rect.left + rect.width / 2,
      y: rect.top - 10,
    });
    setShowPopup(true);
  }, [enabled, chapterId, sectionId, onTextSelect]);

  const handleAskClick = useCallback(() => {
    if (currentSelection && onAskAboutSelection) {
      onAskAboutSelection(currentSelection);
      setShowPopup(false);
    }
  }, [currentSelection, onAskAboutSelection]);

  const handleClearSelection = useCallback(() => {
    window.getSelection()?.removeAllRanges();
    setCurrentSelection(null);
    setShowPopup(false);
    onTextSelect(null);
  }, [onTextSelect]);

  // Handle clicks outside to clear selection popup
  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      const target = e.target as HTMLElement;
      if (!target.closest('.text-highlighter-popup')) {
        // Don't clear if clicking on chat interface
        if (!target.closest('.chat-container')) {
          setShowPopup(false);
        }
      }
    };

    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  // Handle keyboard shortcuts
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      // Escape to clear selection
      if (e.key === 'Escape' && showPopup) {
        handleClearSelection();
      }
      // Ctrl/Cmd + Enter to ask about selection
      if ((e.ctrlKey || e.metaKey) && e.key === 'Enter' && currentSelection) {
        handleAskClick();
      }
    };

    document.addEventListener('keydown', handleKeyDown);
    return () => document.removeEventListener('keydown', handleKeyDown);
  }, [showPopup, currentSelection, handleClearSelection, handleAskClick]);

  return (
    <div
      className="text-highlighter-container"
      onMouseUp={handleMouseUp}
      style={{ position: 'relative' }}
    >
      {children}

      {/* Selection Popup */}
      {showPopup && currentSelection && (
        <div
          className="text-highlighter-popup"
          style={{
            position: 'fixed',
            left: popupPosition.x,
            top: popupPosition.y,
            transform: 'translate(-50%, -100%)',
            zIndex: 1001,
            background: 'var(--ifm-background-color)',
            border: '1px solid var(--ifm-color-emphasis-300)',
            borderRadius: '8px',
            padding: '8px 12px',
            boxShadow: '0 4px 12px rgba(0, 0, 0, 0.15)',
            display: 'flex',
            gap: '8px',
            alignItems: 'center',
          }}
        >
          <span style={{ fontSize: '0.875rem', color: 'var(--ifm-color-emphasis-700)' }}>
            {currentSelection.text.length} chars selected
          </span>
          <button
            onClick={handleAskClick}
            style={{
              background: 'var(--ifm-color-primary)',
              color: 'white',
              border: 'none',
              borderRadius: '4px',
              padding: '4px 12px',
              fontSize: '0.875rem',
              cursor: 'pointer',
              fontWeight: 500,
            }}
          >
            Ask Tutor
          </button>
          <button
            onClick={handleClearSelection}
            style={{
              background: 'transparent',
              color: 'var(--ifm-color-emphasis-600)',
              border: '1px solid var(--ifm-color-emphasis-300)',
              borderRadius: '4px',
              padding: '4px 8px',
              fontSize: '0.875rem',
              cursor: 'pointer',
            }}
            aria-label="Clear selection"
          >
            &times;
          </button>
        </div>
      )}
    </div>
  );
}

/**
 * Hook to manage text selection state
 */
export function useTextSelection() {
  const [selection, setSelection] = useState<TextSelection | null>(null);

  const clearSelection = useCallback(() => {
    window.getSelection()?.removeAllRanges();
    setSelection(null);
  }, []);

  return {
    selection,
    setSelection,
    clearSelection,
    hasSelection: selection !== null && selection.text.length > 0,
  };
}

export default TextHighlighter;
