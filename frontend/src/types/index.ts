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

export interface ResearchSection {
  id: string;
  title: string;
  description: string;
  enabled_tools: string[];
}

export type ResearchStep = 'idle' | 'planning' | 'editing' | 'generating' | 'complete';

export interface ResearchSectionState {
  content: string;
  thinkingContent: string;
  toolCalls: ToolCall[];
  status: 'pending' | 'generating' | 'done';
}

export type ResearchSSEEvent =
  | { type: 'section_start'; section_id: string; section_title: string; section_index: number; total_sections: number }
  | { type: 'text_delta'; content: string }
  | { type: 'thinking_delta'; content: string }
  | { type: 'tool_call_start'; tool_call_id: string; tool_name: string; tool_label: string; tool_tag: string; arguments: Record<string, unknown> }
  | { type: 'tool_result'; tool_call_id: string; tool_name: string; result: string }
  | { type: 'section_done'; section_id: string }
  | { type: 'review_start' }
  | { type: 'error'; message: string }
  | { type: 'done' };

// ── Slide deck types ──────────────────────────────────────────────────────────

export type SlideType = 'title' | 'content' | 'section' | 'summary';

export interface DeckSlide {
  id: string;
  title: string;
  description: string;
  slide_type: SlideType;
}

export type SlideStep = 'idle' | 'planning' | 'editing' | 'generating' | 'complete';

export type ThemeId = 'corporate' | 'dark' | 'emerald' | 'minimal';

export interface DeckSlideState {
  bullets: string[];
  speaker_notes: string;
  status: 'pending' | 'generating' | 'done';
}

export type SlideSSEEvent =
  | { type: 'slide_start'; slide_id: string; slide_title: string; slide_index: number; total_slides: number }
  | { type: 'slide_content'; slide_id: string; bullets: string[]; speaker_notes: string }
  | { type: 'slide_done'; slide_id: string }
  | { type: 'error'; message: string }
  | { type: 'done' };

// ── Source status ─────────────────────────────────────────────────────────────

export interface SourceStatus {
  sql: {
    connected: boolean;
    tables?: number;
    order_count?: number;
    customer_count?: number;
    error?: string;
  };
  vector: {
    connected: boolean;
    document_count?: number;
    error?: string;
  };
  websearch: {
    connected: boolean;
    provider?: string;
  };
}

// ── History types ─────────────────────────────────────────────────────────────

export type HistoryItemType = 'chat' | 'research' | 'slides';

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

export interface ResearchHistoryItem extends HistorySummary {
  type: 'research';
  topic: string;
  plan: ResearchSection[];
  section_contents: Record<string, string>;
  synthesis_content: string;
}

export interface SlidesHistoryItem extends HistorySummary {
  type: 'slides';
  topic: string;
  source_markdown: string;
  slides: DeckSlide[];
  slide_states: Record<string, { bullets: string[]; speaker_notes: string }>;
  selected_theme: ThemeId;
  research_id?: string;
}
