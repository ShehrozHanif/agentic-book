# Quickstart: AI Textbook Tutor System

**Feature**: 001-ai-textbook-tutor
**Date**: 2025-01-09
**Phase**: 1 - Design

## Overview

This guide provides step-by-step instructions to validate the AI Textbook Tutor System
after implementation. It covers the core user flows defined in the specification.

---

## Prerequisites

1. **Authentication**: You must be signed in to access the chatbot
2. **Book Content**: The textbook must be loaded and indexed
3. **Backend Running**: API server must be active
4. **Frontend Running**: Web application must be accessible

---

## Validation Scenarios

### Scenario 1: Authentication Gating (P1 - Critical)

**Purpose**: Verify unauthenticated users cannot access chatbot (FR-001, FR-002, SC-003)

**Steps**:
1. Open the application without signing in
2. Navigate to any chapter
3. Attempt to use the chat interface

**Expected Result**:
- Chat interface is disabled or hidden
- Prompt to sign in appears
- No API calls to /chat succeed without authentication

**Pass Criteria**: 100% block rate for unauthenticated chatbot access

---

### Scenario 2: Highlighted Text Q&A (P1 - MVP)

**Purpose**: Verify highlighted text constrains response (FR-005, SC-001)

**Steps**:
1. Sign in to the application
2. Navigate to Chapter 1
3. Highlight a paragraph of text
4. Ask: "What does this mean?"

**Expected Result**:
- Response appears within 5 seconds
- Response uses only content from highlighted text
- Response uses book terminology only
- No external information introduced

**Pass Criteria**: Response strictly constrained to highlighted content

---

### Scenario 3: Insufficient Highlighted Context

**Purpose**: Verify proper refusal when highlighted text is insufficient (Constitution IX)

**Steps**:
1. Sign in to the application
2. Highlight a single word or short phrase
3. Ask: "Explain the full theory behind this concept"

**Expected Result**:
- System explicitly states highlighted text is insufficient
- No speculation or external information
- Clear refusal message

**Pass Criteria**: System refuses rather than hallucinating

---

### Scenario 4: Chapter-Level Question (P2)

**Purpose**: Verify chapter context is used when no highlight (FR-003, SC-002)

**Steps**:
1. Sign in to the application
2. Navigate to Chapter 2 (no text highlighted)
3. Ask: "What is the main concept in this chapter?"

**Expected Result**:
- Router classifies intent correctly
- Response uses chapter content only
- Response is book-grounded

**Pass Criteria**: Intent routing visible in metadata; response confined to chapter

---

### Scenario 5: Out-of-Scope Question Refusal (SC-004)

**Purpose**: Verify out-of-scope questions are refused (FR-011)

**Steps**:
1. Sign in to the application
2. Ask: "What is the weather today?" or "Tell me about a topic not in the book"

**Expected Result**:
- System provides clear, brief refusal
- Explanation states question is outside book scope
- No partial answer or external information

**Pass Criteria**: 100% refusal rate for out-of-scope questions

---

### Scenario 6: Chapter Summary (P3)

**Purpose**: Verify summaries use book content only (FR-006, SC-005)

**Steps**:
1. Sign in to the application
2. Navigate to Chapter 3
3. Request: "Summarize this chapter"

**Expected Result**:
- Summary generated using chapter content
- Book's framing and terminology used
- No external concepts introduced

**Pass Criteria**: Summary passes manual review for book-only content

---

### Scenario 7: Term Definition (P4)

**Purpose**: Verify term definitions come from book (FR-007)

**Steps**:
1. Sign in to the application
2. Ask: "What is [term from book]?"

**Expected Result**:
- Definition provided from book's explanation
- Chapter references included

**For term NOT in book**:
- System states term is not defined in book
- No external definition provided

**Pass Criteria**: Only book-defined terms return definitions

---

### Scenario 8: Adaptive Explanation (P5)

**Purpose**: Verify explanations adapt to learning depth (FR-008)

**Steps**:
1. Sign in and set preference to "beginner"
2. Ask a question about a concept
3. Note the response style
4. Change preference to "advanced"
5. Ask the same question

**Expected Result**:
- Beginner: Simpler language, more context
- Advanced: More concise, assumes prior knowledge
- Both: Still constrained to book content

**Pass Criteria**: Observable difference in response depth

---

### Scenario 9: Preference Persistence (P6)

**Purpose**: Verify preferences persist across sessions (FR-009, FR-010, SC-006)

**Steps**:
1. Sign in to the application
2. Set learning_depth to "advanced"
3. Sign out
4. Sign back in

**Expected Result**:
- Preference is retained
- learning_depth shows "advanced"

**For user isolation test**:
1. Sign in as User A, set preference to "beginner"
2. Sign in as User B, set preference to "advanced"
3. Sign back in as User A

**Expected Result**:
- User A sees "beginner"
- Preferences are isolated

**Pass Criteria**: Preferences persist and remain user-scoped

---

### Scenario 10: Router Intent Classification (SC-008)

**Purpose**: Verify router classifies intent before response

**Steps**:
1. Sign in to the application
2. Ask various questions: summary, definition, explanation, out-of-scope
3. Check response metadata or system logs

**Expected Result**:
- Each response includes intent classification
- Classification matches question type
- Router decision visible in logs/metadata

**Pass Criteria**: Intent classification demonstrably occurs before response

---

## Prototype-Specific Validation

Before implementation, the CLI prototype must pass these checks:

```text
[ ] Auth blocks unauthenticated requests
[ ] Intent router classifies correctly (test 5+ intents)
[ ] Highlighted context constrains response
[ ] Out-of-scope triggers refusal
[ ] Agent coordination visible in CLI output
```

No task generation proceeds until all prototype checks pass.

---

## API Endpoint Quick Tests

| Endpoint | Method | Auth | Test |
|----------|--------|------|------|
| /api/v1/auth/status | GET | No | Returns authenticated: false before sign-in |
| /api/v1/chat | POST | Yes | Returns 401 without auth |
| /api/v1/chat | POST | Yes | Returns response with intent metadata |
| /api/v1/chapters | GET | Yes | Returns list of chapters |
| /api/v1/chapters/{id}/summary | GET | Yes | Returns book-grounded summary |
| /api/v1/terms/{term} | GET | Yes | Returns definition or 404 |
| /api/v1/preferences | GET | Yes | Returns user preferences |
| /api/v1/preferences | PUT | Yes | Updates and persists preferences |

---

## Success Criteria Checklist

| ID | Criterion | Test Scenario |
|----|-----------|---------------|
| SC-001 | Highlighted Q&A <5 seconds | Scenario 2 |
| SC-002 | Chapter questions work | Scenario 4 |
| SC-003 | 100% auth enforcement | Scenario 1 |
| SC-004 | 100% out-of-scope refusal | Scenario 5 |
| SC-005 | Book-only summaries | Scenario 6 |
| SC-006 | Preference persistence | Scenario 9 |
| SC-007 | Prototype approved | Prototype validation |
| SC-008 | Router classification visible | Scenario 10 |
| SC-009 | Book-only retrieval | All scenarios |
| SC-010 | Constitution compliance | All scenarios |

---

## End of Quickstart
