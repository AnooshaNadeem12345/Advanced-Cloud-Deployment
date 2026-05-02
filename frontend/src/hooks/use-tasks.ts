'use client';

import { useState, useCallback, useEffect } from 'react';
import {
  getTasks,
  createTask as apiCreateTask,
  updateTask as apiUpdateTask,
  deleteTask as apiDeleteTask,
  toggleTaskCompletion as apiToggleTaskCompletion,
} from '@/lib/api-client';
import { useToast } from '@/components/providers/global-providers';
import type { Task, TaskData, TaskUpdateData } from '@/types/task';

/**
 * Use Tasks Hook
 * 
 * Manages task state with optimistic updates.
 * Provides CRUD operations and task filtering.
 * 
 * Features:
 * - Optimistic UI updates
 * - Rollback on failure
 * - Loading states for each operation
 * - Error handling with toast notifications
 */

interface UseTasksReturn {
  // State
  tasks: Task[];
  isLoading: boolean;
  isCreating: boolean;
  isUpdating: boolean;
  isDeleting: boolean;
  isToggling: boolean;
  togglingTaskId: string | null;
  error: string | null;

  // Actions
  createTask: (data: TaskData) => Promise<boolean>;
  updateTask: (id: string, data: TaskUpdateData) => Promise<boolean>;
  deleteTask: (id: string) => Promise<boolean>;
  toggleTaskCompletion: (id: string, completed: boolean) => Promise<void>;
  refreshTasks: () => Promise<void>;
}

export function useTasks(): UseTasksReturn {
  const { addToast } = useToast();

  // State
  const [tasks, setTasks] = useState<Task[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isCreating, setIsCreating] = useState(false);
  const [isUpdating, setIsUpdating] = useState(false);
  const [isDeleting, setIsDeleting] = useState(false);
  const [isToggling, setIsToggling] = useState(false);
  const [togglingTaskId, setTogglingTaskId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  /**
   * Load tasks from API
   */
  const refreshTasks = useCallback(async () => {
    try {
      setIsLoading(true);
      setError(null);

      const response = await getTasks();

      if (response.success && response.data) {
        setTasks(response.data.data || []);
      } else {
        setError(response.error || 'Failed to load tasks');
        addToast(response.error || 'Failed to load tasks', 'error');
      }
    } catch {
      setError('An unexpected error occurred');
      addToast('Failed to load tasks', 'error');
    } finally {
      setIsLoading(false);
    }
  }, [addToast]);

  // Load tasks on mount
  useEffect(() => {
    refreshTasks();
  }, [refreshTasks]);

  /**
   * Create a new task with optimistic update
   */
  const createTask = useCallback(
    async (data: TaskData): Promise<boolean> => {
      setIsCreating(true);
      setError(null);

      // Create optimistic task
      const optimisticTask: Task = {
        id: `temp_${Date.now()}`,
        title: data.title,
        description: data.description || null,
        status: data.status || 'pending',
        priority: data.priority || 'medium',
        dueDate: data.dueDate || null,
        userId: 'current-user',
        createdAt: new Date(),
        updatedAt: new Date(),
        completedAt: null,
      };

      // Optimistically add to list
      setTasks((prev) => [optimisticTask, ...prev]);

      try {
        const response = await apiCreateTask(data);

        if (response.success && response.data) {
          // Replace optimistic task with real one
          setTasks((prev) =>
            prev.map((task) =>
              task.id === optimisticTask.id ? response.data! : task
            )
          );
          addToast('Task created successfully', 'success');
          return true;
        } else {
          // Rollback on failure
          setTasks((prev) => prev.filter((task) => task.id !== optimisticTask.id));
          setError(response.error || 'Failed to create task');
          addToast(response.error || 'Failed to create task', 'error');
          return false;
        }
      } catch {
        // Rollback on error
        setTasks((prev) => prev.filter((task) => task.id !== optimisticTask.id));
        setError('An unexpected error occurred');
        addToast('Failed to create task', 'error');
        return false;
      } finally {
        setIsCreating(false);
      }
    },
    [addToast]
  );

  /**
   * Update a task with optimistic update
   */
  const updateTask = useCallback(
    async (id: string, data: TaskUpdateData): Promise<boolean> => {
      setIsUpdating(true);
      setError(null);

      // Find original task for rollback
      const originalTask = tasks.find((task) => task.id === id);
      if (!originalTask) {
        setError('Task not found');
        return false;
      }

      // Optimistically update
      setTasks((prev) =>
        prev.map((task) =>
          task.id === id
            ? {
                ...task,
                ...data,
                updatedAt: new Date(),
              }
            : task
        )
      );

      try {
        const response = await apiUpdateTask(id, data);

        if (response.success && response.data) {
          addToast('Task updated successfully', 'success');
          return true;
        } else {
          // Rollback on failure
          setTasks((prev) =>
            prev.map((task) => (task.id === id ? originalTask : task))
          );
          setError(response.error || 'Failed to update task');
          addToast(response.error || 'Failed to update task', 'error');
          return false;
        }
      } catch {
        // Rollback on error
        setTasks((prev) =>
          prev.map((task) => (task.id === id ? originalTask : task))
        );
        setError('An unexpected error occurred');
        addToast('Failed to update task', 'error');
        return false;
      } finally {
        setIsUpdating(false);
      }
    },
    [tasks, addToast]
  );

  /**
   * Delete a task with optimistic update
   */
  const deleteTask = useCallback(
    async (id: string): Promise<boolean> => {
      setIsDeleting(true);
      setError(null);

      // Find original task for rollback
      const originalTask = tasks.find((task) => task.id === id);
      if (!originalTask) {
        setError('Task not found');
        return false;
      }

      // Optimistically remove
      setTasks((prev) => prev.filter((task) => task.id !== id));

      try {
        const response = await apiDeleteTask(id);

        if (response.success) {
          addToast('Task deleted successfully', 'success');
          return true;
        } else {
          // Rollback on failure
          setTasks((prev) => [...prev, originalTask]);
          setError(response.error || 'Failed to delete task');
          addToast(response.error || 'Failed to delete task', 'error');
          return false;
        }
      } catch {
        // Rollback on error
        setTasks((prev) => [...prev, originalTask]);
        setError('An unexpected error occurred');
        addToast('Failed to delete task', 'error');
        return false;
      } finally {
        setIsDeleting(false);
      }
    },
    [tasks, addToast]
  );

  /**
   * Toggle task completion with optimistic update
   */
  const toggleTaskCompletion = useCallback(
    async (id: string, completed: boolean): Promise<void> => {
      setTogglingTaskId(id);
      setError(null);

      // Find original task for rollback
      const originalTask = tasks.find((task) => task.id === id);
      if (!originalTask) {
        setError('Task not found');
        return;
      }

      // Optimistically update
      setTasks((prev) =>
        prev.map((task) =>
          task.id === id
            ? {
                ...task,
                status: completed ? 'completed' : 'pending',
                completedAt: completed ? new Date() : null,
                updatedAt: new Date(),
              }
            : task
        )
      );

      try {
        const response = await apiToggleTaskCompletion(id);

        if (!response.success) {
          // Rollback on failure
          setTasks((prev) =>
            prev.map((task) => (task.id === id ? originalTask : task))
          );
          setError(response.error || 'Failed to update task');
          addToast(response.error || 'Failed to update task', 'error');
        }
      } catch {
        // Rollback on error
        setTasks((prev) =>
          prev.map((task) => (task.id === id ? originalTask : task))
        );
        setError('An unexpected error occurred');
        addToast('Failed to update task', 'error');
      } finally {
        setIsToggling(false);
        setTogglingTaskId(null);
      }
    },
    [tasks, addToast]
  );

  return {
    tasks,
    isLoading,
    isCreating,
    isUpdating,
    isDeleting,
    isToggling,
    togglingTaskId,
    error,
    createTask,
    updateTask,
    deleteTask,
    toggleTaskCompletion,
    refreshTasks,
  };
}

export default useTasks;
