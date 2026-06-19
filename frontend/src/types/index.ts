export type Role = 'user' | 'assistant';

export interface ToolCall {
  id: string;
  name: string;
  label: string;
  tag: 'database' | 'vector' | 'web' | 'unknown';
  arguments: Record<string, unknown>;
  result?: string;
}

export interface Message {
  id: string;
  role: Role;
  content: string;
  toolCalls?: ToolCall[];
  isStreaming?: boolean;
}

export type SSEEvent =
  | { type: 'thread'; thread_id: string }
  | {
      type: 'tool_call_start';
      tool_call_id: string;
      tool_name: string;
      tool_label: string;
      tool_tag: string;
      arguments: Record<string, unknown>;
    }
  | { type: 'tool_result'; tool_call_id: string; tool_name: string; result: string }
  | { type: 'text_delta'; content: string }
  | { type: 'error'; message: string }
  | { type: 'done' };

// ── Research paper types ──────────────────────────────────────────────────────
// (removed)

// ── Source status ─────────────────────────────────────────────────────────────

export interface SourceStatus {
  genie: {
    connected: boolean;
    space_id?: string;
    title?: string;
    error?: string;
  };
  vector: {
    connected: boolean;
    index?: string;
    status?: boolean;
    error?: string;
  };
  websearch: {
    connected: boolean;
    provider?: string;
  };
}

// ── History types ─────────────────────────────────────────────────────────────

export type HistoryItemType = 'chat';

export interface HistorySummary {
  id: string;
  type: HistoryItemType;
  title: string;
  created_at: string;
  updated_at: string;
}

export interface ChatHistoryItem extends HistorySummary {
  type: 'chat';
  thread_id: string;
  messages: { role: string; content: string }[];
}

