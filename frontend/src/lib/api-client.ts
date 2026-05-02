/**
 * API Client — Task API
 *
 * Real backend calls for Spec 1 (Backend Task API) + Spec 4 (AI Chatbot).
 * Maps frontend Task model to backend TaskResponse format.
 */

import type {
  Task,
  TaskData,
  TaskUpdateData,
  ApiResponse,
  PaginatedResponse,
} from '@/types/task';
import { getSessionSync } from './auth-client';

const API_BASE = process.env.NEXT_PUBLIC_API_URL || process.env.API_BASE_URL || 'http://localhost:8000';

function getUserId(): string | null {
  return getSessionSync()?.user.id || null;
}

function getAuthToken(): string | null {
  return getUserId();
}

/** Map backend TaskResponse → frontend Task */
function mapTask(raw: Record<string, unknown>): Task {
  const completed = Boolean(raw.completed);
  return {
    id: String(raw.id),
    title: String(raw.title),
    description: (raw.description as string | null) || null,
    status: completed ? 'completed' : 'pending',
    priority: 'medium',
    dueDate: null,
    userId: String(raw.user_id),
    createdAt: new Date(String(raw.created_at)),
    updatedAt: new Date(String(raw.updated_at)),
    completedAt: completed ? new Date(String(raw.updated_at)) : null,
  };
}

async function apiFetch(endpoint: string, options: RequestInit = {}): Promise<ApiResponse<Record<string, unknown>>> {
  const token = getAuthToken();
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
    'Accept': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...(options.headers as Record<string, string>),
  };

  const res = await fetch(`${API_BASE}${endpoint}`, { ...options, headers });
  const json: Record<string, unknown> = await res.json();

  if (!res.ok) {
    return {
      success: false,
      error: (json?.error as Record<string, unknown>)?.message as string || json?.detail as string || `HTTP ${res.status}`,
    };
  }

  return { success: true, data: json };
}

// ==================== Task API Methods ====================

export async function getTasks(): Promise<ApiResponse<PaginatedResponse<Task>>> {
  const userId = getUserId();
  if (!userId) return { success: false, error: 'Not authenticated' };

  const res = await apiFetch(`/api/${userId}/tasks`);
  if (!res.success) return { success: false, error: res.error };

  const rawItems = (res.data?.data as unknown[]) || [];
  const items = rawItems.map((item) => mapTask(item as Record<string, unknown>));

  return {
    success: true,
    data: {
      data: items,
      pagination: { page: 1, limit: items.length, total: items.length, totalPages: 1 },
    },
  };
}

export async function createTask(data: TaskData): Promise<ApiResponse<Task>> {
  const userId = getUserId();
  if (!userId) return { success: false, error: 'Not authenticated' };

  const res = await apiFetch(`/api/${userId}/tasks`, {
    method: 'POST',
    body: JSON.stringify({ title: data.title, description: data.description }),
  });
  if (!res.success) return { success: false, error: res.error };

  const raw = res.data?.data as Record<string, unknown> | undefined;
  return { success: true, data: raw ? mapTask(raw) : undefined };
}

export async function updateTask(id: string, data: TaskUpdateData): Promise<ApiResponse<Task>> {
  const userId = getUserId();
  if (!userId) return { success: false, error: 'Not authenticated' };

  const res = await apiFetch(`/api/${userId}/tasks/${id}`, {
    method: 'PUT',
    body: JSON.stringify({
      title: data.title,
      description: data.description,
      ...(data.status !== undefined ? { completed: data.status === 'completed' } : {}),
    }),
  });
  if (!res.success) return { success: false, error: res.error };

  const raw = res.data?.data as Record<string, unknown> | undefined;
  return { success: true, data: raw ? mapTask(raw) : undefined };
}

export async function deleteTask(id: string): Promise<ApiResponse<void>> {
  const userId = getUserId();
  if (!userId) return { success: false, error: 'Not authenticated' };
  return apiFetch(`/api/${userId}/tasks/${id}`, { method: 'DELETE' }).then((r) => ({
    success: r.success,
    error: r.error,
  }));
}

export async function toggleTaskCompletion(id: string): Promise<ApiResponse<Task>> {
  const userId = getUserId();
  if (!userId) return { success: false, error: 'Not authenticated' };

  const res = await apiFetch(`/api/${userId}/tasks/${id}/complete`, { method: 'PATCH' });
  if (!res.success) return { success: false, error: res.error };

  const raw = res.data?.data as Record<string, unknown> | undefined;
  return { success: true, data: raw ? mapTask(raw) : undefined };
}

export async function getTaskById(id: string): Promise<ApiResponse<Task>> {
  const userId = getUserId();
  if (!userId) return { success: false, error: 'Not authenticated' };

  const res = await apiFetch(`/api/${userId}/tasks/${id}`);
  if (!res.success) return { success: false, error: res.error };

  const raw = res.data?.data as Record<string, unknown> | undefined;
  return { success: true, data: raw ? mapTask(raw) : undefined };
}
