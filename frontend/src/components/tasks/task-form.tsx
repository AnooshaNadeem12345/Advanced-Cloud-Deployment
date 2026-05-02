'use client';

import { useState, type FormEvent, type ChangeEvent } from 'react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { CharacterCount } from '@/components/ui/character-count';
import { ErrorMessage } from '@/components/ui/error-message';
import type { TaskData, TaskPriority, TaskStatus, FormErrors } from '@/types/task';

/**
 * Task Form Component
 * 
 * Reusable form for creating and editing tasks.
 * Supports all task fields with validation and character counting.
 * 
 * Features:
 * - Title and description fields
 * - Priority and status selection
 * - Due date picker
 * - Character count for description
 * - Form validation
 * - Loading state
 */

interface TaskFormProps {
  initialData?: TaskData;
  onSubmit: (data: TaskData) => Promise<void>;
  onCancel: () => void;
  isLoading?: boolean;
  submitLabel?: string;
  mode?: 'create' | 'edit';
}

const DESCRIPTION_MAX_LENGTH = 500;
const TITLE_MAX_LENGTH = 100;

const priorityOptions: { value: TaskPriority; label: string }[] = [
  { value: 'low', label: 'Low' },
  { value: 'medium', label: 'Medium' },
  { value: 'high', label: 'High' },
];

const statusOptions: { value: TaskStatus; label: string }[] = [
  { value: 'pending', label: 'Pending' },
  { value: 'in_progress', label: 'In Progress' },
  { value: 'completed', label: 'Completed' },
];

export function TaskForm({
  initialData,
  onSubmit,
  onCancel,
  isLoading = false,
  submitLabel = 'Create Task',
  mode = 'create', // Used to determine form behavior (create vs edit mode)
}: TaskFormProps) {
  const [formData, setFormData] = useState<TaskData>({
    title: initialData?.title || '',
    description: initialData?.description || '',
    priority: initialData?.priority || 'medium',
    status: initialData?.status || 'pending',
    dueDate: initialData?.dueDate || '',
  });

  const [errors, setErrors] = useState<FormErrors>({});
  const [generalError, setGeneralError] = useState<string | null>(null);

  /**
   * Validate form fields
   */
  const validateForm = (): boolean => {
    const newErrors: FormErrors = {};

    // Title validation
    if (!formData.title || !formData.title.trim()) {
      newErrors.title = 'Title is required';
    } else if (formData.title.length > TITLE_MAX_LENGTH) {
      newErrors.title = `Title must be less than ${TITLE_MAX_LENGTH} characters`;
    }

    // Description length check (optional field)
    if (formData.description && formData.description.length > DESCRIPTION_MAX_LENGTH) {
      newErrors.description = `Description must be less than ${DESCRIPTION_MAX_LENGTH} characters`;
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  /**
   * Handle input change
   */
  const handleChange = (
    event: ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>
  ) => {
    const { name, value } = event.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
    
    // Clear error when user starts typing
    if (errors[name]) {
      setErrors((prev) => ({ ...prev, [name]: '' }));
    }
    
    // Clear general error
    if (generalError) {
      setGeneralError(null);
    }
  };

  /**
   * Handle form submission
   */
  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setGeneralError(null);

    if (!validateForm()) {
      return;
    }

    await onSubmit(formData);
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-4" noValidate>
      {generalError && (
        <ErrorMessage as="div">{generalError}</ErrorMessage>
      )}

      {/* Title */}
      <Input
        label="Title"
        type="text"
        name="title"
        id="title"
        value={formData.title}
        onChange={handleChange}
        error={errors.title}
        placeholder="Enter task title"
        maxLength={TITLE_MAX_LENGTH}
        required
        disabled={isLoading}
        autoComplete="off"
      />

      {/* Description */}
      <div>
        <label
          htmlFor="description"
          className="mb-1.5 block text-sm font-medium text-gray-700"
        >
          Description
        </label>
        <textarea
          id="description"
          name="description"
          value={formData.description}
          onChange={handleChange}
          rows={4}
          className={`
            input-base resize-none
            ${errors.description ? 'border-danger-500 focus:border-danger-500 focus:ring-danger-500/20' : ''}
          `}
          placeholder="Add a description (optional)"
          maxLength={DESCRIPTION_MAX_LENGTH}
          disabled={isLoading}
          aria-invalid={errors.description ? 'true' : 'false'}
          aria-describedby={errors.description ? 'description-error' : undefined}
        />
        <div className="mt-1">
          <CharacterCount
            current={formData.description?.length || 0}
            max={DESCRIPTION_MAX_LENGTH}
          />
        </div>
        {errors.description && (
          <ErrorMessage id="description-error">{errors.description}</ErrorMessage>
        )}
      </div>

      {/* Priority and Status */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        {/* Priority */}
        <div>
          <label
            htmlFor="priority"
            className="mb-1.5 block text-sm font-medium text-gray-700"
          >
            Priority
          </label>
          <select
            id="priority"
            name="priority"
            value={formData.priority}
            onChange={handleChange}
            className="input-base"
            disabled={isLoading}
          >
            {priorityOptions.map((option) => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </select>
        </div>

        {/* Status */}
        <div>
          <label
            htmlFor="status"
            className="mb-1.5 block text-sm font-medium text-gray-700"
          >
            Status
          </label>
          <select
            id="status"
            name="status"
            value={formData.status}
            onChange={handleChange}
            className="input-base"
            disabled={isLoading}
          >
            {statusOptions.map((option) => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Due Date */}
      <Input
        label="Due Date"
        type="date"
        name="dueDate"
        id="dueDate"
        value={formData.dueDate ? formData.dueDate.split('T')[0] : ''}
        onChange={handleChange}
        disabled={isLoading}
        min={new Date().toISOString().split('T')[0]}
      />

      {/* Actions */}
      <div className="flex items-center justify-end gap-3 pt-4">
        <Button
          type="button"
          variant="secondary"
          onClick={onCancel}
          disabled={isLoading}
        >
          Cancel
        </Button>
        <Button
          type="submit"
          variant="primary"
          loading={isLoading}
          disabled={isLoading}
        >
          {submitLabel}
        </Button>
      </div>
    </form>
  );
}

export default TaskForm;
