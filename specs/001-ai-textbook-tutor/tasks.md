# Tasks: AI Textbook Tutor System

**Input**: Design documents from `/specs/001-ai-textbook-tutor/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/api-contracts.yaml
**Prototype**: APPROVED (cli_prototype.md validated all 5 scenarios)

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

Web application structure per plan.md:
- **Backend**: `backend/src/` (Python 3.11+)
- **Frontend**: `frontend/src/` (React/TypeScript with Docusaurus)
- **Tests**: `backend/tests/`, `frontend/tests/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [x] T001 Create project structure per plan.md (backend/, frontend/, prototype/)
- [x] T002 [P] Initialize Python 3.11+ backend with FastAPI in backend/
- [x] T003 [P] Initialize React/TypeScript frontend with Docusaurus in frontend/
- [x] T004 [P] Configure linting (ruff for Python, ESLint for TypeScript)
- [x] T005 [P] Set up environment configuration (.env.example, config loading)
- [x] T006 Install OpenAI Agents SDK dependency in backend/requirements.txt
- [x] T007 Install Gemini API client dependency in backend/requirements.txt

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**CRITICAL**: No user story work can begin until this phase is complete

### 2.1 Authentication Layer (Constitution V - Hard Gate)

- [x] T008 Implement session-based auth middleware in backend/src/middleware/auth.py
- [x] T009 Create auth status endpoint GET /api/v1/auth/status in backend/src/api/auth.py
- [x] T010 [P] Implement auth service with session token validation in backend/src/services/auth_service.py
- [x] T011 [P] Create frontend auth context and hook in frontend/src/services/auth.ts
- [x] T012 Implement auth gate for all chatbot endpoints in backend/src/middleware/auth.py

### 2.2 Router & Intent Classification (Constitution VIII)

- [x] T013 Define intent taxonomy enum (SUMMARY, EXPLANATION, DEFINITION, QA, OUT_OF_SCOPE, REFUSAL) in backend/src/router/intent_types.py
- [x] T014 Implement Gemini-based intent router in backend/src/router/intent_router.py
- [x] T015 Create router confidence threshold configuration in backend/src/router/config.py
- [x] T016 Implement low-confidence fallback rule (refuse on ambiguity) in backend/src/router/intent_router.py

### 2.3 Agent Framework (Constitution VII - Single Authority)

- [x] T017 Create base agent abstract class in backend/src/agents/base.py
- [x] T018 Implement Orchestrator Agent as single entry point in backend/src/agents/orchestrator.py
- [x] T019 Create Auth & Policy Agent for enforcement in backend/src/agents/auth_policy.py
- [x] T020 Define agent invocation contract (no agent self-invocation) in backend/src/agents/orchestrator.py

### 2.4 Book Content Infrastructure

- [x] T021 Create BookContent model in backend/src/models/book_content.py
- [x] T022 [P] Create Chapter model in backend/src/models/chapter.py
- [x] T023 [P] Create Section model in backend/src/models/section.py (included in chapter.py)
- [x] T024 [P] Create Term model in backend/src/models/term.py
- [x] T025 Implement book content loader/indexer in backend/src/services/book_loader.py

### 2.5 Core Skills Layer (Constitution VIII)

- [x] T026 Create base skill abstract class in backend/src/skills/base.py
- [x] T027 [P] Implement intent_classification skill in backend/src/skills/intent_classification.py
- [x] T028 [P] Implement book_only_constraint skill in backend/src/skills/book_only_constraint.py
- [x] T029 [P] Implement refusal_handling skill in backend/src/skills/refusal_handling.py
- [x] T030 [P] Implement teaching_tone skill in backend/src/skills/teaching_tone.py

### 2.6 API Core Structure

- [x] T031 Create FastAPI app with CORS and middleware in backend/src/main.py
- [x] T032 Implement base error response schemas in backend/src/schemas/errors.py
- [x] T033 Create request/response schemas per api-contracts.yaml in backend/src/schemas/chat.py

**Checkpoint**: Foundation ready - user story implementation can now begin

---

## Phase 3: User Story 1 - Highlighted Text Q&A (Priority: P1) MVP

**Goal**: Logged-in user highlights passage, asks question, receives explanation constrained to selected text only

**Independent Test**: Log in, highlight text, ask "What does this mean?", verify response is constrained to highlighted content

**Success Criteria**: SC-001 (<5 seconds), FR-005

### Implementation for User Story 1

- [x] T034 [US1] Create HighlightedText model in backend/src/models/highlighted_text.py
- [x] T035 [US1] Implement highlighted_context skill (precedence enforcement) in backend/src/skills/highlighted_context.py
- [x] T036 [US1] Implement RAG Agent for book content retrieval in backend/src/agents/rag.py
- [x] T037 [US1] Implement Tutor Agent for pedagogical responses in backend/src/agents/tutor.py
- [x] T038 [US1] Create POST /api/v1/chat endpoint with highlighted_text support in backend/src/api/chat.py
- [x] T039 [US1] Implement context precedence rules (Highlighted > Chapter > None) in backend/src/agents/orchestrator.py
- [x] T040 [US1] Add insufficient context detection and refusal in backend/src/skills/highlighted_context.py
- [x] T041 [P] [US1] Create TextHighlighter component in frontend/src/components/TextHighlighter.tsx
- [x] T042 [P] [US1] Create ChatInterface component (auth-gated) in frontend/src/components/ChatInterface.tsx
- [x] T043 [US1] Implement chat API service in frontend/src/services/chat.ts
- [x] T044 [US1] Integrate highlighted text with chat interface in frontend/src/components/BookPageWithChat.tsx
- [x] T045 [US1] Verify response time <5 seconds for highlighted Q&A

**Checkpoint**: User Story 1 (MVP) should be fully functional and independently testable

---

## Phase 4: User Story 2 - Chapter-Level Questions (Priority: P2)

**Goal**: Logged-in user asks question without highlighting; router determines chapter context and provides book-grounded answer

**Independent Test**: Log in, navigate to chapter, ask question without highlighting, verify response is grounded in chapter content

**Success Criteria**: SC-002, FR-003

### Implementation for User Story 2

- [ ] T046 [US2] Extend RAG Agent for chapter-level retrieval in backend/src/agents/rag.py
- [ ] T047 [US2] Implement chapter context detection in router in backend/src/router/intent_router.py
- [ ] T048 [US2] Add chapter_id parameter handling to /api/v1/chat in backend/src/api/chat.py
- [ ] T049 [US2] Implement chapter-level QA flow in Orchestrator in backend/src/agents/orchestrator.py
- [ ] T050 [P] [US2] Create BookViewer component in frontend/src/components/BookViewer.tsx
- [ ] T051 [P] [US2] Create ChapterPage with context tracking in frontend/src/pages/ChapterPage.tsx
- [ ] T052 [US2] Integrate current chapter context with chat interface in frontend/src/components/ChatInterface.tsx

**Checkpoint**: User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Chapter Summaries (Priority: P3)

**Goal**: Logged-in user requests chapter summary; system generates summary using only book content

**Independent Test**: Log in, request "Summarize this chapter", verify output uses only book content and terminology

**Success Criteria**: SC-005, FR-006

### Implementation for User Story 3

- [ ] T053 [US3] Create ChapterSummary schema in backend/src/schemas/summary.py
- [ ] T054 [US3] Implement GET /api/v1/chapters endpoint in backend/src/api/chapters.py
- [ ] T055 [US3] Implement GET /api/v1/chapters/{id}/summary endpoint in backend/src/api/chapters.py
- [ ] T056 [US3] Add SUMMARY intent handling to Tutor Agent in backend/src/agents/tutor.py
- [ ] T057 [US3] Implement chapter summary generation service in backend/src/services/summary_service.py
- [ ] T058 [P] [US3] Add summary request UI to ChapterPage in frontend/src/pages/ChapterPage.tsx

**Checkpoint**: User Stories 1, 2, AND 3 should all work independently

---

## Phase 6: User Story 4 - Term Definitions (Priority: P4)

**Goal**: Logged-in user asks for term definition; system provides book's definition only

**Independent Test**: Log in, ask "What is [term]?", verify definition comes from book

**Success Criteria**: FR-007

### Implementation for User Story 4

- [ ] T059 [US4] Implement term_definition skill in backend/src/skills/term_definition.py
- [ ] T060 [US4] Create TermDefinition schema in backend/src/schemas/term.py
- [ ] T061 [US4] Implement GET /api/v1/terms/{term} endpoint in backend/src/api/terms.py
- [ ] T062 [US4] Add DEFINITION intent handling in Orchestrator in backend/src/agents/orchestrator.py
- [ ] T063 [US4] Implement term lookup service (book-only) in backend/src/services/term_service.py
- [ ] T064 [US4] Add 404 response for terms not in book in backend/src/api/terms.py

**Checkpoint**: User Stories 1-4 should all work independently

---

## Phase 7: User Story 5 - Adaptive Explanations (Priority: P5)

**Goal**: System adapts explanation depth based on user's learning level preference

**Independent Test**: Set preference to "beginner", ask question, change to "advanced", ask same question, compare response depth

**Success Criteria**: FR-008

### Implementation for User Story 5

- [ ] T065 [US5] Create UserPreferences model in backend/src/models/user_preferences.py
- [ ] T066 [US5] Implement preference_personalization skill in backend/src/skills/preference_personalization.py
- [ ] T067 [US5] Implement beginner_vs_advanced adaptation in backend/src/skills/teaching_tone.py
- [ ] T068 [US5] Add learning_depth parameter to Tutor Agent in backend/src/agents/tutor.py
- [ ] T069 [US5] Create preference loading in chat flow in backend/src/api/chat.py
- [ ] T070 [P] [US5] Add learning depth toggle to ChatInterface in frontend/src/components/ChatInterface.tsx

**Checkpoint**: User Stories 1-5 should all work independently

---

## Phase 8: User Story 6 - User Preference Persistence (Priority: P6)

**Goal**: User preferences persist across sessions; preferences are strictly user-scoped

**Independent Test**: Set preference, log out, log back in, verify preference is retained

**Success Criteria**: SC-006, FR-009, FR-010, Constitution XI

### Implementation for User Story 6

- [ ] T071 [US6] Create UserPreferences schema in backend/src/schemas/preferences.py
- [ ] T072 [US6] Implement GET /api/v1/preferences endpoint in backend/src/api/preferences.py
- [ ] T073 [US6] Implement PUT /api/v1/preferences endpoint in backend/src/api/preferences.py
- [ ] T074 [US6] Implement user-scoped preference storage service in backend/src/services/preference_service.py
- [ ] T075 [US6] Enforce user-scoped isolation (no cross-user access) in backend/src/services/preference_service.py
- [ ] T076 [US6] Block factual memory persistence (preferences only) in backend/src/services/preference_service.py
- [ ] T077 [P] [US6] Create Settings component for preference management in frontend/src/components/Settings.tsx
- [ ] T078 [US6] Integrate preferences with frontend auth context in frontend/src/services/auth.ts

**Checkpoint**: All user stories should now be independently functional

---

## Phase 9: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

### 9.1 Out-of-Scope Refusal Handling

- [ ] T079 Implement out_of_scope_refusal skill in backend/src/skills/out_of_scope_refusal.py
- [ ] T080 Add OUT_OF_SCOPE intent handling to Orchestrator in backend/src/agents/orchestrator.py
- [ ] T081 Create refusal message patterns per cli_prototype.md in backend/src/skills/refusal_handling.py

### 9.2 Response Metadata

- [ ] T082 Add intent classification to all chat responses in backend/src/api/chat.py
- [ ] T083 Include context_type and confidence in response metadata in backend/src/schemas/chat.py
- [ ] T084 Add agent_used field to response metadata in backend/src/schemas/chat.py

### 9.3 Frontend Polish

- [ ] T085 [P] Display authentication status in UI in frontend/src/components/AuthStatus.tsx
- [ ] T086 [P] Show selected text indicator in chat interface in frontend/src/components/ChatInterface.tsx
- [ ] T087 Add loading states and error handling to chat in frontend/src/components/ChatInterface.tsx

### 9.4 Validation

- [ ] T088 Run quickstart.md validation scenarios (all 10 scenarios)
- [ ] T089 Verify all prototype scenarios (1-5) work in implemented system
- [ ] T090 Confirm constitutional compliance (all 18 principles)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phases 3-8)**: All depend on Foundational phase completion
  - User stories can proceed sequentially in priority order (P1 → P2 → ... → P6)
  - Within each story, tasks follow internal dependencies
- **Polish (Phase 9)**: Depends on at least User Story 1 (MVP) being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - MVP, no dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational - integrates with US1 RAG Agent but independently testable
- **User Story 3 (P3)**: Can start after Foundational - uses shared Tutor Agent but independently testable
- **User Story 4 (P4)**: Can start after Foundational - independent term lookup flow
- **User Story 5 (P5)**: Can start after Foundational - extends teaching_tone skill
- **User Story 6 (P6)**: Can start after Foundational - independent preference storage

### Parallel Opportunities

Setup phase:
- T002, T003, T004 can run in parallel

Foundational phase:
- T010, T011 (auth services) can run in parallel
- T022, T023, T024 (content models) can run in parallel
- T027, T028, T029, T030 (skills) can run in parallel

Within user stories:
- Frontend and backend tasks marked [P] within same story can run in parallel

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1 (Highlighted Text Q&A)
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Run quickstart.md Scenario 2, 3 to verify MVP
6. Demo-ready with core differentiating feature

### Incremental Delivery

1. Setup + Foundational → Foundation ready
2. User Story 1 → Test independently → Demo (MVP!)
3. User Story 2 → Test independently → Demo
4. User Story 3 → Test independently → Demo
5. User Story 4-6 → Test independently → Demo
6. Polish → Full validation → Final demo

### Critical Path

```
Setup → Foundational → US1 (MVP) → US2 → US3 → US4 → US5 → US6 → Polish
         (blocking)     (demo)
```

---

## Task Summary

| Phase | Task Count | Parallel Tasks |
|-------|------------|----------------|
| Phase 1: Setup | 7 | 4 |
| Phase 2: Foundational | 26 | 11 |
| Phase 3: US1 (P1) MVP | 12 | 3 |
| Phase 4: US2 (P2) | 7 | 2 |
| Phase 5: US3 (P3) | 6 | 1 |
| Phase 6: US4 (P4) | 6 | 0 |
| Phase 7: US5 (P5) | 6 | 1 |
| Phase 8: US6 (P6) | 8 | 1 |
| Phase 9: Polish | 12 | 2 |
| **Total** | **90** | **25** |

### Independent Test Criteria Per Story

| Story | Test Criteria |
|-------|---------------|
| US1 | Log in, highlight text, ask question, verify response constrained to selection |
| US2 | Log in, navigate to chapter, ask without highlight, verify chapter-grounded response |
| US3 | Log in, request summary, verify book-only content and terminology |
| US4 | Log in, ask "What is [term]?", verify book definition or proper 404 |
| US5 | Set beginner/advanced preference, compare response depth |
| US6 | Set preference, logout/login, verify persistence and isolation |

### Suggested MVP Scope

**User Story 1 (P1)** is the recommended MVP:
- Demonstrates core differentiating feature (highlighted-text Q&A)
- Validates book-only constraint
- Shows authentication requirement
- Proves highlighted-context precedence
- Achievable within hackathon timeline

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story is independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- All responses must comply with Constitution (18 principles)
- Prototype (cli_prototype.md) validates expected behavior for all scenarios
