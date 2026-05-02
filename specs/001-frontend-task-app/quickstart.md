# Quickstart: Frontend Task Application

**Feature**: Frontend Task Application
**Branch**: `001-frontend-task-app`
**Date**: 2026-04-01

---

## Prerequisites

- Node.js 20.x or later (LTS recommended)
- npm 10.x or later (or pnpm/yarn)
- Git (for version control)
- **Spec 1 Complete**: Backend Task API running (for API consumption)
- **Spec 2 Complete**: Better Auth configured (for authentication)

---

## Setup Instructions

### 1. Clone and Navigate

```bash
# From repository root
cd C:\Users\Admin\Desktop\hack II\Hackathone-II
```

### 2. Install Dependencies

```bash
# Install all dependencies
npm install
```

### 3. Environment Configuration

```bash
# Copy environment example
cp .env.example .env.local

# Edit .env.local with your configuration
```

**Required Environment Variables**:

```bash
# Better Auth (from Spec 2)
BETTER_AUTH_SECRET=your-secret-key-here
BETTER_AUTH_URL=http://localhost:3000

# Backend API (from Spec 1)
API_BASE_URL=http://localhost:8000

# Next.js
NEXT_PUBLIC_APP_NAME=Task Manager
```

### 4. Verify Spec 2 Clients Exist

Ensure the following files exist (created in Spec 2):

```
frontend/src/lib/auth-client.ts
frontend/src/lib/api-client.ts
```

If not present, complete Spec 2 (Authentication & Security Layer) first.

---

## Development

### Start Development Server

```bash
# Run development server with hot reload
npm run dev

# Server starts on http://localhost:3000
```

### Available Scripts

```bash
# Development
npm run dev          # Start dev server (port 3000)

# Build
npm run build        # Build for production
npm run start        # Start production server

# Testing
npm run test         # Run unit tests (Jest + React Testing Library)
npm run test:watch   # Run tests in watch mode
npm run test:e2e     # Run E2E tests (Playwright)
npm run test:e2e:ui  # Run E2E tests with Playwright UI

# Linting
npm run lint         # Run ESLint
npm run type-check   # Run TypeScript type checking

# Formatting
npm run format       # Format with Prettier
```

---

## Testing

### Run Unit Tests

```bash
# Run all unit tests
npm run test

# Run specific test file
npm run test -- components/tasks/task-item.test.tsx

# Run tests in watch mode
npm run test:watch
```

### Run E2E Tests

```bash
# Ensure dev server is running first
npm run dev

# In another terminal, run E2E tests
npm run test:e2e

# Run E2E tests with UI (debug mode)
npm run test:e2e:ui
```

**E2E Test Flows**:
- Login flow (valid/invalid credentials)
- Signup flow
- Task CRUD operations
- Task completion toggle
- Responsive layout tests (mobile/desktop)
- Error handling (network failures, session expiry)

---

## Building for Production

### Build

```bash
# Create production build
npm run build

# Build output in .next/ directory
```

### Start Production Server

```bash
# Start production server
npm run start

# Server runs on http://localhost:3000
```

### Environment Variables for Production

```bash
# Set production environment variables
BETTER_AUTH_SECRET=<secure-random-string>
BETTER_AUTH_URL=https://your-domain.com
API_BASE_URL=https://api.your-domain.com
NEXT_PUBLIC_APP_NAME=Task Manager
```

---

## Deployment

### Vercel (Recommended)

```bash
# Install Vercel CLI
npm install -g vercel

# Deploy
vercel

# Deploy to production
vercel --prod
```

**Vercel Environment Variables**:
- Add all environment variables in Vercel dashboard
- Ensure `API_BASE_URL` points to production backend

### Docker

```bash
# Build Docker image
docker build -t frontend-task-app .

# Run container
docker run -p 3000:3000 --env-file .env.local frontend-task-app
```

### Manual Deployment

```bash
# Build application
npm run build

# Copy .next, package.json, node_modules to server
# Start with PM2 or similar
pm2 start npm --name "frontend-task" -- run start
```

---

## Troubleshooting

### Common Issues

#### "Module not found: Can't resolve 'lib/auth-client.ts'"

**Solution**: Ensure Spec 2 is complete and files exist:
```bash
# Check files exist
ls frontend/src/lib/auth-client.ts
ls frontend/src/lib/api-client.ts

# If missing, complete Spec 2 first
```

#### "Invalid environment variables"

**Solution**: Verify `.env.local` exists and contains all required variables:
```bash
# Check .env.local
cat .env.local

# Ensure BETTER_AUTH_SECRET is set
# Ensure API_BASE_URL points to running backend
```

#### "401 Unauthorized on all API calls"

**Solution**: 
1. Verify backend is running (Spec 1)
2. Verify authentication is working (Spec 2)
3. Check `API_BASE_URL` in `.env.local`
4. Check browser console for CORS errors

#### "Session expires immediately"

**Solution**:
1. Verify `BETTER_AUTH_SECRET` is consistent across all specs
2. Check system clock is synchronized
3. Verify token expiration settings in Spec 2

#### "Hydration failed" mismatch

**Solution**:
- Ensure Server Components don't use browser-only APIs
- Wrap client-only code in `useEffect`
- Check for `window` or `localStorage` in Server Components

---

## Development Workflow

### 1. Start Backend (Spec 1)

```bash
# In backend directory
cd backend
python -m uvicorn src.main:app --reload --port 8000
```

### 2. Start Frontend

```bash
# In frontend directory (or repo root if monorepo)
npm run dev
```

### 3. Run Tests

```bash
# Run tests in watch mode during development
npm run test:watch
```

### 4. Check Types

```bash
# Run type checking before commit
npm run type-check
```

### 5. Lint

```bash
# Fix linting issues
npm run lint -- --fix
```

---

## File Structure Reference

```
frontend/
├── src/
│   ├── app/              # Next.js App Router pages
│   ├── components/       # React components
│   │   ├── ui/          # Primitive UI components
│   │   ├── auth/        # Authentication components
│   │   └── tasks/       # Task management components
│   ├── hooks/           # Custom React hooks
│   ├── lib/             # Client libraries (Spec 2)
│   ├── middleware.ts    # Route protection
│   └── types/           # TypeScript types
├── tests/
│   ├── unit/            # Unit tests
│   ├── integration/     # Integration tests
│   └── e2e/             # E2E tests (Playwright)
├── public/              # Static assets
├── package.json
├── tsconfig.json
├── next.config.js
├── tailwind.config.js
├── jest.config.js
├── playwright.config.ts
└── .env.example
```

---

## Integration Checklist

Before starting frontend development, ensure:

- [ ] Spec 1 (Backend API) is complete and running
- [ ] Spec 2 (Authentication) clients exist in `lib/`
- [ ] Environment variables configured in `.env.local`
- [ ] Backend API accessible from frontend (CORS configured)
- [ ] Better Auth secret shared between all specs

---

## Next Steps

After setup:

1. **Review component tree**: See `component-tree.md` for full hierarchy
2. **Start with layouts**: Implement RootLayout and TasksLayout
3. **Build auth pages**: Login and Signup forms
4. **Implement task list**: TaskList, TaskItem components
5. **Add CRUD operations**: Create, edit, delete modals
6. **Implement optimistic UI**: Toggle completion with rollback
7. **Add loading/error states**: All async operations
8. **Responsive polish**: Mobile, tablet, desktop testing
9. **Run full test suite**: Unit + Integration + E2E

---

## References

- Spec: [spec.md](./spec.md)
- Plan: [plan.md](./plan.md)
- Component Tree: [component-tree.md](./component-tree.md)
- Research: [research.md](./research.md)
- Next.js Docs: https://nextjs.org/docs/app
- Tailwind CSS: https://tailwindcss.com/docs
- Better Auth: https://www.better-auth.com/docs
