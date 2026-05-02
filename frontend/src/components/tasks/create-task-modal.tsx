'use client';

import { Modal } from '@/components/ui/modal';
import { TaskForm } from '@/components/tasks/task-form';
import type { TaskData } from '@/types/task';

/**
 * Create Task Modal Component
 * 
 * Modal dialog for creating new tasks.
 * Wraps the TaskForm with modal functionality.
 * 
 * Features:
 * - Modal with title and footer
 * - Task form integration
 * - Loading state handling
 * - Success/error callbacks
 */

interface CreateTaskModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSubmit: (data: TaskData) => Promise<void>;
  isLoading?: boolean;
}

export function CreateTaskModal({
  isOpen,
  onClose,
  onSubmit,
  isLoading = false,
}: CreateTaskModalProps) {
  const handleSubmit = async (data: TaskData) => {
    await onSubmit(data);
  };

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title="Create New Task"
      size="lg"
      closeOnOverlayClick={!isLoading}
    >
      <TaskForm
        onSubmit={handleSubmit}
        onCancel={onClose}
        isLoading={isLoading}
        submitLabel="Create Task"
        mode="create"
      />
    </Modal>
  );
}

export default CreateTaskModal;
