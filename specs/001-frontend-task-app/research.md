# Research: Frontend Task Application

**Feature**: Frontend Task Application
**Branch**: `001-frontend-task-app`
**Date**: 2026-04-01

---

## Phase 0: Research & Technology Decisions

### 1. Next.js 16 App Router Patterns

**Decision**: Use Next.js 16+ App Router with React Server Components (RSC) as default

**Rationale**:
- App Router is the current standard for Next.js applications (Pages Router deprecated)
- Server Components reduce client-side JavaScript bundle size
- Built-in support for layouts, loading states, and error boundaries
- Middleware support for route protection
- Aligns with spec requirement: "App Router only — no Pages Router"

**Alternatives Considered**:
- Pages Router: Rejected due to deprecation and lack of RSC support
- Next.js 14/15: Rejected; Next.js 16 provides latest optimizations and stable RSC

**Key Patterns**:
```
- Root Layout (app/layout.tsx): Global providers, fonts, metadata
- Route Layouts (app/tasks/layout.tsx): Protected layout with session check
- Loading UI (loading.tsx): Automatic loading states per route
- Error Boundaries (error.tsx): Graceful error handling per route segment
- Server Components: Default for data fetching, SEO-critical pages
- Client Components: Interactive elements (forms, buttons, checkboxes)
```

**Implementation Notes**:
- Use `'use client'` directive only for components requiring interactivity
- Server Components for initial data fetch where possible
- Streaming with React Suspense for progressive loading

---

### 2. Server vs Client Component Decision Rules

**Decision**: Hybrid approach with clear boundaries

**Rationale**:
- Maximize Server Components for performance and SEO
- Use Client Components only for interactivity (forms, clicks, state)
- Clear decision rules prevent architecture drift

**Decision Rules**:

| Use Case | Component Type | Reason |
|----------|---------------|--------|
| Page layouts | Server | Static structure, metadata |
| Data fetching (initial) | Server | Direct DB/API access, reduced bundle |
| Forms (login, signup, task) | Client | User input, state management |
| Buttons, checkboxes | Client | Click handlers, events |
| Loading spinners | Client | Animation, interactivity |
| Error displays | Client | User interaction (retry, dismiss) |
| Modal dialogs | Client | State management, animations |

**Pattern**:
```tsx
// Server Component (default)
export default async function TasksPage() {
  const tasks = await apiClient.getTasks();
  return <TaskList tasks={tasks} />;
}

// Client Component (with 'use client')
'use client';
export function TaskItem({ task, onToggle, onDelete }) {
  const [isPending, setIsPending] = useState(false);
  // ... interactive logic
}
```

---

### 3. Tailwind CSS Responsive Patterns

**Decision**: Mobile-first responsive design with Tailwind breakpoints

**Rationale**:
- Spec requirement: "Responsive layout (mobile + desktop)"
- Tailwind provides utility-first responsive utilities
- Mobile-first approach ensures progressive enhancement
- No external component library dependency (per spec constraint)

**Breakpoint Strategy**:
```
Default (no prefix): Mobile-first base styles (320px+)
sm: 640px  - Small tablets
md: 768px  - Tablets
lg: 1024px - Laptops/Desktops
xl: 1280px - Large screens
2xl: 1536px - Extra large screens
```

**Responsive Patterns**:
```tsx
// Mobile-first grid layout
<div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">

// Responsive text sizing
<h1 className="text-xl sm:text-2xl md:text-3xl lg:text-4xl">

// Mobile menu → desktop navigation
<nav className="flex flex-col md:flex-row gap-2">

// Touch-friendly buttons (mobile) → standard (desktop)
<button className="min-h-[44px] md:min-h-[36px] px-4 py-2">
```

**Component Library Decision**:
- Build custom UI components (Button, Input, Modal, Spinner) with Tailwind
- No external UI library (per spec: "No external UI component libraries unless specified")
- Ensures consistent design system and minimal bundle size

---

### 4. Form Handling Without External Libraries

**Decision**: Native React hook-based form handling with controlled components

**Rationale**:
- Spec constraint: No external UI component libraries
- React Hook Form / Formik add bundle size for simple forms
- Native controlled components sufficient for login/signup/task forms
- Full control over validation logic and error display

**Pattern**:
```tsx
'use client';
export function LoginForm() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [isSubmitting, setIsSubmitting] = useState(false);

  const validate = () => {
    const newErrors: Record<string, string> = {};
    if (!email || !/^\S+@\S+\.\S+$/.test(email)) {
      newErrors.email = 'Valid email required';
    }
    if (!password || password.length < 8) {
      newErrors.password = 'Password must be at least 8 characters';
    }
    return newErrors;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const validationErrors = validate();
    if (Object.keys(validationErrors).length > 0) {
      setErrors(validationErrors);
      return;
    }
    setIsSubmitting(true);
    try {
      await authClient.signIn({ email, password });
      // Redirect handled by auth layer
    } catch (error) {
      setErrors({ submit: 'Invalid email or password' });
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <form onSubmit={handleSubmit}>
      {/* Controlled inputs with error display */}
    </form>
  );
}
```

**Validation Rules**:
- Email: Required, valid format (regex: /^\S+@\S+\.\S+$/)
- Password: Required, minimum 8 characters (aligned with Spec 2)
- Task title: Required, non-empty, max 200 characters (aligned with Spec 1)
- Task description: Optional, max 2000 characters (aligned with Spec 1)

---

### 5. Optimistic UI Updates for Task Toggle

**Decision**: Optimistic UI pattern with rollback on failure

**Rationale**:
- Spec success criterion SC-006: "Task list updates appear instantaneous to users"
- Optimistic UI provides perceived instant feedback
- Rollback ensures data consistency on failure
- Aligns with modern UX expectations

**Pattern**:
```tsx
'use client';
export function useTasks() {
  const [tasks, setTasks] = useState<Task[]>(initialTasks);
  const [pendingIds, setPendingIds] = useState<Set<string>>(new Set());

  const toggleTask = async (taskId: string, currentStatus: boolean) => {
    const newStatus = !currentStatus;
    
    // Optimistic update
    setTasks(prev => prev.map(task => 
      task.id === taskId ? { ...task, completed: newStatus } : task
    ));
    setPendingIds(prev => new Set(prev).add(taskId));

    try {
      await apiClient.updateTask(taskId, { completed: newStatus });
    } catch (error) {
      // Rollback on failure
      setTasks(prev => prev.map(task => 
        task.id === taskId ? { ...task, completed: currentStatus } : task
      ));
      throw error; // Let caller handle error display
    } finally {
      setPendingIds(prev => {
        const next = new Set(prev);
        next.delete(taskId);
        return next;
      });
    }
  };

  return { tasks, pendingIds, toggleTask, /* other operations */ };
}
```

**Visual Feedback**:
- Checkbox shows immediate state change
- Disabled state during pending operation
- Spinner or loading indicator on the checkbox itself
- Error toast/notification on rollback

**Alternative Considered**:
- Pessimistic (wait for server): Rejected due to poor UX (perceived slowness)
- Hybrid (optimistic with skeleton): Overkill for simple boolean toggle

---

## Technology Summary

| Category | Decision | Alternatives Rejected |
|----------|----------|----------------------|
| Framework | Next.js 16+ App Router | Pages Router, Next.js 14/15 |
| Components | Hybrid RSC + Client | All-client, all-server |
| Styling | Tailwind CSS (mobile-first) | CSS Modules, Styled Components, Chakra UI |
| Forms | Native React hooks | React Hook Form, Formik |
| State | React useState + custom hooks | Redux, Zustand, Jotai |
| Optimistic UI | Custom implementation with rollback | TanStack Query mutations |
| Testing | Jest + RTL + Playwright | Cypress, Vitest, Testing Library only |

---

## Integration Points

### Spec 1 (Backend API) Consumption
- All API calls through `lib/api-client.ts` (from Spec 2)
- Endpoints: GET /tasks, POST /tasks, PUT /tasks/:id, DELETE /tasks/:id
- Error handling: Standardized error responses (401, 403, 400, 500)
- JWT: Managed by auth layer, automatically included by api-client

### Spec 2 (Authentication) Consumption
- Import `authClient` from `lib/auth-client.ts`
- Import `useSession()` hook for session state
- Methods: signIn(), signUp(), signOut(), getSession()
- Middleware: Route protection in `middleware.ts`

---

## Risk Analysis

| Risk | Impact | Mitigation |
|------|--------|------------|
| Next.js 16 breaking changes | Medium | Follow stable App Router patterns, avoid experimental features |
| Optimistic UI rollback complexity | Low | Simple boolean toggle, well-tested pattern |
| Bundle size growth | Low | Tree-shaking, Server Components, minimal dependencies |
| Cross-browser compatibility | Low | Target modern evergreen browsers, test on Chrome/Firefox/Safari/Edge |
| Session expiry mid-flow | Medium | Middleware redirects, error handling on 401 responses |

---

## References

- Next.js App Router: https://nextjs.org/docs/app
- React Server Components: https://react.dev/reference/react/server-components
- Tailwind CSS: https://tailwindcss.com/docs
- Better Auth: https://www.better-auth.com/docs
