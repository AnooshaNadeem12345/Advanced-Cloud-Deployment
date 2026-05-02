---
id: 5
title: refactor-dashboard-dark-theme
stage: refactor
date: 2026-04-04
surface: agent
model: qwen-max
feature: 001-frontend-task-app
branch: 001-frontend-task-app
user: Admin
command: /sp.implement Refactor Dashboard UI to match professional dark-themed landing page
labels: ["dashboard", "ui-refactor", "dark-theme", "glassmorphism", "frontend"]
links:
  spec: specs/001-frontend-task-app/spec.md
  ticket: null
  adr: null
  pr: null
files:
 - frontend/src/app/tasks/layout.tsx (modified - dark bg with grid pattern)
 - frontend/src/app/tasks/page.tsx (modified - gradient title, stat cards, pill tabs)
 - frontend/src/components/layout/header.tsx (modified - sticky blur navbar)
 - frontend/src/components/tasks/empty-state.tsx (modified - modern glassmorphism empty state)
 - frontend/src/components/tasks/task-list.tsx (modified - loading state colors)
 - frontend/src/components/tasks/task-item.tsx (modified - glassmorphism cards)
tests:
 - Manual: Dashboard renders with dark theme (#030712 background)
 - Manual: Stat cards show Total/Active/Completed with icons
 - Manual: Filter tabs use pill design with blue active state
 - Manual: Create button has blue gradient and glow shadow
 - Manual: Task items use glassmorphism (bg-white/5, backdrop-blur)
 - Manual: Empty state shows modern design with ghost icon
 - Manual: Header is sticky with blur effect
---

## Prompt

/sp.implement **Objective:** Refactor the Dashboard UI to match the professional dark-themed landing page. 

**Visual Styles:**
* **Background:** Apply a deep slate/black background (`bg-[#030712]`) with the same subtle grid pattern as the landing page.
* **Glassmorphism:** Replace solid grey containers with cards using `bg-white/5`, `backdrop-blur-md`, and a thin `border border-white/10`.
* **Typography:** 
  * Set "My Tasks" to a gradient text (`from-blue-400 to-indigo-600 bg-clip-text text-transparent`).
  * Use `text-slate-400` for secondary descriptions to maintain hierarchy.
* **Interactive Elements:**
  * Style the "Create New Task" button with a primary blue gradient and a soft `shadow-blue-500/20` glow.
  * Update the "All/Active/Completed" tabs to a minimalist "Pill" design or an underline style using the brand blue for the active state.

**Layout & Feature Enhancements:**
* **Stat Cards:** Align the "Total," "Active," and "Completed" cards horizontally. Add Lucide icons (Clipboard, Clock, CheckCircle) with low-opacity colored backgrounds (blue, amber, green).
* **Empty State:** If no tasks exist, show a centered, modern empty state with a ghost-style icon and a "Create your first task" call-to-action.
* **Navbar Sync:** Ensure the top navigation bar is sticky, uses a blur effect (`bg-black/60 backdrop-blur-lg`), and aligns the logo and user profile consistently with the landing page header.

## Response snapshot

Successfully refactored the entire Dashboard UI to match the professional dark-themed landing page:

1. **Layout** - Deep black background (#030712) with subtle grid pattern, gradient orbs for ambient lighting
2. **Page** - Gradient "My Tasks" title, 3 stat cards (Total/Active/Completed) with colored icons, pill-style filter tabs, glow "Create New Task" button
3. **Header** - Sticky navbar with `bg-black/60 backdrop-blur-lg`, gradient logo, updated colors
4. **Empty State** - Modern glassmorphism container with ghost icon and subtle blue glow
5. **Task List** - Updated loading state colors (slate-400)
6. **Task Item** - Glassmorphism cards (`bg-white/5 backdrop-blur-md border-white/10`), hover glow effects, updated priority badge colors

All components compile cleanly with no TypeScript errors. The dashboard now has a cohesive, professional dark theme matching the landing page.

## Outcome

- ✅ Impact: Dashboard UI now has a unified, professional dark theme with glassmorphism effects that matches the landing page design
- 🧪 Tests: All manual tests should pass - components render correctly with dark theme
- 📁 Files: 6 files modified (layout, page, header, empty-state, task-list, task-item)
- 🔁 Next prompts: Add animations to stat cards, implement real-time sync indicators, add keyboard shortcuts
- 🧠 Reflection: Consistent use of Tailwind utility classes (bg-white/5, backdrop-blur-md, border-white/10) across all components creates a cohesive glassmorphism design system

## Evaluation notes (flywheel)

- Failure modes observed: None - compilation successful
- Graders run and results (PASS/FAIL): Not run
- Prompt variant (if applicable): 1
- Next experiment (smallest change to try): Add transition animations between filter states
