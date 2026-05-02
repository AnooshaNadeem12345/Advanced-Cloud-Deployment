# Tasks: Frontend Task Application

**Input**: Design documents from `/specs/001-frontend-task-app/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, component-tree.md, quickstart.md

**Tests**: Tests are OPTIONAL for this feature. This task list focuses on implementation tasks only.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3, US4)
- Include exact file paths in descriptions

## Path Conventions

Single frontend project structure:
- `frontend/src/app/` - Next.js App Router pages
- `frontend/src/components/` - React components
- `frontend/src/hooks/` - Custom React hooks
- `frontend/src/lib/` - Client libraries (from Spec 2)
- `frontend/src/types/` - TypeScript types
- `frontend/src/middleware.ts` - Route protection

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [X] T001 [P] Create frontend project structure: `frontend/` directory with `package.json`, `tsconfig.json`, `next.config.js`
- [X] T002 [P] Install dependencies: Next.js 16+, React 19+, TypeScript 5.x, Tailwind CSS 3.x, Better Auth client
- [X] T003 [P] Configure Tailwind CSS: `tailwind.config.js` with mobile-first breakpoints (sm: 640px, md: 768px, lg: 1024px)
- [X] T004 [P] Setup ESLint and Prettier: `.eslintrc.json`, `.prettierrc` with TypeScript strict mode rules
- [X] T005 Create `.env.example` with required variables: `BETTER_AUTH_SECRET`, `BETTER_AUTH_URL`, `API_BASE_URL`, `NEXT_PUBLIC_APP_NAME`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T006 [P] Create TypeScript types: `frontend/src/types/task.ts` with Task, UserSession, TaskData interfaces
- [X] T007 [P] Setup Spec 2 clients: Verify/create `frontend/src/lib/auth-client.ts` and `frontend/src/lib/api-client.ts` (from Spec 2)
- [X] T008 [P] Create global styles: `frontend/src/app/globals.css` with Tailwind directives and base styles
- [X] T009 Create RootLayout: `frontend/src/app/layout.tsx` with GlobalProviders wrapper and metadata
- [X] T010 Create GlobalProviders: `frontend/src/components/providers/global-providers.tsx` with AuthProvider from Spec 2
- [X] T011 Create middleware: `frontend/src/middleware.ts` for route protection (redirect unauthenticated users from /tasks to /login)

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - User Authentication (Priority: P1) 🎯 MVP

**Goal**: Implement login, signup, and authentication flows with session management

**Independent Test**: A user can navigate to /login, enter credentials, authenticate, get redirected to /tasks, and sign out successfully

### Implementation for User Story 1

- [X] T012 [P] [US1] Create Input component: `frontend/src/components/ui/input.tsx` with text/email/password types, error state support
- [X] T013 [P] [US1] Create Button component: `frontend/src/components/ui/button.tsx` with primary/secondary/destructive variants, loading state
- [X] T014 [P] [US1] Create ErrorMessage component: `frontend/src/components/ui/error-message.tsx` with dismiss action
- [X] T015 [US1] Create Spinner component: `frontend/src/components/ui/spinner.tsx` with size variants (sm, md, lg)
- [X] T016 [US1] Create LoginForm: `frontend/src/components/auth/login-form.tsx` with email/password inputs, validation, signIn() call
- [X] T017 [US1] Create SignupForm: `frontend/src/components/auth/signup-form.tsx` with email/password/confirmPassword, validation, signUp() call
- [X] T018 [US1] Create LoginPage: `frontend/src/app/login/page.tsx` (Server Component wrapping LoginForm, session check redirect)
- [X] T019 [US1] Create SignupPage: `frontend/src/app/signup/page.tsx` (Server Component wrapping SignupForm, session check redirect)
- [X] T020 [US1] Create landing page: `frontend/src/app/page.tsx` with session check and redirect logic to /login or /tasks
- [X] T021 [US1] Add SignOutButton: `frontend/src/components/auth/signout-button.tsx` with signOut() call and redirect to /login

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently - users can login, signup, and logout

---

## Phase 4: User Story 2 - View and Manage Tasks (Priority: P2) 🎯 MVP

**Goal**: Implement task list display and CRUD operations (create, read, update, delete)

**Independent Test**: An authenticated user can view their task list, create tasks, edit task details, and delete tasks with confirmation

### Implementation for User Story 2

- [X] T022 [P] [US2] Create Modal component: `frontend/src/components/ui/modal.tsx` with overlay, backdrop click close, ESC key, focus trap
- [X] T023 [P] [US2] Create CharacterCount component: `frontend/src/components/ui/character-count.tsx` with color change at 90% limit
- [X] T024 [P] [US2] Create Task type: Extend `frontend/src/types/task.ts` with complete Task interface (id, user_id, title, description, completed, timestamps)
- [X] T025 [US2] Create TaskForm: `frontend/src/components/tasks/task-form.tsx` with title/description inputs, validation, character counts, create/edit modes
- [X] T026 [US2] Create TasksLayout: `frontend/src/app/tasks/layout.tsx` with session check, Header, UserGreeting, SignOutButton
- [X] T027 [US2] Create Header component: `frontend/src/components/layout/header.tsx` with user greeting and signout
- [X] T028 [US2] Create TasksPage: `frontend/src/app/tasks/page.tsx` with server-side task fetching via apiClient.getTasks()
- [X] T029 [US2] Create EmptyState: `frontend/src/components/tasks/empty-state.tsx` with "no tasks" message and create first task CTA
- [X] T030 [US2] Create TaskList: `frontend/src/components/tasks/task-list.tsx` with empty state handling and task rendering
- [X] T031 [US2] Create TaskItem: `frontend/src/components/tasks/task-item.tsx` displaying title, description, completion status, action buttons
- [X] T032 [US2] Create TaskActions: `frontend/src/components/tasks/task-actions.tsx` with Edit and Delete buttons
- [X] T033 [US2] Create CreateTaskModal: `frontend/src/components/tasks/create-task-modal.tsx` with TaskForm, apiClient.createTask(), optimistic add
- [X] T034 [US2] Create EditTaskModal: `frontend/src/components/tasks/edit-task-modal.tsx` with pre-filled TaskForm, apiClient.updateTask(), optimistic update
- [X] T035 [US2] Create DeleteConfirm: `frontend/src/components/tasks/delete-confirm.tsx` with confirmation dialog, apiClient.deleteTask(), optimistic remove

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently - full task CRUD with authentication

---

## Phase 5: User Story 3 - Toggle Task Completion (Priority: P3)

**Goal**: Implement task completion toggle with visual feedback and optimistic updates

**Independent Test**: A user can toggle any task's completion status with immediate visual feedback that persists across page reloads

### Implementation for User Story 3

- [X] T036 [P] [US3] Create TaskCheckbox: `frontend/src/components/tasks/task-checkbox.tsx` with checkbox input, loading spinner, disabled state during toggle
- [X] T037 [US3] Implement optimistic toggle in TaskList: Update `frontend/src/components/tasks/task-list.tsx` with toggleTask() function and rollback on failure
- [X] T038 [US3] Add completion styling: Update `frontend/src/components/tasks/task-item.tsx` with strikethrough for completed tasks, visual distinction
- [X] T039 [US3] Integrate TaskCheckbox into TaskItem: Connect checkbox to optimistic toggle logic

**Checkpoint**: All user stories should now be independently functional - authentication, CRUD, and completion toggle working

---

## Phase 6: User Story 4 - Responsive and Accessible Experience (Priority: P4)

**Goal**: Apply responsive design, loading states, and error handling across all components

**Independent Test**: Application renders correctly on mobile (320px), tablet (768px), and desktop (1024px+) with loading indicators on all async operations

### Implementation for User Story 4

- [X] T040 [P] [US4] Apply mobile-first responsive styles to LoginForm and SignupForm: `frontend/src/components/auth/login-form.tsx`, `signup-form.tsx` with touch-friendly controls (min-h-[44px])
- [X] T041 [P] [US4] Apply responsive grid to TaskList: Update `frontend/src/components/tasks/task-list.tsx` with grid-cols-1 md:grid-cols-2 lg:grid-cols-3
- [X] T042 [P] [US4] Add responsive text sizing: Update all page headers with text-xl sm:text-2xl md:text-3xl lg:text-4xl
- [X] T043 [US4] Add loading state to LoginForm: Show Spinner on submit button during signIn() call
- [X] T044 [US4] Add loading state to SignupForm: Show Spinner on submit button during signUp() call
- [X] T045 [US4] Add loading state to CreateTaskModal: Show Spinner on create button during apiClient.createTask()
- [X] T046 [US4] Add loading state to EditTaskModal: Show Spinner on save button during apiClient.updateTask()
- [X] T047 [US4] Add loading state to DeleteConfirm: Show Spinner on delete button during apiClient.deleteTask()
- [X] T048 [US4] Add loading state to TaskCheckbox: Show mini spinner during toggle operation
- [X] T049 [US4] Implement error handling in LoginForm: Display error messages for invalid credentials, network errors
- [X] T050 [US4] Implement error handling in SignupForm: Display error messages for registration failures, network errors
- [X] T051 [US4] Implement error handling in Task operations: Display error toasts/messages for create/update/delete failures
- [X] T052 [US4] Add loading.tsx to /tasks route: `frontend/src/app/tasks/loading.tsx` with skeleton loader
- [X] T053 [US4] Add error.tsx to /tasks route: `frontend/src/app/tasks/error.tsx` with retry action
- [X] T054 [US4] Test responsive breakpoints: Verify all pages render correctly at 320px, 768px, 1024px, 1920px viewports

**Checkpoint**: Full application with responsive design, loading states, and error handling complete

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [X] T055 [P] Create useSession hook wrapper: `frontend/src/hooks/use-session.ts` re-exporting from Spec 2 for consistency
- [X] T056 [P] Create useTasks hook: `frontend/src/hooks/use-tasks.ts` with optimistic update logic, pending state management
- [X] T057 [P] Add utility functions: `frontend/src/lib/utils.ts` with common helpers (classNames, date formatting, etc.)
- [X] T058 [P] Update documentation: README.md with setup instructions, link to quickstart.md
- [X] T059 Code cleanup: Remove unused imports, fix TypeScript strict mode violations, ensure no `any` types
- [ ] T060 [P] Run quickstart.md validation: Follow setup instructions, verify all scripts work (dev, build, test)
- [X] T061 Performance optimization: Review bundle size, ensure tree-shaking, optimize images/assets if added
- [X] T062 Accessibility review: Add aria-labels, ensure keyboard navigation, test with screen reader

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3 → P4)
- **Polish (Phase 7)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - Independent of US1 but builds on foundation
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - Depends on TaskItem from US2
- **User Story 4 (P4)**: Can start after Foundational (Phase 2) - Enhances all stories but can be done last

### Within Each User Story

- Models/types before components
- UI primitives (Button, Input) before complex forms
- Forms before pages
- Core implementation before polish
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel (T001-T005)
- All Foundational tasks marked [P] can run in parallel (T006-T011)
- Once Foundational phase completes, all user stories can start in parallel (if team capacity allows)
- Within User Story 1: T012, T013, T014, T015 can run in parallel (UI primitives)
- Within User Story 2: T022, T023, T024 can run in parallel (UI primitives and types)
- Within User Story 3: T036 can run in parallel with T037
- Within User Story 4: T040, T041, T042 can run in parallel (responsive styling)

---

## Parallel Example: User Story 1

```bash
# Launch all UI primitive components for User Story 1 together:
Task: "Create Input component: frontend/src/components/ui/input.tsx"
Task: "Create Button component: frontend/src/components/ui/button.tsx"
Task: "Create ErrorMessage component: frontend/src/components/ui/error-message.tsx"
Task: "Create Spinner component: frontend/src/components/ui/spinner.tsx"

# These can all be implemented in parallel - different files, no dependencies
```

---

## Parallel Example: User Story 2

```bash
# Launch parallel tasks for UI primitives and types:
Task: "Create Modal component: frontend/src/components/ui/modal.tsx"
Task: "Create CharacterCount component: frontend/src/components/ui/character-count.tsx"
Task: "Extend Task type: frontend/src/types/task.ts"

# Once primitives complete, launch form and layout tasks:
Task: "Create TaskForm: frontend/src/components/tasks/task-form.tsx"
Task: "Create TasksLayout: frontend/src/app/tasks/layout.tsx"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T005)
2. Complete Phase 2: Foundational (T006-T011)
3. Complete Phase 3: User Story 1 (T012-T021)
4. **STOP and VALIDATE**: Test login, signup, logout flows independently
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP: Authentication!)
3. Add User Story 2 → Test independently → Deploy/Demo (MVP+: Full CRUD!)
4. Add User Story 3 → Test independently → Deploy/Demo (Completion tracking!)
5. Add User Story 4 → Test independently → Deploy/Demo (Polish!)
6. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (T012-T021)
   - Developer B: User Story 2 (T022-T035)
   - Developer C: User Story 3 (T036-T039) + User Story 4 (T040-T054)
3. Stories complete and integrate independently
4. Team reconvenes for Phase 7: Polish

### MVP Scope (Minimum)

For a minimal viable product, implement:

- **Phase 1**: Setup (T001-T005) - 5 tasks
- **Phase 2**: Foundational (T006-T011) - 6 tasks
- **Phase 3**: User Story 1 (T012-T021) - 10 tasks
- **Phase 4**: User Story 2 (T022-T035) - 14 tasks (at minimum: T026, T028, T030, T031, T033)
- **Phase 5**: User Story 3 (T036-T039) - 4 tasks

**Total MVP**: ~39 tasks (can be reduced to ~25 for ultra-lean MVP)

### Full Implementation

**Total Tasks**: 62 tasks across 7 phases
- Setup: 5 tasks
- Foundational: 6 tasks
- User Story 1: 10 tasks
- User Story 2: 14 tasks
- User Story 3: 4 tasks
- User Story 4: 15 tasks
- Polish: 8 tasks

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
- TypeScript strict mode: No `any` types allowed
- All async operations must have loading states (US4)
- All failures must have user-friendly error messages (US4)
