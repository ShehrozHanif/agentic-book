# Research: AI Textbook Tutor System

**Feature**: 001-ai-textbook-tutor
**Date**: 2025-01-09
**Phase**: 0 - Research & Discovery

## Research Summary

This document consolidates research findings for all technical decisions in the AI Textbook
Tutor System. All NEEDS CLARIFICATION items from the Technical Context have been resolved.

---

## 1. Agent Framework Selection

### Decision
OpenAI Agents SDK for agent orchestration and coordination.

### Rationale
- Native support for multi-agent coordination patterns
- Built-in tool calling and function execution
- Compatible with router-based intent classification
- Supports Gemini API integration for routing decisions
- Hackathon-appropriate: quick setup, good documentation

### Alternatives Considered
| Alternative | Reason Rejected |
|-------------|-----------------|
| LangChain Agents | Higher complexity for hackathon scope |
| Custom agent framework | Time constraints prohibit |
| AutoGen | Overkill for single-user demo |

---

## 2. Router Model Strategy

### Decision
Gemini API for intent classification routing, with OpenAI for response generation.

### Rationale
- Gemini provides fast, cost-effective classification
- Multi-model approach enables best-of-breed selection
- Router neutrality enforced: model choice never overrides constitution
- Fallback to OpenAI if Gemini unavailable

### Implementation Pattern
```text
User Request → Auth Check → Gemini Router (classify intent)
                              ↓
            [summary | definition | qa | refusal | out-of-scope]
                              ↓
           Orchestrator → Select Agent → OpenAI Response
```

---

## 3. RAG & Book Content Retrieval

### Decision
Simple vector-based retrieval using book chapter chunks.

### Rationale
- Single textbook, single edition = bounded scope
- Chapter-level chunking aligns with user story P2/P3
- No cross-book retrieval needed
- Hackathon constraint: minimal infrastructure

### Chunking Strategy
- Primary unit: Chapter
- Secondary unit: Section within chapter
- Tertiary: Paragraph for highlighted-text Q&A
- Metadata: chapter_id, section_id, page_range, term_index

### Alternatives Considered
| Alternative | Reason Rejected |
|-------------|-----------------|
| Full semantic search | Overkill for single book |
| Keyword-only | Insufficient for natural language Q&A |
| Graph-based retrieval | Complexity exceeds hackathon scope |

---

## 4. Authentication Integration

### Decision
Session-based authentication with auth provider integration.

### Rationale
- Standard pattern for web applications
- User-scoped preference storage requires identity
- Hard gate enforcement: no auth = no chatbot
- Assumption confirmed: authentication infrastructure available

### Implementation Pattern
```text
Request → Check Session Token → Valid?
                                 ↓ No → Block + Redirect to Sign-in
                                 ↓ Yes → Allow Orchestrator Access
```

---

## 5. User Preference Storage

### Decision
In-session storage with user-scoped persistence layer.

### Rationale
- Constitution XI: only preferences may persist
- Constitution V: memory strictly user-scoped
- No factual knowledge storage allowed
- Simple key-value: {user_id: {learning_depth, language, format}}

### Preference Schema
| Key | Values | Default |
|-----|--------|---------|
| learning_depth | beginner, advanced | beginner |
| language_preference | en (extensible) | en |
| chapter_format | detailed, concise | detailed |

---

## 6. Frontend Technology

### Decision
React/TypeScript with Docusaurus for book content display.

### Rationale
- Docusaurus: optimized for documentation/book content
- React: component-based text highlighting
- TypeScript: type safety for API contracts
- Hackathon-appropriate: fast scaffolding

### Component Breakdown
| Component | Responsibility |
|-----------|----------------|
| BookViewer | Static chapter display |
| TextHighlighter | Selection capture |
| ChatInterface | Auth-gated Q&A panel |

---

## 7. Prototype Approach

### Decision
CLI-driven Python prototype with simulated interactions.

### Rationale
- Constitution XIII: prototype required before implementation
- CLI avoids UI complexity
- Focus on flow validation, not presentation
- Scenarios: auth_gating, highlighted_qa, refusal_handling

### Prototype Validation Checklist
- [ ] Auth blocks unauthenticated requests
- [ ] Intent router classifies correctly
- [ ] Highlighted context constrains response
- [ ] Out-of-scope triggers refusal
- [ ] Agent coordination visible in logs

---

## 8. Testing Strategy

### Decision
pytest for backend, manual validation for prototype phase.

### Rationale
- Hackathon scope limits comprehensive test coverage
- Contract tests for API endpoints
- Integration tests for agent coordination
- Manual prototype validation before task generation

---

## 9. Performance Targets

### Decision
<5 seconds for highlighted-text Q&A (SC-001).

### Rationale
- Derived from specification success criteria
- Achievable with single-turn RAG + LLM
- Summaries may take longer (acceptable for demo)

---

## 10. Skill Implementation Pattern

### Decision
Skills as Python modules with deterministic behavior.

### Rationale
- Constitution VIII: skills binding when triggered
- Modular: one file per skill
- Testable: each skill has clear input/output contract
- Subordinate to constitution/specification/orchestrator

### Skill Inventory
| Skill | Trigger |
|-------|---------|
| intent_classification | Every request |
| highlighted_context | Text selection present |
| book_only_constraint | Every response |
| refusal_handling | Out-of-scope or insufficient context |
| teaching_tone | Every response |
| term_definition | "What is X?" pattern |
| preference_personalization | User has non-default prefs |

---

## Resolved NEEDS CLARIFICATION Items

| Item | Resolution |
|------|------------|
| Language/Version | Python 3.11+, TypeScript/React |
| Primary Dependencies | OpenAI Agents SDK, Gemini API, Docusaurus |
| Storage | Session-scoped user preferences only |
| Testing | pytest, manual prototype validation |
| Target Platform | Web application (browser) |
| Performance Goals | <5 seconds for Q&A |
| Scale/Scope | Single textbook, authenticated users |

---

## End of Research
