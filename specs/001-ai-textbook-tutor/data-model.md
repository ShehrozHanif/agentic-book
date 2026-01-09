# Data Model: AI Textbook Tutor System

**Feature**: 001-ai-textbook-tutor
**Date**: 2025-01-09
**Phase**: 1 - Design

## Entity Overview

This document defines the data entities, their attributes, relationships, and validation
rules for the AI Textbook Tutor System.

---

## 1. User

**Description**: An authenticated individual who interacts with the tutor.

### Attributes

| Attribute | Type | Required | Description |
|-----------|------|----------|-------------|
| user_id | string (UUID) | Yes | Unique identifier from auth provider |
| email | string | Yes | User's email address |
| display_name | string | No | Optional display name |
| authenticated | boolean | Yes | Current authentication status |
| created_at | datetime | Yes | Account creation timestamp |
| last_active | datetime | Yes | Last interaction timestamp |

### Validation Rules
- user_id: Must be valid UUID format
- email: Must be valid email format
- authenticated: Must be true for any chatbot interaction

### Relationships
- Has one UserPreferences
- Has many Conversations (session-scoped, not persisted)

---

## 2. UserPreferences

**Description**: Persisted user settings. Strictly user-scoped per Constitution XI.

### Attributes

| Attribute | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| user_id | string (UUID) | Yes | - | Foreign key to User |
| learning_depth | enum | Yes | "beginner" | beginner or advanced |
| language_preference | string | Yes | "en" | ISO 639-1 code |
| chapter_format | enum | Yes | "detailed" | detailed or concise |
| updated_at | datetime | Yes | - | Last preference update |

### Validation Rules
- learning_depth: Must be "beginner" or "advanced"
- language_preference: Must be valid ISO 639-1 code
- chapter_format: Must be "detailed" or "concise"

### Constraints (Constitution XI)
- Only these explicit preferences may be persisted
- No factual knowledge storage
- No generated content storage
- No inferred understanding storage

---

## 3. BookContent

**Description**: The single source of truth for all tutor responses.

### Attributes

| Attribute | Type | Required | Description |
|-----------|------|----------|-------------|
| book_id | string | Yes | Unique identifier for the book |
| title | string | Yes | Book title |
| edition | string | Yes | Edition identifier |
| chapters | array[Chapter] | Yes | Ordered list of chapters |
| term_index | array[Term] | Yes | Indexed terms with definitions |

### Validation Rules
- book_id: Unique across system
- chapters: Must have at least one chapter
- Hackathon constraint: Single book, single edition

---

## 4. Chapter

**Description**: A subdivision of the book containing text content.

### Attributes

| Attribute | Type | Required | Description |
|-----------|------|----------|-------------|
| chapter_id | string | Yes | Unique identifier |
| book_id | string | Yes | Foreign key to BookContent |
| title | string | Yes | Chapter title |
| order | integer | Yes | Display order (1-indexed) |
| sections | array[Section] | Yes | Ordered list of sections |
| content_text | string | Yes | Full chapter text |

### Relationships
- Belongs to BookContent
- Has many Sections

---

## 5. Section

**Description**: A subdivision of a chapter for finer-grained retrieval.

### Attributes

| Attribute | Type | Required | Description |
|-----------|------|----------|-------------|
| section_id | string | Yes | Unique identifier |
| chapter_id | string | Yes | Foreign key to Chapter |
| title | string | No | Section heading (if any) |
| order | integer | Yes | Display order within chapter |
| content_text | string | Yes | Section text content |
| page_range | string | No | e.g., "23-25" |

---

## 6. Term

**Description**: An indexed term with its book-defined definition.

### Attributes

| Attribute | Type | Required | Description |
|-----------|------|----------|-------------|
| term_id | string | Yes | Unique identifier |
| book_id | string | Yes | Foreign key to BookContent |
| term | string | Yes | The term itself |
| definition | string | Yes | Book's definition of the term |
| chapter_refs | array[string] | Yes | Chapters where term appears |

### Validation Rules
- Definition must come from book content only
- No external definitions allowed (Constitution II)

---

## 7. HighlightedText

**Description**: A user-selected passage from the book, used as Q&A context.

### Attributes

| Attribute | Type | Required | Description |
|-----------|------|----------|-------------|
| selection_id | string | Yes | Unique identifier (session-scoped) |
| user_id | string | Yes | Foreign key to User |
| chapter_id | string | Yes | Source chapter |
| section_id | string | No | Source section (if applicable) |
| start_offset | integer | Yes | Character offset start |
| end_offset | integer | Yes | Character offset end |
| selected_text | string | Yes | The highlighted content |
| created_at | datetime | Yes | Selection timestamp |

### Validation Rules
- selected_text must match content at specified offsets
- Not persisted beyond session (Constitution XI)

### Context Precedence (Constitution IX)
- When present, highlighted text takes precedence over chapter context
- All responses constrained to this text only

---

## 8. Conversation

**Description**: A session of interactions between user and tutor.

### Attributes

| Attribute | Type | Required | Description |
|-----------|------|----------|-------------|
| conversation_id | string | Yes | Unique identifier |
| user_id | string | Yes | Foreign key to User |
| started_at | datetime | Yes | Session start |
| messages | array[Message] | Yes | Ordered list of messages |

### Constraints (Constitution XI, XII)
- Not persisted beyond session scope
- No factual memory storage
- Conversation context cleared on session end

---

## 9. Message

**Description**: A single exchange within a conversation.

### Attributes

| Attribute | Type | Required | Description |
|-----------|------|----------|-------------|
| message_id | string | Yes | Unique identifier |
| conversation_id | string | Yes | Foreign key to Conversation |
| role | enum | Yes | "user" or "assistant" |
| content | string | Yes | Message text |
| intent | string | No | Classified intent (if assistant) |
| highlighted_context | string | No | Referenced highlighted text |
| timestamp | datetime | Yes | Message timestamp |
| metadata | object | No | Routing/agent coordination data |

---

## 10. IntentClassification

**Description**: Router output for user intent.

### Attributes

| Attribute | Type | Required | Description |
|-----------|------|----------|-------------|
| intent_type | enum | Yes | Classification result |
| confidence | float | Yes | 0.0 to 1.0 |
| context_type | enum | Yes | highlighted or chapter |
| chapter_id | string | No | Inferred chapter (if applicable) |

### Intent Types
| Value | Description |
|-------|-------------|
| summary | Request for chapter summary |
| definition | Request for term definition |
| explanation | Request for concept explanation |
| qa | General question about content |
| out_of_scope | Question outside book content |
| refusal | Request that must be refused |

---

## Entity Relationship Diagram (Text)

```text
User (1) ──────────────── (1) UserPreferences
  │
  └──── (1) ──── (*) Conversation [session-scoped]
                      │
                      └──── (*) Message
                               │
                               └──── IntentClassification

BookContent (1) ──── (*) Chapter ──── (*) Section
     │
     └──── (*) Term

HighlightedText [session-scoped]
     │
     └──── references ──── Chapter/Section
```

---

## State Transitions

### User Authentication State

```text
[Anonymous] ─── Sign In ───> [Authenticated]
     ▲                              │
     │                              │
     └──── Session Expired ─────────┘
```

### Conversation State

```text
[No Conversation] ─── User Message ───> [Active]
        ▲                                   │
        │                                   │
        └──── Session End ──────────────────┘
```

---

## Constraints Summary

| Entity | Persistence | Scope | Constitutional Reference |
|--------|-------------|-------|-------------------------|
| User | Permanent | Global | V |
| UserPreferences | Permanent | User-scoped | V, XI |
| BookContent | Permanent | Global | II |
| Chapter | Permanent | Book-scoped | II |
| Section | Permanent | Chapter-scoped | II |
| Term | Permanent | Book-scoped | II |
| HighlightedText | Session | User-session | IX, XI |
| Conversation | Session | User-session | XI, XII |
| Message | Session | Conversation-scoped | XI, XII |

---

## End of Data Model
