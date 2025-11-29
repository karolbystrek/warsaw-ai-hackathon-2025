export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:4000';

export const API_ENDPOINTS = {
  HEALTH_CHECK: `${API_BASE_URL}/health`,
  
  MAIL: {
    BASE: `${API_BASE_URL}/mail`,
    UPLOAD: `${API_BASE_URL}/mail/upload`,
    GET_BY_ID: (id: string) => `${API_BASE_URL}/mail/${id}`,
    GET_BY_THREAD_ID: (threadId: string) => `${API_BASE_URL}/mail/thread/${threadId}`,
    GET_ALL: `${API_BASE_URL}/mail`,
  },

  CHAT: {
    BASE: `${API_BASE_URL}/chat`,
    SEND_MESSAGE: `${API_BASE_URL}/chat/message`,
    GET_HISTORY: (conversationId: string) => `${API_BASE_URL}/chat/${conversationId}/history`,
  },
} as const;

export type ApiEndpoints = typeof API_ENDPOINTS;
