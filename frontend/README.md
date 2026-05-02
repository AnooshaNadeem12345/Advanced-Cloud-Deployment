# Task Manager Frontend

A modern, responsive task management application built with Next.js 16+, React 19, TypeScript, and Tailwind CSS.

## Features

- **Authentication**: Secure login and signup with Better Auth integration
- **Task CRUD**: Create, read, update, and delete tasks
- **Task Management**: Toggle task completion, set priorities, and due dates
- **Responsive Design**: Mobile-first design supporting 320px to 1920px+ screens
- **Optimistic UI**: Instant feedback with rollback on failure
- **Accessibility**: WCAG AA compliant with keyboard navigation and screen reader support

## Tech Stack

- **Framework**: Next.js 16+ (App Router)
- **Language**: TypeScript 5.x (strict mode)
- **Styling**: Tailwind CSS 3.x
- **Authentication**: Better Auth
- **State Management**: React Hooks (useState, useReducer, useContext)

## Getting Started

### Prerequisites

- Node.js 20.0.0 or higher
- npm or yarn
- Backend API running (Spec 1)
- Better Auth server running (Spec 2)

### Installation

1. **Clone the repository**
   ```bash
   cd frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Set up environment variables**
   ```bash
   cp .env.example .env.local
   ```
   
   Edit `.env.local` with your configuration:
   ```env
   BETTER_AUTH_SECRET=your-secret-key
   BETTER_AUTH_URL=http://localhost:3000
   API_BASE_URL=http://localhost:8000
   NEXT_PUBLIC_APP_NAME=Task Manager
   ```

4. **Run the development server**
   ```bash
   npm run dev
   ```

5. **Open in browser**
   Navigate to [http://localhost:3000](http://localhost:3000)

## Project Structure

```
frontend/
├── src/
│   ├── app/                    # Next.js App Router pages
│   │   ├── login/              # Login page
│   │   ├── signup/             # Signup page
│   │   ├── tasks/              # Tasks pages (layout, page, loading, error)
│   │   ├── layout.tsx          # Root layout
│   │   ├── page.tsx            # Landing page (redirects)
│   │   └── globals.css         # Global styles
│   ├── components/
│   │   ├── ui/                 # Reusable UI components
│   │   │   ├── button.tsx
│   │   │   ├── input.tsx
│   │   │   ├── spinner.tsx
│   │   │   ├── modal.tsx
│   │   │   └── ...
│   │   ├── auth/               # Authentication components
│   │   │   ├── login-form.tsx
│   │   │   ├── signup-form.tsx
│   │   │   └── signout-button.tsx
│   │   ├── tasks/              # Task-related components
│   │   │   ├── task-list.tsx
│   │   │   ├── task-item.tsx
│   │   │   ├── task-form.tsx
│   │   │   └── ...
│   │   ├── layout/             # Layout components
│   │   │   └── header.tsx
│   │   └── providers/          # Context providers
│   │       └── global-providers.tsx
│   ├── hooks/                  # Custom React hooks
│   │   ├── use-session.ts
│   │   └── use-tasks.ts
│   ├── lib/                    # Utilities and API clients
│   │   ├── auth-client.ts      # Better Auth client
│   │   ├── api-client.ts       # Task API client
│   │   └── utils.ts            # Helper functions
│   ├── types/                  # TypeScript types
│   │   └── task.ts
│   └── middleware.ts           # Route protection middleware
├── package.json
├── tsconfig.json
├── tailwind.config.js
├── next.config.js
└── README.md
```

## Available Scripts

| Command | Description |
|---------|-------------|
| `npm run dev` | Start development server |
| `npm run build` | Build for production |
| `npm run start` | Start production server |
| `npm run lint` | Run ESLint |
| `npm run format` | Format code with Prettier |
| `npm run type-check` | Run TypeScript type checking |

## User Stories

### P1: Authentication
- [x] Users can sign up with name, email, and password
- [x] Users can log in with email and password
- [x] Users can log out
- [x] Authenticated users are redirected to tasks page
- [x] Unauthenticated users are redirected to login

### P2: Task CRUD
- [x] Users can create new tasks with title, description, priority, and due date
- [x] Users can view a list of their tasks
- [x] Users can edit existing tasks
- [x] Users can delete tasks with confirmation

### P3: Toggle Completion
- [x] Users can mark tasks as complete/incomplete
- [x] Completed tasks are visually distinguished
- [x] Optimistic UI updates for instant feedback

### P4: Responsive UX
- [x] Mobile-first responsive design (320px - 1920px+)
- [x] Loading states for all async operations
- [x] Error handling with user-friendly messages
- [x] Touch-friendly targets (44x44px minimum)

## Accessibility

This application follows WCAG 2.1 AA guidelines:

- ✅ Semantic HTML elements
- ✅ ARIA labels and roles
- ✅ Keyboard navigation support
- ✅ Focus indicators
- ✅ Color contrast ratios (4.5:1 minimum)
- ✅ Screen reader compatibility
- ✅ Touch target sizes (44x44px minimum)

## Responsive Breakpoints

| Breakpoint | Min Width | Target Devices |
|------------|-----------|----------------|
| xs | 480px | Large phones |
| sm | 640px | Small tablets |
| md | 768px | Tablets |
| lg | 1024px | Laptops |
| xl | 1280px | Desktops |
| 2xl | 1536px | Large screens |

## API Integration

### Authentication (Spec 2)
All authentication operations go through `lib/auth-client.ts`:
- `signIn()` - User login
- `signUp()` - User registration
- `signOut()` - User logout
- `getSession()` - Get current session

### Task API (Spec 1)
All task operations go through `lib/api-client.ts`:
- `getTasks()` - Fetch all tasks
- `getTaskById()` - Fetch single task
- `createTask()` - Create new task
- `updateTask()` - Update existing task
- `deleteTask()` - Delete task
- `toggleTaskCompletion()` - Toggle task status

## Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `BETTER_AUTH_SECRET` | Better Auth secret key | Yes |
| `BETTER_AUTH_URL` | Better Auth server URL | Yes |
| `API_BASE_URL` | Backend API URL | Yes |
| `NEXT_PUBLIC_APP_NAME` | Application name | No |

## Contributing

1. Create a feature branch
2. Make your changes
3. Run tests and linting
4. Submit a pull request

## License

MIT
