import { useEffect } from 'react';
import { useSlides } from '../../hooks/useSlides';
import { SlideEditor } from './SlideEditor';
import { DeckView } from './DeckView';
import type { SlidesHistoryItem } from '../../types';

interface Props {
  sourceContent?: { topic: string; markdown: string; researchId?: string } | null;
  onMounted?: () => void;
  loadItem?: SlidesHistoryItem | null;
}

export function SlidesPage({ sourceContent, onMounted, loadItem }: Props) {
  const { state, planSlides, updateSlides, setTheme, startGeneration, reset, rebuild, loadFromHistory } = useSlides();

  // Auto-start planning when source content is provided
  useEffect(() => {
    if (sourceContent && state.step === 'idle') {
      planSlides(sourceContent.topic, sourceContent.markdown, sourceContent.researchId);
      onMounted?.();
    }
  }, [sourceContent]); // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    if (loadItem) loadFromHistory(loadItem);
  }, [loadItem]); // eslint-disable-line react-hooks/exhaustive-deps

  return (
    <div className="flex flex-1 flex-col overflow-hidden">
      {/* Error banner */}
      {state.error && (
        <div className="shrink-0 border-b border-red-800/60 bg-red-950/40 px-5 py-2 text-xs text-red-400">
          Error: {state.error}
        </div>
      )}

      {/* Idle with no source — prompt user to go generate a paper first */}
      {state.step === 'idle' && !sourceContent && (
        <div className="flex flex-1 items-center justify-center">
          <div className="max-w-sm text-center space-y-3">
            <p className="text-sm font-medium text-slate-300">No paper loaded</p>
            <p className="text-xs text-slate-500">
              Complete a research paper and click <span className="text-indigo-400 font-medium">Build Slides</span> to
              generate a presentation from it.
            </p>
          </div>
        </div>
      )}

      {/* Planning spinner */}
      {state.step === 'planning' && (
        <div className="flex flex-1 items-center justify-center">
          <div className="flex flex-col items-center gap-3">
            <div className="h-6 w-6 animate-spin rounded-full border-2 border-indigo-500 border-t-transparent" />
            <p className="text-xs text-slate-400">Planning slide structure…</p>
          </div>
        </div>
      )}

      {state.step === 'editing' && (
        <SlideEditor
          topic={state.topic}
          slides={state.slides}
          selectedTheme={state.selectedTheme}
          onChange={updateSlides}
          onThemeChange={setTheme}
          onGenerate={startGeneration}
        />
      )}

      {(state.step === 'generating' || state.step === 'complete') && (
        <DeckView
          topic={state.topic}
          slides={state.slides}
          slideStates={state.slideStates}
          activeSlideId={state.activeSlideId}
          selectedTheme={state.selectedTheme}
          isComplete={state.step === 'complete'}
          onReset={state.sourceMarkdown ? rebuild : reset}
        />
      )}
    </div>
  );
}
