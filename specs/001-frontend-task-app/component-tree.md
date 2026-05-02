# Component Tree: Frontend Task Application

**Feature**: Frontend Task Application
**Branch**: `001-frontend-task-app`
**Date**: 2026-04-01

---

## Component Hierarchy

```
App Root
├── RootLayout (app/layout.tsx) [Server]
│   ├── GlobalProviders (Client)
│   │   └── AuthProvider (from Spec 2)
│   ├── GlobalStyles (globals.css)
│   └── [routes]
│
├── LandingPage (app/page.tsx) [Server]
│   └── RedirectLogic → /login or /tasks based on session
│
├── LoginPage (app/login/page.tsx) [Server]
│   ├── AuthLayout
│   │   └── LoginForm (Client)
│   │       ├── Input (email)
│   │       ├── Input (password)
│   │       ├── Button (submit)
│   │       ├── ErrorMessage (validation)
│   │       └── Link (→ /signup)
│   └── Server: Check session, redirect if authenticated
│
├── SignupPage (app/signup/page.tsx) [Server]
│   ├── AuthLayout
│   │   └── SignupForm (Client)
│   │       ├── Input (email)
│   │       ├── Input (password)
│   │       ├── Input (confirm password)
│   │       ├── Button (submit)
│   │       ├── ErrorMessage (validation)
│   │       └── Link (→ /login)
│   └── Server: Check session, redirect if authenticated
│
└── TasksPage (app/tasks/page.tsx) [Server + Client]
    ├── TasksLayout (app/tasks/layout.tsx) [Server]
    │   ├── Session Check (redirect to /login if unauthenticated)
    │   └── ProtectedLayout
    │       ├── Header
    │       │   ├── UserGreeting (shows user email)
    │       │   └── SignOutButton (Client)
    │       └── [page content]
    │
    └── TasksPageContent
        ├── PageHeader [Server]
        │   ├── Title ("My Tasks")
        │   └── CreateTaskButton (Client) → opens modal
        │
        ├── TaskList (Client)
        │   └── TaskItem[] (Client)
        │       ├── TaskCheckbox (Client)
        │       │   ├── Checkbox input
        │       │   └── Loading spinner (during toggle)
        │       ├── TaskContent
        │       │   ├── TaskTitle
        │       │   └── TaskDescription (truncated if long)
        │       └── TaskActions (Client)
        │           ├── EditButton → opens EditModal
        │           └── DeleteButton → opens DeleteConfirm
        │
        ├── EmptyState (Client)
        │   ├── Message ("No tasks yet")
        │   └── CreateFirstTaskButton
        │
        ├── CreateTaskModal (Client)
        │   ├── Modal overlay
        │   ├── TaskForm
        │   │   ├── Input (title, required)
        │   │   ├── Textarea (description, optional)
        │   │   ├── CharacterCount (title: 0/200)
        │   │   ├── Button (create)
        │   │   └── Button (cancel)
        │   └── Validation errors
        │
        ├── EditTaskModal (Client)
        │   ├── Modal overlay
        │   ├── TaskForm (pre-filled)
        │   │   ├── Input (title)
        │   │   ├── Textarea (description)
        │   │   ├── CharacterCount
        │   │   ├── Button (save)
        │   │   └── Button (cancel)
        │   └── Validation errors
        │
        └── DeleteConfirm (Client)
            ├── ConfirmDialog
            │   ├── Message ("Are you sure?")
            │   ├── Warning ("This cannot be undone")
            │   ├── Button (delete, destructive)
            │   └── Button (cancel)
            └── Loading state (during deletion)
```

---

## Component Specifications

### Layout Components

#### RootLayout
**Type**: Server Component
**Path**: `app/layout.tsx`
**Responsibilities**:
- Define HTML structure, lang attribute
- Import and apply global CSS (globals.css)
- Wrap with GlobalProviders for client-side context
- Define metadata (title, description, icons)

**Children**: GlobalProviders, all routes

---

#### GlobalProviders
**Type**: Client Component
**Path**: `components/providers/global-providers.tsx`
**Responsibilities**:
- Wrap app with AuthProvider (from Spec 2)
- Provide session context to all components
- Handle auth state changes (redirects, updates)

**Imports**: `authClient`, `useSession` from Spec 2

---

#### TasksLayout
**Type**: Server Component
**Path**: `app/tasks/layout.tsx`
**Responsibilities**:
- Protect route (check session, redirect to /login if null)
- Provide protected layout structure (header + content)
- Render loading.tsx during session check
- Render error.tsx on authentication errors

**Children**: Header, page content

---

### Page Components

#### LandingPage
**Type**: Server Component
**Path**: `app/page.tsx`
**Responsibilities**:
- Check session status
- Redirect to /tasks if authenticated
- Redirect to /login if unauthenticated
- Optional: Show landing content during redirect

**Imports**: `getSession` from Spec 2

---

#### LoginPage
**Type**: Server Component (wraps Client LoginForm)
**Path**: `app/login/page.tsx`
**Responsibilities**:
- Check session (redirect to /tasks if authenticated)
- Render LoginForm client component
- Handle server-side errors (e.g., expired session)

**Children**: LoginForm

---

#### SignupPage
**Type**: Server Component (wraps Client SignupForm)
**Path**: `app/signup/page.tsx`
**Responsibilities**:
- Check session (redirect to /tasks if authenticated)
- Render SignupForm client component
- Handle server-side errors

**Children**: SignupForm

---

#### TasksPage
**Type**: Server Component (orchestrates Client components)
**Path**: `app/tasks/page.tsx`
**Responsibilities**:
- Fetch initial tasks data (via api-client from Spec 2)
- Pass tasks to TaskList client component
- Handle server-side errors (401 → redirect, 500 → error page)
- Render loading.tsx during data fetch

**Children**: PageHeader, TaskList, EmptyState, modals

**Imports**: `apiClient.getTasks()` from Spec 2

---

### Form Components

#### LoginForm
**Type**: Client Component
**Path**: `components/auth/login-form.tsx`
**Responsibilities**:
- Collect email and password
- Client-side validation (email format, password length)
- Call `authClient.signIn()` from Spec 2
- Display validation errors and authentication errors
- Redirect to /tasks on success

**State**: email, password, errors, isSubmitting
**Imports**: `authClient` from Spec 2

---

#### SignupForm
**Type**: Client Component
**Path**: `components/auth/signup-form.tsx`
**Responsibilities**:
- Collect email, password, confirm password
- Client-side validation (email format, password match, min length)
- Call `authClient.signUp()` from Spec 2
- Display validation errors and registration errors
- Redirect to /tasks on success

**State**: email, password, confirmPassword, errors, isSubmitting
**Imports**: `authClient` from Spec 2

---

#### TaskForm
**Type**: Client Component
**Path**: `components/tasks/task-form.tsx`
**Responsibilities**:
- Collect title (required) and description (optional)
- Client-side validation (title non-empty, character limits)
- Character count display (title: x/200, description: x/2000)
- Support create mode (empty initial state) and edit mode (pre-filled)
- Emit submit event with form data (parent handles API call)

**Props**: 
- `initialData?: { title: string; description?: string }`
- `onSubmit: (data: TaskData) => Promise<void>`
- `isSubmitting: boolean`
- `mode: 'create' | 'edit'`

**State**: title, description, errors

---

### Task Display Components

#### TaskList
**Type**: Client Component
**Path**: `components/tasks/task-list.tsx`
**Responsibilities**:
- Render list of TaskItem components
- Handle empty state (show EmptyState component)
- Manage optimistic updates for all operations
- Provide callbacks for toggle, edit, delete

**Props**:
- `tasks: Task[]`
- `onToggle: (id: string, status: boolean) => Promise<void>`
- `onEdit: (task: Task) => void`
- `onDelete: (task: Task) => void`

**State**: pendingTaskIds (for loading states)

---

#### TaskItem
**Type**: Client Component
**Path**: `components/tasks/task-item.tsx`
**Responsibilities**:
- Display task title, description, completion status
- Render TaskCheckbox for toggle
- Render TaskActions for edit/delete
- Apply visual styling based on completion status
- Show loading state during pending operations

**Props**:
- `task: Task`
- `isPending: boolean`
- `onToggle: (id: string, status: boolean) => Promise<void>`
- `onEdit: () => void`
- `onDelete: () => void`

**Children**: TaskCheckbox, TaskContent, TaskActions

---

#### TaskCheckbox
**Type**: Client Component
**Path**: `components/tasks/task-checkbox.tsx`
**Responsibilities**:
- Render checkbox input (checked/unchecked)
- Show loading spinner during toggle
- Disable during pending operation
- Call onToggle callback on change
- Provide accessible label

**Props**:
- `completed: boolean`
- `isPending: boolean`
- `onToggle: () => Promise<void>`

**State**: localPending (for immediate feedback)

---

#### TaskActions
**Type**: Client Component
**Path**: `components/tasks/task-actions.tsx`
**Responsibilities**:
- Render edit button (opens EditModal)
- Render delete button (opens DeleteConfirm)
- Provide accessible labels
- Disable during pending operations

**Props**:
- `isPending: boolean`
- `onEdit: () => void`
- `onDelete: () => void`

**Children**: Button (edit), Button (delete)

---

### Modal Components

#### CreateTaskModal
**Type**: Client Component
**Path**: `components/tasks/create-task-modal.tsx`
**Responsibilities**:
- Render modal overlay and content
- Wrap TaskForm in create mode
- Handle form submission (call apiClient.createTask)
- Optimistic add to task list
- Close on success or cancel
- Display errors

**Props**:
- `isOpen: boolean`
- `onClose: () => void`
- `onTaskCreated: (task: Task) => void`

**Imports**: `apiClient.createTask()` from Spec 2

---

#### EditTaskModal
**Type**: Client Component
**Path**: `components/tasks/edit-task-modal.tsx`
**Responsibilities**:
- Render modal overlay and content
- Wrap TaskForm in edit mode with pre-filled data
- Handle form submission (call apiClient.updateTask)
- Optimistic update to task list
- Close on success or cancel
- Display errors

**Props**:
- `isOpen: boolean`
- `task: Task | null`
- `onClose: () => void`
- `onTaskUpdated: (task: Task) => void`

**Imports**: `apiClient.updateTask()` from Spec 2

---

#### DeleteConfirm
**Type**: Client Component
**Path**: `components/tasks/delete-confirm.tsx`
**Responsibilities**:
- Render confirmation dialog
- Display warning message
- Handle confirmation (call apiClient.deleteTask)
- Optimistic remove from task list
- Close on success or cancel
- Display errors

**Props**:
- `isOpen: boolean`
- `task: Task | null`
- `onClose: () => void`
- `onTaskDeleted: (id: string) => void`

**Imports**: `apiClient.deleteTask()` from Spec 2

---

### UI Primitive Components

#### Button
**Type**: Client Component
**Path**: `components/ui/button.tsx`
**Responsibilities**:
- Render clickable button with variants (primary, secondary, destructive)
- Support disabled state
- Support loading state (spinner)
- Apply Tailwind styles for responsive sizing

**Props**:
- `variant?: 'primary' | 'secondary' | 'destructive'`
- `disabled?: boolean`
- `isLoading?: boolean`
- `onClick?: () => void`
- `type?: 'button' | 'submit'`
- `children: ReactNode`

---

#### Input
**Type**: Client Component
**Path**: `components/ui/input.tsx`
**Responsibilities**:
- Render text/email/password input
- Support error state (red border, error message)
- Apply Tailwind styles for responsive sizing
- Forward ref for focus management

**Props**:
- `type?: 'text' | 'email' | 'password'`
- `value: string`
- `onChange: (e: ChangeEvent) => void`
- `error?: string`
- `placeholder?: string`
- `disabled?: boolean`

---

#### Spinner
**Type**: Client Component
**Path**: `components/ui/spinner.tsx`
**Responsibilities**:
- Render animated loading spinner
- Support size variants (sm, md, lg)
- Apply Tailwind animation

**Props**:
- `size?: 'sm' | 'md' | 'lg'`
- `className?: string`

---

#### ErrorMessage
**Type**: Client Component
**Path**: `components/ui/error-message.tsx`
**Responsibilities**:
- Display error message with consistent styling
- Support dismiss action (optional)
- Apply accessible error role

**Props**:
- `message: string`
- `onDismiss?: () => void`
- `className?: string`

---

#### Modal
**Type**: Client Component
**Path**: `components/ui/modal.tsx`
**Responsibilities**:
- Render modal overlay (backdrop)
- Render modal content (centered)
- Handle close on backdrop click
- Handle ESC key to close
- Trap focus within modal
- Apply animation (fade in/out)

**Props**:
- `isOpen: boolean`
- `onClose: () => void`
- `title?: string`
- `children: ReactNode`

---

### Utility Components

#### EmptyState
**Type**: Client Component
**Path**: `components/tasks/empty-state.tsx`
**Responsibilities**:
- Display "no tasks" message
- Render "create first task" call-to-action
- Apply friendly illustration or icon (optional)

**Props**:
- `onCreateTask: () => void`

---

#### CharacterCount
**Type**: Client Component
**Path**: `components/ui/character-count.tsx`
**Responsibilities**:
- Display current character count vs max
- Change color when approaching limit (e.g., 90%)
- Apply accessible aria-live for screen readers

**Props**:
- `current: number`
- `max: number`

---

## Component Decision Summary

| Component | Type | Rationale |
|-----------|------|-----------|
| Layouts | Server | Static structure, metadata, session checks |
| Pages | Server | Initial data fetch, SEO, route protection |
| Forms | Client | User input, validation, state management |
| TaskItem | Client | Interactivity (toggle, edit, delete) |
| Modals | Client | State management, animations, focus trap |
| UI Primitives | Client | Reusability, consistent styling |
| Hooks | Client | State logic, API integration |

---

## File Structure Summary

```
frontend/src/
├── app/
│   ├── layout.tsx
│   ├── page.tsx
│   ├── globals.css
│   ├── login/
│   │   └── page.tsx
│   ├── signup/
│   │   └── page.tsx
│   └── tasks/
│       ├── layout.tsx
│       └── page.tsx
├── components/
│   ├── ui/
│   │   ├── button.tsx
│   │   ├── input.tsx
│   │   ├── spinner.tsx
│   │   ├── error-message.tsx
│   │   ├── modal.tsx
│   │   └── character-count.tsx
│   ├── auth/
│   │   ├── login-form.tsx
│   │   └── signup-form.tsx
│   └── tasks/
│       ├── task-list.tsx
│       ├── task-item.tsx
│       ├── task-checkbox.tsx
│       ├── task-actions.tsx
│       ├── task-form.tsx
│       ├── create-task-modal.tsx
│       ├── edit-task-modal.tsx
│       ├── delete-confirm.tsx
│       └── empty-state.tsx
├── hooks/
│   ├── use-tasks.ts
│   └── use-session.ts
├── lib/
│   ├── auth-client.ts (from Spec 2)
│   ├── api-client.ts (from Spec 2)
│   └── utils.ts
├── middleware.ts
└── types/
    └── task.ts
```

**Total Components**: ~20 (excluding layouts and pages)
**Client Components**: ~16 (all interactive)
**Server Components**: ~6 (layouts, pages)
