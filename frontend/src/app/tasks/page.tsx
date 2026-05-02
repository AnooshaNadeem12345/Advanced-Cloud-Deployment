'use client';

import { useState, useCallback } from 'react';
import { Button } from '@/components/ui/button';
import { TaskList } from '@/components/tasks/task-list';
import { CreateTaskModal } from '@/components/tasks/create-task-modal';
import { EditTaskModal } from '@/components/tasks/edit-task-modal';
import { DeleteConfirmModal } from '@/components/tasks/delete-confirm';
import { ChatAssistant } from '@/components/chat/chat-assistant';
import { useTasks } from '@/hooks/use-tasks';
import type { Task, TaskData } from '@/types/task';

/**
 * Tasks Page
 * 
 * Main tasks management page with CRUD operations.
 * Implements optimistic updates for all task operations.
 * 
 * Features:
 * - Task list with filtering
 * - Create, edit, delete tasks
 * - Toggle task completion
 * - Loading and error states
 * - Responsive design
 */

type FilterType = 'all' | 'active' | 'completed';

export default function TasksPage() {
  const [filter, setFilter] = useState<FilterType>('all');
  const [isCreateModalOpen, setIsCreateModalOpen] = useState(false);
  const [isEditModalOpen, setIsEditModalOpen] = useState(false);
  const [isDeleteModalOpen, setIsDeleteModalOpen] = useState(false);
  const [selectedTask, setSelectedTask] = useState<Task | null>(null);

  const {
    tasks,
    isLoading,
    isCreating,
    isUpdating,
    isDeleting,
    // isToggling - kept for future loading state enhancements
    togglingTaskId,
    createTask,
    updateTask,
    deleteTask,
    toggleTaskCompletion,
    error,
  } = useTasks();

  /**
   * Handle create task
   */
  const handleCreateTask = useCallback(
    async (data: TaskData) => {
      const success = await createTask(data);
      if (success) {
        setIsCreateModalOpen(false);
      }
    },
    [createTask]
  );

  /**
   * Handle edit task
   */
  const handleEditTask = useCallback(
    async (data: TaskData) => {
      if (!selectedTask) return;
      const success = await updateTask(selectedTask.id, data);
      if (success) {
        setIsEditModalOpen(false);
        setSelectedTask(null);
      }
    },
    [selectedTask, updateTask]
  );

  /**
   * Handle delete task
   */
  const handleDeleteTask = useCallback(async () => {
    if (!selectedTask) return;
    const success = await deleteTask(selectedTask.id);
    if (success) {
      setIsDeleteModalOpen(false);
      setSelectedTask(null);
    }
  }, [selectedTask, deleteTask]);

  /**
   * Open edit modal
   */
  const openEditModal = useCallback((task: Task) => {
    setSelectedTask(task);
    setIsEditModalOpen(true);
  }, []);

  /**
   * Open delete modal
   */
  const openDeleteModal = useCallback((task: Task) => {
    setSelectedTask(task);
    setIsDeleteModalOpen(true);
  }, []);

  /**
   * Close modals
   */
  const closeModals = useCallback(() => {
    setIsCreateModalOpen(false);
    setIsEditModalOpen(false);
    setIsDeleteModalOpen(false);
    setSelectedTask(null);
  }, []);

  return (
    <div className="space-y-8">
      {/* Page Header with Gradient Title */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-3xl font-bold sm:text-4xl md:text-5xl bg-gradient-to-r from-blue-400 to-indigo-600 bg-clip-text text-transparent">
            My Tasks
          </h1>
          <p className="mt-1 text-sm text-slate-400">
            Manage and organize your tasks efficiently
          </p>
        </div>

        <Button
          variant="primary"
          onClick={() => setIsCreateModalOpen(true)}
          className="!bg-gradient-to-r !from-blue-600 !to-blue-500 hover:!from-blue-500 hover:!to-blue-400 !shadow-lg !shadow-blue-500/20 hover:!shadow-blue-500/40 !transition-all !duration-300 hover:!scale-105"
          leftIcon={
            <svg
              className="h-5 w-5"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
              aria-hidden="true"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M12 4v16m8-8H4"
              />
            </svg>
          }
        >
          Create New Task
        </Button>
      </div>

      {/* Stat Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        {/* Total Tasks */}
        <div className="relative p-5 rounded-2xl bg-white/5 backdrop-blur-md border border-white/10 hover:border-blue-400/30 transition-all duration-300">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs font-medium text-slate-400 uppercase tracking-wide">Total</p>
              <p className="mt-1 text-3xl font-bold text-white">{tasks.length}</p>
            </div>
            <div className="w-12 h-12 rounded-xl bg-blue-500/20 flex items-center justify-center">
              <svg className="w-6 h-6 text-blue-400" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
              </svg>
            </div>
          </div>
        </div>

        {/* Active Tasks */}
        <div className="relative p-5 rounded-2xl bg-white/5 backdrop-blur-md border border-white/10 hover:border-amber-400/30 transition-all duration-300">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs font-medium text-slate-400 uppercase tracking-wide">Active</p>
              <p className="mt-1 text-3xl font-bold text-white">
                {tasks.filter((t) => t.status !== 'completed').length}
              </p>
            </div>
            <div className="w-12 h-12 rounded-xl bg-amber-500/20 flex items-center justify-center">
              <svg className="w-6 h-6 text-amber-400" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
          </div>
        </div>

        {/* Completed Tasks */}
        <div className="relative p-5 rounded-2xl bg-white/5 backdrop-blur-md border border-white/10 hover:border-green-400/30 transition-all duration-300">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs font-medium text-slate-400 uppercase tracking-wide">Completed</p>
              <p className="mt-1 text-3xl font-bold text-white">
                {tasks.filter((t) => t.status === 'completed').length}
              </p>
            </div>
            <div className="w-12 h-12 rounded-xl bg-green-500/20 flex items-center justify-center">
              <svg className="w-6 h-6 text-green-400" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
          </div>
        </div>
      </div>

      {/* Filter Tabs - Pill Design */}
      <div className="flex items-center gap-2 p-1.5 rounded-xl bg-white/5 backdrop-blur-md border border-white/10 w-fit">
        {(['all', 'active', 'completed'] as FilterType[]).map((filterType) => (
          <button
            key={filterType}
            type="button"
            onClick={() => setFilter(filterType)}
            className={`
              relative px-4 py-2 rounded-lg text-sm font-medium transition-all duration-300
              ${
                filter === filterType
                  ? 'bg-blue-600 text-white shadow-lg shadow-blue-500/20'
                  : 'text-slate-400 hover:text-white hover:bg-white/5'
              }
            `}
            aria-current={filter === filterType ? 'page' : undefined}
          >
            {filterType.charAt(0).toUpperCase() + filterType.slice(1)}
            {filterType === 'all' && (
              <span className={`ml-1.5 text-xs ${filter === filterType ? 'text-blue-200' : 'text-slate-500'}`}>
                {tasks.length}
              </span>
            )}
            {filterType === 'active' && (
              <span className={`ml-1.5 text-xs ${filter === filterType ? 'text-blue-200' : 'text-slate-500'}`}>
                {tasks.filter((t) => t.status !== 'completed').length}
              </span>
            )}
            {filterType === 'completed' && (
              <span className={`ml-1.5 text-xs ${filter === filterType ? 'text-blue-200' : 'text-slate-500'}`}>
                {tasks.filter((t) => t.status === 'completed').length}
              </span>
            )}
          </button>
        ))}
      </div>

      {/* Error Message */}
      {error && (
        <div
          className="rounded-xl bg-red-500/10 border border-red-500/20 p-4 text-red-300"
          role="alert"
        >
          <div className="flex items-center gap-2">
            <svg
              className="h-5 w-5 flex-shrink-0"
              fill="currentColor"
              viewBox="0 0 20 20"
              aria-hidden="true"
            >
              <path
                fillRule="evenodd"
                d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z"
                clipRule="evenodd"
              />
            </svg>
            <p className="text-sm">{error}</p>
          </div>
        </div>
      )}

      {/* Task List */}
      <TaskList
        tasks={tasks}
        isLoading={isLoading}
        onToggleComplete={toggleTaskCompletion}
        onEdit={openEditModal}
        onDelete={openDeleteModal}
        togglingTaskId={togglingTaskId}
        filter={filter}
      />

      {/* Create Task Modal */}
      <CreateTaskModal
        isOpen={isCreateModalOpen}
        onClose={closeModals}
        onSubmit={handleCreateTask}
        isLoading={isCreating}
      />

      {/* Edit Task Modal */}
      <EditTaskModal
        isOpen={isEditModalOpen}
        onClose={closeModals}
        task={selectedTask}
        onSubmit={handleEditTask}
        isLoading={isUpdating}
      />

      {/* Delete Confirmation Modal */}
      <DeleteConfirmModal
        isOpen={isDeleteModalOpen}
        onClose={closeModals}
        task={selectedTask}
        onConfirm={handleDeleteTask}
        isLoading={isDeleting}
      />

      {/* AI Chat Assistant - floating widget in bottom-right corner */}
      <ChatAssistant />
    </div>
  );
}
