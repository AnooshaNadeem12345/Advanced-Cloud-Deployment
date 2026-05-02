'use client';

import { type Task } from '@/types/task';
import { TaskItem } from '@/components/tasks/task-item';
import { EmptyState } from '@/components/tasks/empty-state';
import { Spinner } from '@/components/ui/spinner';

/**
 * Task List Component
 * 
 * Displays a list of tasks with filtering and sorting.
 * Implements optimistic updates for task operations.
 * 
 * Features:
 * - Task list with empty state
 * - Loading state
 * - Optimistic toggle for completion
 * - Grouping by status (optional)
 * - Responsive layout
 */

interface TaskListProps {
  tasks: Task[];
  isLoading?: boolean;
  onToggleComplete: (taskId: string, completed: boolean) => Promise<void>;
  onEdit: (task: Task) => void;
  onDelete: (task: Task) => void;
  togglingTaskId?: string | null;
  filter?: 'all' | 'active' | 'completed';
}

export function TaskList({
  tasks,
  isLoading = false,
  onToggleComplete,
  onEdit,
  onDelete,
  togglingTaskId = null,
  filter = 'all',
}: TaskListProps) {
  // Filter tasks based on status
  const filteredTasks = tasks.filter((task) => {
    if (filter === 'active') return task.status !== 'completed';
    if (filter === 'completed') return task.status === 'completed';
    return true;
  });

  // Loading state
  if (isLoading) {
    return (
      <div className="flex flex-col items-center justify-center py-16">
        <Spinner size="lg" />
        <p className="mt-4 text-sm text-slate-400">Loading tasks...</p>
      </div>
    );
  }

  // Empty state
  if (filteredTasks.length === 0) {
    const emptyStateConfig = {
      all: {
        title: 'No tasks yet',
        description: 'Get started by creating your first task. Click the "New Task" button to add one.',
      },
      active: {
        title: 'No active tasks',
        description: 'All your tasks are completed! Great job! Create a new task to stay productive.',
      },
      completed: {
        title: 'No completed tasks',
        description: 'Complete some tasks to see them here. Keep up the good work!',
      },
    };

    const config = emptyStateConfig[filter];

    return (
      <EmptyState
        title={config.title}
        description={config.description}
      />
    );
  }

  return (
    <ul className="space-y-3" role="list">
      {filteredTasks.map((task) => (
        <TaskItem
          key={task.id}
          task={task}
          onToggleComplete={onToggleComplete}
          onEdit={onEdit}
          onDelete={onDelete}
          isToggling={togglingTaskId === task.id}
        />
      ))}
    </ul>
  );
}

export default TaskList;
