/**
 * Chat API Service - Frontend
 *
 * Handles chat API calls to the backend.
 * Per Constitution V: All chatbot interactions require authentication.
 * Per Constitution IX: Highlighted context takes precedence over chapter context.
 */

// Types
export interface ChatRequest {
  message: string;
  chapter_id?: string;
  highlighted_text?: string;
}

export interface ChatMetadata {
  context_type: 'highlighted' | 'chapter' | 'none';
  confidence: number;
  agent_used: string;
  processing_time_ms: number;
}

export interface ChatResponse {
  response: string;
  intent: string;
  metadata: ChatMetadata;
}

export interface ChatRefusalResponse {
  response: string;
  intent: string;
  reason: string;
  metadata: ChatMetadata;
}

export interface ContextCheckResponse {
  is_sufficient: boolean;
  reason: string;
  character_count: number;
  word_count: number;
  recommendations: string[];
}

export type ChatResult = ChatResponse | ChatRefusalResponse;

// API base URL
const API_BASE = process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1';

/**
 * Check if a response is a refusal
 */
export function isRefusal(response: ChatResult): response is ChatRefusalResponse {
  return 'reason' in response;
}

/**
 * Send a chat message to the AI tutor
 *
 * @param request - Chat request with message and optional context
 * @returns Chat response or error
 */
export async function sendChatMessage(request: ChatRequest): Promise<ChatResult> {
  try {
    const response = await fetch(`${API_BASE}/chat`, {
      method: 'POST',
      credentials: 'include', // Include auth cookies
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(request),
    });

    if (response.status === 401) {
      throw new Error('Authentication required. Please log in to use the chatbot.');
    }

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail?.message || 'Failed to send message');
    }

    return await response.json();
  } catch (error) {
    console.error('Chat request failed:', error);
    throw error;
  }
}

/**
 * Check if highlighted text provides sufficient context
 *
 * @param highlightedText - The text the user has highlighted
 * @returns Context check response
 */
export async function checkContextSufficiency(
  highlightedText: string
): Promise<ContextCheckResponse> {
  try {
    const params = new URLSearchParams({ highlighted_text: highlightedText });
    const response = await fetch(`${API_BASE}/chat/context-check?${params}`, {
      method: 'GET',
      credentials: 'include',
      headers: {
        'Content-Type': 'application/json',
      },
    });

    if (response.status === 401) {
      throw new Error('Authentication required');
    }

    if (!response.ok) {
      throw new Error('Failed to check context');
    }

    return await response.json();
  } catch (error) {
    console.error('Context check failed:', error);
    throw error;
  }
}

/**
 * Message type for chat history
 */
export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
  metadata?: ChatMetadata;
  highlightedText?: string;
  isRefusal?: boolean;
  refusalReason?: string;
}

/**
 * Generate a unique message ID
 */
export function generateMessageId(): string {
  return `msg_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
}

/**
 * Create a user message
 */
export function createUserMessage(
  content: string,
  highlightedText?: string
): ChatMessage {
  return {
    id: generateMessageId(),
    role: 'user',
    content,
    timestamp: new Date(),
    highlightedText,
  };
}

/**
 * Create an assistant message from API response
 */
export function createAssistantMessage(response: ChatResult): ChatMessage {
  const message: ChatMessage = {
    id: generateMessageId(),
    role: 'assistant',
    content: response.response,
    timestamp: new Date(),
    metadata: response.metadata,
  };

  if (isRefusal(response)) {
    message.isRefusal = true;
    message.refusalReason = response.reason;
  }

  return message;
}
