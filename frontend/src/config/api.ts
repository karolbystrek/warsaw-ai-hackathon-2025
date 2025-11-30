export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:4000';

export const API_ENDPOINTS = {
  HEALTH_CHECK: `${API_BASE_URL}/health`,
  
  MAIL: {
    UPLOAD: `${API_BASE_URL}/mails`,
    UPLOAD_STATUS: `${API_BASE_URL}/mails/status`,
    GET_BY_ID: (id: string) => `${API_BASE_URL}/mails/${id}`,
    GET_BY_THREAD_ID: (threadId: string) => `${API_BASE_URL}/mails/thread/${threadId}`,
    GET_ALL: `${API_BASE_URL}/mails`,
  },

  THREAD: {
    GET_BY_ID: (threadId: string) => `${API_BASE_URL}/threads/${threadId}`,
    GET_ALL: `${API_BASE_URL}/threads`,
    GET_GROUPED: `${API_BASE_URL}/threads/grouped`,
    GET_CATEGORIES: `${API_BASE_URL}/grouped/categories`,
    GET_GROUPED_ITEMS: `${API_BASE_URL}/grouped`,
    GET_THREAD: `${API_BASE_URL}/threads`,
  },

  CHAT: {
    SEND_MESSAGE: `${API_BASE_URL}/chat`,
    ASK: `${API_BASE_URL}/api/chat/ask`,
    PROJECT_SUMMARY: `${API_BASE_URL}/api/chat/project-summary`,
    // GET_HISTORY: (conversationId: string) => `${API_BASE_URL}/chat/${conversationId}/history`,
  },
} as const;

export type ApiEndpoints = typeof API_ENDPOINTS;
