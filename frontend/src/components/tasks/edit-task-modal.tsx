'use client';

import { Modal } from '@/components/ui/modal';
import { TaskForm } from '@/components/tasks/task-form';
import type { Task, TaskData } from '@/types/task';

/**
 * Edit Task Modal Component
 * 
 * Modal dialog for editing existing tasks.
 * Wraps the TaskForm with pre-populated task data.
 * 
 * Features:
 * - Modal with title and footer
 * - Task form with initial data
 * - Loading state handling
 * - Success/error callbacks
 */

interface EditTaskModalProps {
  isOpen: boolean;
  onClose: () => void;
  task: Task | null;
  onSubmit: (data: TaskData) => Promise<void>;
  isLoading?: boolean;
}

export function EditTaskModal({
  isOpen,
  onClose,
  task,
  onSubmit,
  isLoading = false,
}: EditTaskModalProps) {
  if (!task) return null;

  const initialData: TaskData = {
    title: task.title,
    description: task.description || '',
    priority: task.priority,
    status: task.status,
    dueDate: task.dueDate || undefined,
  };

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title="Edit Task"
      size="lg"
      closeOnOverlayClick={!isLoading}
    >
      <TaskForm
        initialData={initialData}
        onSubmit={onSubmit}
        onCancel={onClose}
        isLoading={isLoading}
        submitLabel="Save Changes"
        mode="edit"
      />
    </Modal>
  );
}

export default EditTaskModal;
