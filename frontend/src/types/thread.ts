import type { EmailMessage } from './chat';

export type ThreadDecision = {
  decision: string;
  by: string;
  date: string;
};

export type Thread = {
  thread_id: number;
  emails: EmailMessage[];
  project_name: string | null;
  client_name: string | null;
  category: string | null;
  summary: string | null;
  decisions: ThreadDecision[];
  started_at: string | null;
  last_message_at: string | null;
};

export type LimitedResponse<T> = {
  offset: number;
  limit: number;
  total_count: number;
  content: T[];
};

export type GroupedThreadResponse = Record<string, Thread[]>;

export const SearchBy = {
  PROJECTS: "project_name",
  CLIENTS: "client_name",
  CATEGORY: "category",
} as const;

export type SearchBy = typeof SearchBy[keyof typeof SearchBy];

export type ThreadGrouped = {
  thread_id: number;
  content: any;
};
