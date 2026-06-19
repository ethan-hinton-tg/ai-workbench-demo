import { useCallback, useRef, useState } from 'react';
import type {
  ResearchHistoryItem,
  ResearchSection,
  ResearchSectionState,
  ResearchSSEEvent,
  ResearchStep,
  ToolCall,
} from '../types';

export interface ResearchState {
  step: ResearchStep;
  topic: string;
  plan: ResearchSection[];
  /** Map of section id → generation state */
  sectionStates: Record<string, ResearchSectionState>;
  /** Currently-active section id during generation */
  activeSectionId: string | null;
  /** Synthesis / review content */
  synthesisContent: string;
  /** True while the review step is streaming */
  isReviewing: boolean;
  error: string | null;
}

const INITIAL_STATE: ResearchState = {
  step: 'idle',
  topic: '',
  plan: [],
  sectionStates: {},
  activeSectionId: null,
  synthesisContent: '',
  isReviewing: false,
  error: null,
};

export function useResearch() {
  const [state, setState] = useState<ResearchState>(INITIAL_STATE);
  const stateRef = useRef(state);
  stateRef.current = state;
  const historyIdRef = useRef<string | null>(null);

  // ── Step 1: fetch plan from backend ────────────────────────────────────────
  const submitTopic = useCallback(async (topic: string) => {
    setState((s) => ({ ...s, step: 'planning', topic, error: null }));
    try {
      const res = await fetch('/api/research/plan', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ topic }),
      });
      if (!res.ok) throw new Error(`Plan request failed: ${res.status}`);
      const data = await res.json();
      setState((s) => ({ ...s, step: 'editing', plan: data.sections }));
    } catch (err) {
      setState((s) => ({
        ...s,
        step: 'idle',
        error: err instanceof Error ? err.message : String(err),
      }));
    }
  }, []);

  // ── Step 2: user edits plan (handled by UI, forwarded here) ────────────────
  const updatePlan = useCallback((sections: ResearchSection[]) => {
    setState((s) => ({ ...s, plan: sections }));
  }, []);

  // ── Step 3: generate paper section by section ───────────────────────────────
  const startGeneration = useCallback(async () => {
    const { topic, plan } = stateRef.current;

    // Initialise section states
    const sectionStates: Record<string, ResearchSectionState> = {};
    for (const sec of plan) {
      sectionStates[sec.id] = { content: '', thinkingContent: '', toolCalls: [], status: 'pending' };
    }

    setState((s) => ({
      ...s,
      step: 'generating',
      sectionStates,
      activeSectionId: null,
      synthesisContent: '',
      isReviewing: false,
      error: null,
    }));

    try {
      const response = await fetch('/api/research/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ topic, sections: plan }),
      });
      if (!response.ok) throw new Error(`Generate request failed: ${response.status}`);
      if (!response.body) throw new Error('No response body');

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = '';
      let currentSectionId: string | null = null;
      let pendingSeparator = false;

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });

        const lines = buffer.split('\n');
        buffer = lines.pop() ?? '';

        for (const line of lines) {
          if (!line.startsWith('data: ')) continue;
          let event: ResearchSSEEvent;
          try {
            event = JSON.parse(line.slice(6));
          } catch {
            continue;
          }

          switch (event.type) {
            case 'section_start': {
              currentSectionId = event.section_id;
              pendingSeparator = false;
              setState((s) => ({
                ...s,
                activeSectionId: event.section_id,
                sectionStates: {
                  ...s.sectionStates,
                  [event.section_id]: {
                    ...(s.sectionStates[event.section_id] ?? { content: '', thinkingContent: '', toolCalls: [] }),
                    status: 'generating',
                  },
                },
              }));
              break;
            }

            case 'thinking_delta': {
              if (currentSectionId) {
                const sid = currentSectionId;
                setState((s) => ({
                  ...s,
                  sectionStates: {
                    ...s.sectionStates,
                    [sid]: {
                      ...s.sectionStates[sid],
                      thinkingContent: s.sectionStates[sid].thinkingContent + event.content,
                    },
                  },
                }));
              }
              break;
            }

            case 'text_delta': {
              const prefix = pendingSeparator ? '\n\n' : '';
              pendingSeparator = false;
              const delta = prefix + event.content;
              if (stateRef.current.isReviewing) {
                setState((s) => ({ ...s, synthesisContent: s.synthesisContent + delta }));
              } else if (currentSectionId) {
                const sid = currentSectionId;
                setState((s) => ({
                  ...s,
                  sectionStates: {
                    ...s.sectionStates,
                    [sid]: {
                      ...s.sectionStates[sid],
                      content: s.sectionStates[sid].content + delta,
                    },
                  },
                }));
              }
              break;
            }

            case 'tool_call_start': {
              if (currentSectionId) {
                const tc: ToolCall = {
                  id: event.tool_call_id,
                  name: event.tool_name,
                  label: event.tool_label,
                  tag: event.tool_tag as ToolCall['tag'],
                  arguments: event.arguments,
                };
                const sid = currentSectionId;
                setState((s) => ({
                  ...s,
                  sectionStates: {
                    ...s.sectionStates,
                    [sid]: {
                      ...s.sectionStates[sid],
                      toolCalls: [...s.sectionStates[sid].toolCalls, tc],
                    },
                  },
                }));
              }
              break;
            }

            case 'tool_result': {
              pendingSeparator = true;
              if (currentSectionId) {
                const sid = currentSectionId;
                setState((s) => ({
                  ...s,
                  sectionStates: {
                    ...s.sectionStates,
                    [sid]: {
                      ...s.sectionStates[sid],
                      toolCalls: s.sectionStates[sid].toolCalls.map((tc) =>
                        tc.id === event.tool_call_id ? { ...tc, result: event.result } : tc,
                      ),
                    },
                  },
                }));
              }
              break;
            }

            case 'section_done': {
              setState((s) => ({
                ...s,
                sectionStates: {
                  ...s.sectionStates,
                  [event.section_id]: {
                    ...s.sectionStates[event.section_id],
                    status: 'done',
                  },
                },
              }));
              break;
            }

            case 'review_start': {
              setState((s) => ({ ...s, isReviewing: true, activeSectionId: null }));
              break;
            }

            case 'done': {
              setState((s) => ({ ...s, step: 'complete', isReviewing: false }));
              // Auto-save to history
              try {
                const s = stateRef.current;
                const sectionContents: Record<string, string> = {};
                for (const [id, sec] of Object.entries(s.sectionStates)) {
                  sectionContents[id] = sec.content;
                }
                const res = await fetch('/api/history/research', {
                  method: 'POST',
                  headers: { 'Content-Type': 'application/json' },
                  body: JSON.stringify({
                    id: historyIdRef.current ?? undefined,
                    topic: s.topic,
                    plan: s.plan,
                    section_contents: sectionContents,
                    synthesis_content: s.synthesisContent,
                  }),
                });
                if (res.ok) {
                  const data = await res.json();
                  historyIdRef.current = data.id;
                  window.dispatchEvent(new CustomEvent('ai-history-saved'));
                }
              } catch {
                // Non-fatal
              }
              break;
            }

            case 'error': {
              setState((s) => ({ ...s, error: event.message, step: 'complete', isReviewing: false }));
              break;
            }
          }
        }
      }
    } catch (err) {
      setState((s) => ({
        ...s,
        step: 'complete',
        error: err instanceof Error ? err.message : String(err),
      }));
    }
  }, []);

  const reset = useCallback(() => {
    setState(INITIAL_STATE);
    historyIdRef.current = null;
  }, []);

  const loadFromHistory = useCallback((item: ResearchHistoryItem) => {
    const sectionStates: Record<string, ResearchSectionState> = {};
    for (const sec of item.plan) {
      sectionStates[sec.id] = {
        content: item.section_contents[sec.id] ?? '',
        thinkingContent: '',
        toolCalls: [],
        status: 'done',
      };
    }
    setState({
      step: 'complete',
      topic: item.topic,
      plan: item.plan,
      sectionStates,
      activeSectionId: null,
      synthesisContent: item.synthesis_content,
      isReviewing: false,
      error: null,
    });
    historyIdRef.current = item.id;
  }, []);

  return { state, submitTopic, updatePlan, startGeneration, reset, loadFromHistory, historyIdRef };
}
