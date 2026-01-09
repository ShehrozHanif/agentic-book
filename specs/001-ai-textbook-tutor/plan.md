# Implementation Plan: AI Textbook Tutor System

**Branch**: `001-ai-textbook-tutor` | **Date**: 2025-01-09 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-ai-textbook-tutor/spec.md`

## Summary

Build an agent-orchestrated AI textbook tutor that allows authenticated users to interactively
learn from a single textbook through summaries, highlighted-text Q&A, and tutor-style
explanations. The system enforces strict book-only knowledge boundaries via router-based intent
classification, with all agent execution flowing through a centralized orchestrator. A CLI-driven
prototype validates authentication gating, intent routing, and refusal behavior before
implementation begins.

## Technical Context

**Language/Version**: Python 3.11+ (backend agents), TypeScript/React (frontend)
**Primary Dependencies**: OpenAI Agents SDK, Gemini API (router), Docusaurus (book display)
**Storage**: User preferences in session-scoped storage (no factual memory persistence)
**Testing**: pytest (backend), manual validation (prototype phase)
**Target Platform**: Web application (browser-based)
**Project Type**: Web application (frontend + backend)
**Performance Goals**: <5 seconds response time for highlighted-text Q&A (SC-001)
**Constraints**: Hackathon time-boxed, demo-first, minimal UI complexity
**Scale/Scope**: Single textbook, single edition, authenticated users only

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Constitutional Principle | Plan Alignment | Status |
|--------------------------|----------------|--------|
| I. Core Quality Principles | Accuracy over creativity enforced via book-only RAG | PASS |
| II. Knowledge Scope | RAG Agent retrieves only book content (Section 2.5) | PASS |
| III. AI Behavior Rules | Refusal hierarchy prevents hallucination (Section 4.2) | PASS |
| IV. Tone Standards | Tutor Agent uses semi-academic style | PASS |
| V. Authentication | Auth layer is hard gate before orchestration (Section 2.2) | PASS |
| VI. Technical Constraints | Spec-Kit Plus workflow followed, prototype required | PASS |
| VII. Agent Boundaries | Orchestrator is single authority (Section 2.3) | PASS |
| VIII. Intent Routing | Router classifies intent before response (Section 2.3) | PASS |
| IX. Highlighted-Context | Highlighted context takes precedence (Section 4.1) | PASS |
| X. Translation | Optional, preserves meaning only | PASS |
| XI. Memory Semantics | Only preferences persisted (Section 3) | PASS |
| XII. Failure/Refusal | Refusal overrides all outputs (Section 4.2) | PASS |
| XIII. Prototype Gate | CLI prototype required before implementation (Section 5) | PASS |
| XIV. Multi-Model Neutrality | Model choice never overrides constitution (Section 2.4) | PASS |
| XV. Skill Hierarchy | Constitution overrides skills (Section 2.6) | PASS |
| XVI. Red Lines | All red lines addressed via architecture | PASS |
| XVII. Evaluation Philosophy | Correctness and boundary discipline prioritized | PASS |
| XVIII. Authority | Constitution has highest authority | PASS |

**Gate Status**: PASSED - All constitutional principles satisfied.

## Architectural Overview

The system is designed as an **agent-orchestrated AI textbook tutor** operating over a
**single textbook and single edition**, with strict enforcement of:

- Book-only knowledge boundaries
- Authentication-gated chatbot access
- Router-based intent classification
- Prototype-first validation

All components operate under the authority of the **approved constitution and specification**.
No component may bypass orchestration, routing, or policy enforcement.

## Major System Components

### 2.1 User Interface Layer

**Responsibilities**:
- Display static textbook content to all users
- Allow text highlighting and selection
- Expose chatbot interaction **only to authenticated users**
- Transparently surface refusals, uncertainty, and scope limits

**Boundary Rule**:
- Unauthenticated users may **read only**
- All chatbot interaction requires authentication

**Non-Goals**:
- High-fidelity UI polish
- Production-grade design systems

### 2.2 Authentication & Access Control Layer

**Responsibilities**:
- Enforce sign-in before any chatbot interaction
- Associate all persisted memory with authenticated user identity
- Block all agent invocation for unauthenticated users

**Authority**:
This layer is a **hard gate** and executes **before orchestration**.
No authentication → no routing → no agents.

### 2.3 Orchestration & Routing Layer (Single Authority)

**Responsibilities**:
- Serve as the **single entry point** for all chatbot requests
- Perform router-based intent classification **before any response**
- Select the safest interpretation when intent is ambiguous
- Invoke agents and skills **only through orchestration**

**Authority Rule**:
- No agent may invoke another agent directly
- All agent execution flows through the Orchestrator Agent

### 2.4 Router Model Neutrality

- The routing layer is **model-agnostic**
- Multiple LLMs may be used (e.g., Gemini via router, OpenAI Agents SDK)
- **Model choice must never override constitutional or specification rules**
- Safety, scope, and refusal behavior always take precedence over model behavior

This guarantees deterministic governance independent of model variability.

### 2.5 Agent Layer

Specialized agents operate with **strict responsibility boundaries**:

| Agent | Responsibility |
|-------|----------------|
| **Orchestrator Agent** | Sole authority for agent invocation and flow coordination |
| **Tutor Agent** | Produces pedagogical explanations strictly confined to book terminology |
| **RAG Agent** | Retrieves only book passages and book-derived metadata |
| **Auth & Policy Agent** | Enforces authentication, memory rules, refusals, scope constraints |
| **Prototype Agent** | Generates validation artifacts only (non-production) |

Agents are isolated, reusable, and never autonomous beyond their mandate.

### 2.6 Skill Layer (Reusable Intelligence)

Skills encode deterministic behaviors:

- Intent classification guidance
- Highlighted-context enforcement
- Book-only constraint enforcement
- Refusal and out-of-scope handling
- Teaching tone and depth adaptation
- Term definition handling
- Preference-aware personalization

**Authority Rule**:
- Skills are advisory until triggered
- When triggered, skills are binding
- Skills are always subordinate to: (1) Constitution, (2) Specification, (3) Orchestrator

## Memory Ownership & Personalization Boundary

- All persisted memory is **strictly user-scoped**
- Only explicit user preferences may be stored (learning depth, language)
- No factual knowledge, inferred understanding, or generated content is persisted
- Memory is inaccessible across users

This ensures privacy, auditability, and predictable behavior.

## Context & Refusal Authority Rules

### 4.1 Highlighted vs. Non-Highlighted Context Precedence

- If highlighted or selected text is provided, **all responses MUST be constrained strictly
  to that text**
- Highlighted context **always takes precedence** over routed chapter-level or inferred context
- If highlighted content is insufficient to answer the question, the system MUST explicitly
  state this and refuse to speculate

### 4.2 Refusal Authority Hierarchy

- Any refusal triggered by authentication, policy, scope, or safety enforcement **overrides
  all tutor or retrieval outputs**
- If any agent or skill flags a response as invalid or out-of-scope, the system MUST refuse
  rather than partially answer
- Refusal behavior always takes precedence over helpfulness or completeness

## Prototype Validation Gate (MANDATORY)

### 5.1 Prototype Purpose

The prototype exists to validate:
- Authentication gating
- Highlight → ask → answer/refusal flow
- Router-based intent classification
- Agent and skill coordination
- Refusal and failure visibility

### 5.2 Prototype Output Form

The prototype MUST be:
- **CLI-driven**
- Simulated interaction-based
- Focused on behavior and flow
- Free of production code or finalized UI

The prototype MUST NOT:
- Be a UI mock
- Be treated as implementation
- Bypass constitutional or specification rules

### 5.3 Prototype Approval Criteria

A prototype is approved **only if it demonstrably shows**:
- Authentication gating before chatbot access
- Correct intent routing decisions
- Proper highlighted-context enforcement
- Correct refusals for out-of-scope or insufficient-context queries
- Clear visibility into agent coordination and decision flow

No task generation or implementation may proceed without explicit prototype approval.

## Project Structure

### Documentation (this feature)

```text
specs/001-ai-textbook-tutor/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output
└── tasks.md             # Phase 2 output (/sp.tasks command)
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── agents/
│   │   ├── orchestrator.py      # Central coordination
│   │   ├── tutor.py             # Pedagogical responses
│   │   ├── rag.py               # Book content retrieval
│   │   └── auth_policy.py       # Authentication & refusal
│   ├── skills/
│   │   ├── intent_classification.py
│   │   ├── highlighted_context.py
│   │   ├── book_only_constraint.py
│   │   ├── refusal_handling.py
│   │   └── teaching_tone.py
│   ├── router/
│   │   └── intent_router.py     # Model-agnostic routing
│   ├── memory/
│   │   └── user_preferences.py  # User-scoped persistence
│   └── api/
│       └── chat_endpoints.py    # Authenticated endpoints
└── tests/
    ├── contract/
    ├── integration/
    └── unit/

frontend/
├── src/
│   ├── components/
│   │   ├── BookViewer.tsx       # Static content display
│   │   ├── TextHighlighter.tsx  # Selection handling
│   │   └── ChatInterface.tsx    # Auth-gated chatbot
│   ├── pages/
│   │   └── ChapterPage.tsx
│   └── services/
│       ├── auth.ts              # Authentication
│       └── chat.ts              # API calls
└── tests/

prototype/
├── cli_prototype.py             # Validation artifact
└── scenarios/
    ├── auth_gating.txt
    ├── highlighted_qa.txt
    └── refusal_handling.txt
```

**Structure Decision**: Web application structure with separate frontend (React/TypeScript)
and backend (Python agents). Prototype directory for CLI-driven validation artifacts.

## Execution Sequence & Dependencies

Execution proceeds in strict order:

1. Constitution (Approved)
2. Specification (Approved)
3. Clarify (Completed)
4. **Architectural Plan (This phase)**
5. Prototype Generation & Approval
6. Task Decomposition
7. Controlled Implementation
8. Validation & Demo Preparation

Violating this sequence is prohibited.

## Architectural Decisions Requiring ADRs

The following decisions may require ADRs:

| Decision | Trigger |
|----------|---------|
| Router model selection strategy | When choosing between Gemini/OpenAI |
| Memory persistence schema | When designing user preference storage |
| RAG chunking and indexing strategy | When ingesting book content |
| Authentication integration boundaries | When implementing auth layer |

ADRs will be created **only after planning approval** and before task execution.

## Complexity Tracking

> No constitution violations requiring justification. All architectural decisions align with
> constitutional principles.

| Aspect | Approach | Justification |
|--------|----------|---------------|
| Multi-agent architecture | 5 specialized agents | Required for separation of concerns per Constitution VII |
| Skill layer | 7 reusable skills | Supports deterministic behavior per Constitution VIII |
| Prototype gate | CLI-driven validation | Required per Constitution XIII |

---

## End of Plan
