import { useEffect } from 'react';
import { useResearch } from '../../hooks/useResearch';
import { TopicInput } from './TopicInput';
import { PlanEditor } from './PlanEditor';
import { PaperView } from './PaperView';
import type { ResearchHistoryItem } from '../../types';

interface Props {
  onBuildSlides?: (topic: string, markdown: string, researchId?: string) => void;
  loadItem?: ResearchHistoryItem | null;
}

export function ResearchPage({ onBuildSlides, loadItem }: Props) {
  const { state, submitTopic, updatePlan, startGeneration, reset, loadFromHistory, historyIdRef } = useResearch();

  const handleBuildSlides = onBuildSlides
    ? (topic: string, markdown: string) =>
        onBuildSlides(topic, markdown, historyIdRef.current ?? undefined)
    : undefined;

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

      {(state.step === 'idle' || state.step === 'planning') && (
        <TopicInput onSubmit={submitTopic} isLoading={state.step === 'planning'} />
      )}

      {state.step === 'editing' && (
        <PlanEditor
          topic={state.topic}
          sections={state.plan}
          onChange={updatePlan}
          onGenerate={startGeneration}
        />
      )}

      {(state.step === 'generating' || state.step === 'complete') && (
        <PaperView
          topic={state.topic}
          sections={state.plan}
          sectionStates={state.sectionStates}
          activeSectionId={state.activeSectionId}
          synthesisContent={state.synthesisContent}
          isReviewing={state.isReviewing}
          isComplete={state.step === 'complete'}
          onReset={reset}
          onBuildSlides={handleBuildSlides}
        />
      )}
    </div>
  );
}
