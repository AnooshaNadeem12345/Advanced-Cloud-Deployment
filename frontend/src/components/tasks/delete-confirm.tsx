'use client';

import { Modal } from '@/components/ui/modal';
import { Button } from '@/components/ui/button';
import type { Task } from '@/types/task';

/**
 * Delete Confirmation Modal Component
 * 
 * Modal dialog for confirming task deletion.
 * Shows task title and asks for confirmation before destructive action.
 * 
 * Features:
 * - Clear warning message
 * - Task title display
 * - Cancel and confirm actions
 * - Loading state during deletion
 */

interface DeleteConfirmModalProps {
  isOpen: boolean;
  onClose: () => void;
  task: Task | null;
  onConfirm: () => Promise<void>;
  isLoading?: boolean;
}

export function DeleteConfirmModal({
  isOpen,
  onClose,
  task,
  onConfirm,
  isLoading = false,
}: DeleteConfirmModalProps) {
  const handleConfirm = async () => {
    await onConfirm();
  };

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title="Delete Task"
      size="sm"
      closeOnOverlayClick={!isLoading}
    >
      <div className="space-y-4">
        {/* Warning Icon */}
        <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-danger-100">
          <svg
            className="h-6 w-6 text-danger-600"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
            aria-hidden="true"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"
            />
          </svg>
        </div>

        {/* Message */}
        <div className="text-center">
          <h3 className="text-lg font-medium text-gray-900">
            Delete &quot;{task?.title}&quot;?
          </h3>
          <p className="mt-2 text-sm text-gray-500">
            This action cannot be undone. This will permanently delete the task
            and remove all associated data.
          </p>
        </div>

        {/* Actions */}
        <div className="flex flex-col-reverse gap-3 sm:flex-row sm:justify-center">
          <Button
            type="button"
            variant="secondary"
            onClick={onClose}
            disabled={isLoading}
          >
            Cancel
          </Button>
          <Button
            type="button"
            variant="danger"
            onClick={handleConfirm}
            loading={isLoading}
            disabled={isLoading}
          >
            Delete Task
          </Button>
        </div>
      </div>
    </Modal>
  );
}

export default DeleteConfirmModal;
