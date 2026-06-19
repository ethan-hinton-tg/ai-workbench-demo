import { useRef, useState } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { CheckCircle2, Circle, ChevronDown, ChevronRight, ClipboardCopy, Download, Layers, Loader2, RotateCcw, Sparkles } from 'lucide-react';
import { cn, normalizeMarkdownParagraphs } from '../../lib/utils';
import { ToolCallCard } from '../ToolCallCard';
import type { ResearchSection, ResearchSectionState } from '../../types';

// ── Thinking block ────────────────────────────────────────────────────────────

function ThinkingBlock({ content, isStreaming }: { content: string; isStreaming: boolean }) {
  const [open, setOpen] = useState(false);
  return (
    <div className="rounded-lg border border-slate-700/40 bg-slate-900/30 text-xs">
      <button
        onClick={() => setOpen((v) => !v)}
        className="flex w-full items-center gap-2 px-3 py-2 text-left text-slate-500 hover:text-slate-400 transition-colors"
      >
        {isStreaming ? (
          <Loader2 size={12} className="shrink-0 animate-spin text-slate-600" />
        ) : open ? (
          <ChevronDown size={12} className="shrink-0" />
        ) : (
          <ChevronRight size={12} className="shrink-0" />
        )}
        <span className="font-medium italic">Reasoning</span>
      </button>
      {open && (
        <p className="px-3 pb-2.5 text-slate-500 italic leading-relaxed whitespace-pre-wrap border-t border-slate-800/60 pt-2">
          {content}
        </p>
      )}
    </div>
  );
}

// ── Progress sidebar ──────────────────────────────────────────────────────────

interface SectionNavProps {
  sections: ResearchSection[];
  sectionStates: Record<string, ResearchSectionState>;
  activeSectionId: string | null;
  isReviewing: boolean;
}

function SectionNav({ sections, sectionStates, activeSectionId, isReviewing }: SectionNavProps) {
  return (
    <aside className="w-52 shrink-0 border-r border-slate-800 overflow-y-auto py-5 px-3">
      <p className="mb-3 px-2 text-xs font-semibold uppercase tracking-wider text-slate-600">
        Sections
      </p>
      <ol className="space-y-1">
        {sections.map((sec) => {
          const st = sectionStates[sec.id];
          const isActive = activeSectionId === sec.id;
          const isDone = st?.status === 'done';
          return (
            <li
              key={sec.id}
              className={cn(
                'flex items-center gap-2 rounded-lg px-2 py-1.5 text-xs transition',
                isActive && 'bg-indigo-600/15 text-indigo-300',
                isDone && !isActive && 'text-slate-400',
                !isDone && !isActive && 'text-slate-600',
              )}
            >
              {isDone ? (
                <CheckCircle2 size={13} className="shrink-0 text-emerald-500" />
              ) : isActive ? (
                <Loader2 size={13} className="shrink-0 animate-spin text-indigo-400" />
              ) : (
                <Circle size={13} className="shrink-0" />
              )}
              <span className="line-clamp-2 leading-tight">{sec.title}</span>
            </li>
          );
        })}

        {/* Review / synthesis row */}
        <li
          className={cn(
            'flex items-center gap-2 rounded-lg px-2 py-1.5 text-xs transition',
            isReviewing && 'bg-amber-600/10 text-amber-300',
            !isReviewing && 'text-slate-600',
          )}
        >
          {isReviewing ? (
            <Loader2 size={13} className="shrink-0 animate-spin text-amber-400" />
          ) : (
            <Sparkles size={13} className="shrink-0" />
          )}
          Key Takeaways
        </li>
      </ol>
    </aside>
  );
}

// ── Streaming generation view ─────────────────────────────────────────────────

interface GeneratingViewProps {
  topic: string;
  sections: ResearchSection[];
  sectionStates: Record<string, ResearchSectionState>;
  activeSectionId: string | null;
  synthesisContent: string;
  isReviewing: boolean;
}

function GeneratingView({
  topic,
  sections,
  sectionStates,
  activeSectionId,
  synthesisContent,
  isReviewing,
}: GeneratingViewProps) {
  const totalDone = sections.filter((s) => sectionStates[s.id]?.status === 'done').length;
  const progressPct = Math.round((totalDone / sections.length) * 100);

  return (
    <div className="flex flex-1 overflow-hidden">
      <SectionNav
        sections={sections}
        sectionStates={sectionStates}
        activeSectionId={activeSectionId}
        isReviewing={isReviewing}
      />

      <div className="flex flex-1 flex-col overflow-hidden">
        {/* Progress bar */}
        <div className="shrink-0 border-b border-slate-800 px-5 py-3">
          <div className="mb-1.5 flex items-center justify-between text-xs">
            <span className="text-slate-400">
              {isReviewing
                ? 'Writing final synthesis…'
                : activeSectionId
                ? `Writing: ${sections.find((s) => s.id === activeSectionId)?.title ?? ''}`
                : `Preparing…`}
            </span>
            <span className="text-slate-500">{totalDone}/{sections.length} sections</span>
          </div>
          <div className="h-1 w-full overflow-hidden rounded-full bg-slate-800">
            <div
              className="h-full rounded-full bg-indigo-500 transition-all duration-500"
              style={{ width: `${progressPct}%` }}
            />
          </div>
        </div>

        {/* Scrollable content */}
        <div className="flex-1 overflow-y-auto px-6 py-5 space-y-8">
          <h1 className="text-lg font-semibold text-slate-200">{topic}</h1>

          {sections.map((sec) => {
            const st = sectionStates[sec.id];
            const isActive = activeSectionId === sec.id;
            if (!st || (st.status === 'pending' && !isActive)) return null;

            return (
              <div key={sec.id} className="space-y-3">
                <h2 className="flex items-center gap-2 text-sm font-semibold text-slate-300">
                  {st.status === 'done' ? (
                    <CheckCircle2 size={14} className="text-emerald-500" />
                  ) : (
                    <Loader2 size={14} className="animate-spin text-indigo-400" />
                  )}
                  {sec.title}
                </h2>

                {/* Thinking block */}
                {st.thinkingContent && (
                  <ThinkingBlock
                    content={st.thinkingContent}
                    isStreaming={isActive && !st.toolCalls.some((tc) => tc.result === undefined) && !st.content}
                  />
                )}

                {/* Tool calls */}
                {st.toolCalls.length > 0 && (
                  <div className="space-y-1.5">
                    {st.toolCalls.map((tc) => (
                      <ToolCallCard key={tc.id} toolCall={tc} />
                    ))}
                  </div>
                )}

                {/* Section text */}
                {st.content && (
                  <div className={cn('prose prose-sm prose-invert max-w-none', isActive && 'typing-cursor')}>
                    <ReactMarkdown remarkPlugins={[remarkGfm]}>
                      {normalizeMarkdownParagraphs(st.content)}
                    </ReactMarkdown>
                  </div>
                )}
              </div>
            );
          })}

          {/* Synthesis streaming */}
          {(isReviewing || synthesisContent) && (
            <div className="space-y-3">
              <h2 className="flex items-center gap-2 text-sm font-semibold text-amber-300">
                {isReviewing ? (
                  <Loader2 size={14} className="animate-spin" />
                ) : (
                  <Sparkles size={14} />
                )}
                Key Takeaways & Synthesis
              </h2>
              {synthesisContent && (
                <div className={cn('prose prose-sm prose-invert max-w-none', isReviewing && 'typing-cursor')}>
                  <ReactMarkdown remarkPlugins={[remarkGfm]}>
                    {normalizeMarkdownParagraphs(synthesisContent)}
                  </ReactMarkdown>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

// ── Final paper view ──────────────────────────────────────────────────────────

interface FinalPaperProps {
  topic: string;
  sections: ResearchSection[];
  sectionStates: Record<string, ResearchSectionState>;
  synthesisContent: string;
  onReset: () => void;
  onBuildSlides?: (topic: string, markdown: string) => void;
}

function FinalPaper({ topic, sections, sectionStates, synthesisContent, onReset, onBuildSlides }: FinalPaperProps) {
  const paperRef = useRef<HTMLDivElement>(null);

  // Assemble markdown for copy / download
  const fullMarkdown = [
    `# ${topic}\n`,
    ...sections.map((sec) => {
      const content = sectionStates[sec.id]?.content ?? '';
      return `## ${sec.title}\n\n${content}`;
    }),
    synthesisContent ? `## Key Takeaways & Synthesis\n\n${synthesisContent}` : '',
  ]
    .filter(Boolean)
    .join('\n\n---\n\n');

  const copyToClipboard = async () => {
    try {
      await navigator.clipboard.writeText(fullMarkdown);
    } catch {
      // Fallback for browsers without clipboard API
      const ta = document.createElement('textarea');
      ta.value = fullMarkdown;
      document.body.appendChild(ta);
      ta.select();
      document.execCommand('copy');
      document.body.removeChild(ta);
    }
  };

  const downloadPdf = () => {
    window.print();
  };

  return (
    <div className="flex flex-1 flex-col overflow-hidden">
      {/* Action bar */}
      <div className="shrink-0 flex items-center justify-between border-b border-slate-800 bg-slate-950/80 px-6 py-3">
        <span className="text-xs text-slate-500">Paper complete</span>
        <div className="flex items-center gap-2">
          <button
            onClick={onReset}
            className="flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs text-slate-400 transition hover:bg-slate-800 hover:text-slate-200"
          >
            <RotateCcw size={12} />
            New paper
          </button>
          <button
            onClick={copyToClipboard}
            className="flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-800/50 px-3 py-1.5 text-xs text-slate-300 transition hover:border-slate-600 hover:text-white"
          >
            <ClipboardCopy size={12} />
            Copy
          </button>
          <button
            onClick={downloadPdf}
            className="flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-800/50 px-3 py-1.5 text-xs text-slate-300 transition hover:border-slate-600 hover:text-white"
          >
            <Download size={12} />
            Download PDF
          </button>
          {onBuildSlides && (
            <button
              onClick={() => onBuildSlides(topic, fullMarkdown)}
              className="flex items-center gap-1.5 rounded-lg bg-indigo-600 px-3 py-1.5 text-xs font-medium text-white transition hover:bg-indigo-500"
            >
              <Layers size={12} />
              Build Slides
            </button>
          )}
        </div>
      </div>

      {/* Rendered paper */}
      <div className="flex-1 overflow-y-auto">
        <div
          id="research-paper-print"
          ref={paperRef}
          className="mx-auto max-w-3xl px-8 py-10"
        >
          <h1 className="mb-8 text-2xl font-bold text-slate-100 print:text-black">{topic}</h1>

          {sections.map((sec, idx) => {
            const content = sectionStates[sec.id]?.content ?? '';
            return (
              <div key={sec.id} className="mb-10">
                <h2 className="mb-4 text-lg font-semibold text-slate-200 print:text-black">
                  {idx + 1}. {sec.title}
                </h2>
                <div className="prose prose-sm prose-invert max-w-none print:prose-slate">
                  <ReactMarkdown remarkPlugins={[remarkGfm]}>{content}</ReactMarkdown>
                </div>
              </div>
            );
          })}

          {synthesisContent && (
            <div className="mb-10">
              <h2 className="mb-4 flex items-center gap-2 text-lg font-semibold text-amber-300 print:text-black">
                <Sparkles size={16} className="print:hidden" />
                Key Takeaways & Synthesis
              </h2>
              <div className="prose prose-sm prose-invert max-w-none print:prose-slate">
                <ReactMarkdown remarkPlugins={[remarkGfm]}>{synthesisContent}</ReactMarkdown>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

// ── Public component ──────────────────────────────────────────────────────────

interface Props {
  topic: string;
  sections: ResearchSection[];
  sectionStates: Record<string, ResearchSectionState>;
  activeSectionId: string | null;
  synthesisContent: string;
  isReviewing: boolean;
  isComplete: boolean;
  onReset: () => void;
  onBuildSlides?: (topic: string, markdown: string) => void;
}

export function PaperView({
  topic,
  sections,
  sectionStates,
  activeSectionId,
  synthesisContent,
  isReviewing,
  isComplete,
  onReset,
  onBuildSlides,
}: Props) {
  if (isComplete) {
    return (
      <FinalPaper
        topic={topic}
        sections={sections}
        sectionStates={sectionStates}
        synthesisContent={synthesisContent}
        onReset={onReset}
        onBuildSlides={onBuildSlides}
      />
    );
  }

  return (
    <GeneratingView
      topic={topic}
      sections={sections}
      sectionStates={sectionStates}
      activeSectionId={activeSectionId}
      synthesisContent={synthesisContent}
      isReviewing={isReviewing}
    />
  );
}
