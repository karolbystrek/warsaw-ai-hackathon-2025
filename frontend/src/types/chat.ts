export type Citation = {
  source_file: string;
  exact_quote: string;
  explanation: string;
  thread_id: string;
};

export type EmailMessage = {
  id: number;
  thread_id: number;
  from_address: string;
  to_address: string;
  cc_addresses?: string;
  date: string;
  topic?: string;
  content?: string;
  processed: boolean;
};

export type Thread = {
  thread_id: number;
  emails: EmailMessage[];
};

export type Message = {
  role: 'user' | 'assistant';
  content: string;
  citations?: Citation[];
  threads?: Thread[];
};
