import { useCallback, useRef, useState } from 'react';
import type { DeckSlide, DeckSlideState, SlidesHistoryItem, SlideSSEEvent, SlideStep, ThemeId } from '../types';

export interface SlideState {
  step: SlideStep;
  topic: string;
  sourceMarkdown: string;
  researchId: string | null;
  slides: DeckSlide[];
  slideStates: Record<string, DeckSlideState>;
  activeSlideId: string | null;
  selectedTheme: ThemeId;
  error: string | null;
}

const INITIAL_STATE: SlideState = {
  step: 'idle',
  topic: '',
  sourceMarkdown: '',
  researchId: null,
  slides: [],
  slideStates: {},
  activeSlideId: null,
  selectedTheme: 'corporate',
  error: null,
};

export function useSlides() {
  const [state, setState] = useState<SlideState>(INITIAL_STATE);
  const stateRef = useRef(state);
  stateRef.current = state;
  const historyIdRef = useRef<string | null>(null);

  // ── Step 1: plan slides from paper content ─────────────────────────────────
  const planSlides = useCallback(async (topic: string, markdown: string, researchId?: string) => {
    setState((s) => ({ ...s, step: 'planning', topic, sourceMarkdown: markdown, researchId: researchId ?? null, error: null }));
    try {
      const res = await fetch('/api/slides/plan', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ topic, markdown_content: markdown }),
      });
      if (!res.ok) throw new Error(`Plan request failed: ${res.status}`);
      const data = await res.json();
      setState((s) => ({ ...s, step: 'editing', slides: data.slides }));
    } catch (err) {
      setState((s) => ({
        ...s,
        step: 'idle',
        error: err instanceof Error ? err.message : String(err),
      }));
    }
  }, []);

  // ── Step 2: user edits slide plan ──────────────────────────────────────────
  const updateSlides = useCallback((slides: DeckSlide[]) => {
    setState((s) => ({ ...s, slides }));
  }, []);

  const setTheme = useCallback((theme: ThemeId) => {
    setState((s) => ({ ...s, selectedTheme: theme }));
  }, []);

  // ── Step 3: generate slide content ─────────────────────────────────────────
  const startGeneration = useCallback(async () => {
    const { topic, slides } = stateRef.current;

    const slideStates: Record<string, DeckSlideState> = {};
    for (const slide of slides) {
      slideStates[slide.id] = { bullets: [], speaker_notes: '', status: 'pending' };
    }

    setState((s) => ({
      ...s,
      step: 'generating',
      slideStates,
      activeSlideId: null,
      error: null,
    }));

    try {
      const res = await fetch('/api/slides/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ topic, slides }),
      });
      if (!res.ok) throw new Error(`Generate request failed: ${res.status}`);
      if (!res.body) throw new Error('No response body');

      const reader = res.body.getReader();
      const decoder = new TextDecoder();
      let buffer = '';

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });

        const lines = buffer.split('\n');
        buffer = lines.pop() ?? '';

        for (const line of lines) {
          if (!line.startsWith('data: ')) continue;
          let event: SlideSSEEvent;
          try {
            event = JSON.parse(line.slice(6));
          } catch {
            continue;
          }

          if (event.type === 'slide_start') {
            setState((s) => ({
              ...s,
              activeSlideId: event.slide_id,
              slideStates: {
                ...s.slideStates,
                [event.slide_id]: { bullets: [], speaker_notes: '', status: 'generating' },
              },
            }));
          } else if (event.type === 'slide_content') {
            setState((s) => ({
              ...s,
              slideStates: {
                ...s.slideStates,
                [event.slide_id]: {
                  bullets: event.bullets,
                  speaker_notes: event.speaker_notes,
                  status: 'generating',
                },
              },
            }));
          } else if (event.type === 'slide_done') {
            setState((s) => ({
              ...s,
              slideStates: {
                ...s.slideStates,
                [event.slide_id]: {
                  ...s.slideStates[event.slide_id],
                  status: 'done',
                },
              },
            }));
          } else if (event.type === 'error') {
            setState((s) => ({ ...s, error: event.message }));
          } else if (event.type === 'done') {
            setState((s) => ({ ...s, step: 'complete', activeSlideId: null }));
            // Auto-save to history
            try {
              const s = stateRef.current;
              const slideStates: Record<string, { bullets: string[]; speaker_notes: string }> = {};
              for (const [id, ss] of Object.entries(s.slideStates)) {
                slideStates[id] = { bullets: ss.bullets, speaker_notes: ss.speaker_notes };
              }
              const res = await fetch('/api/history/slides', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                  id: historyIdRef.current ?? undefined,
                  topic: s.topic,
                  source_markdown: s.sourceMarkdown,
                  slides: s.slides,
                  slide_states: slideStates,
                  selected_theme: s.selectedTheme,
                  research_id: s.researchId ?? undefined,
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
          }
        }
      }
    } catch (err) {
      setState((s) => ({
        ...s,
        step: 'editing',
        error: err instanceof Error ? err.message : String(err),
      }));
    }
  }, []);

  const reset = useCallback(() => {
    setState(INITIAL_STATE);
    historyIdRef.current = null;
  }, []);

  const loadFromHistory = useCallback((item: SlidesHistoryItem) => {
    const slideStates: Record<string, DeckSlideState> = {};
    for (const slide of item.slides) {
      const ss = item.slide_states[slide.id];
      slideStates[slide.id] = {
        bullets: ss?.bullets ?? [],
        speaker_notes: ss?.speaker_notes ?? '',
        status: 'done',
      };
    }
    setState({
      step: 'complete',
      topic: item.topic,
      sourceMarkdown: item.source_markdown,
      researchId: item.research_id ?? null,
      slides: item.slides,
      slideStates,
      activeSlideId: null,
      selectedTheme: item.selected_theme,
      error: null,
    });
    historyIdRef.current = item.id;
  }, []);

  const rebuild = useCallback(() => {
    const { topic, sourceMarkdown, researchId } = stateRef.current;
    planSlides(topic, sourceMarkdown, researchId ?? undefined);
  }, [planSlides]);

  return { state, planSlides, updateSlides, setTheme, startGeneration, reset, rebuild, loadFromHistory };
}
