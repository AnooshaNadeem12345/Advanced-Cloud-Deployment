/**
 * Task Management System - TypeScript Types
 * 
 * These types define the data contracts for the task management application.
 * They align with Spec 1 (Backend Task API) and Spec 2 (Authentication).
 */

/**
 * User session data from Better Auth (Spec 2)
 */
export interface UserSession {
  user: {
    id: string;
    email: string;
    name: string | null;
    emailVerified: boolean;
    image: string | null;
    createdAt: Date;
    updatedAt: Date;
  };
  expiresAt: Date;
}

/**
 * Task status enumeration
 */
export type TaskStatus = 'pending' | 'in_progress' | 'completed';

/**
 * Task priority enumeration
 */
export type TaskPriority = 'low' | 'medium' | 'high';

/**
 * Task data for creating a new task
 */
export interface TaskData {
  title: string;
  description?: string;
  status?: TaskStatus;
  priority?: TaskPriority;
  dueDate?: string; // ISO 8601 date string
}

/**
 * Complete Task interface matching Spec 1 API response
 */
export interface Task {
  id: string;
  title: string;
  description: string | null;
  status: TaskStatus;
  priority: TaskPriority;
  dueDate: string | null; // ISO 8601 date string or null
  userId: string;
  createdAt: Date;
  updatedAt: Date;
  completedAt: Date | null;
}

/**
 * Task update data (partial, all fields optional)
 */
export interface TaskUpdateData {
  title?: string;
  description?: string;
  status?: TaskStatus;
  priority?: TaskPriority;
  dueDate?: string;
  completedAt?: Date | null;
}

/**
 * API Response types
 */
export interface ApiResponse<T> {
  data?: T;
  error?: string;
  message?: string;
  success: boolean;
}

export interface PaginatedResponse<T> {
  data: T[];
  pagination: {
    page: number;
    limit: number;
    total: number;
    totalPages: number;
  };
}

/**
 * Authentication request types
 */
export interface LoginCredentials {
  email: string;
  password: string;
}

export interface SignupCredentials {
  name: string;
  email: string;
  password: string;
}

/**
 * Form validation error structure
 */
export interface FormErrors {
  [key: string]: string;
}
