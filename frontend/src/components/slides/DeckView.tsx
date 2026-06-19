import { useState } from 'react';
import {
  CheckCircle2,
  Circle,
  Download,
  Loader2,
  RotateCcw,
} from 'lucide-react';
import { cn } from '../../lib/utils';
import { getTheme } from '../../lib/slideThemes';
import { buildPptx } from '../../lib/buildPptx';
import type { DeckSlide, DeckSlideState, ThemeId } from '../../types';

// ── Slide progress sidebar ────────────────────────────────────────────────────

interface SlideNavProps {
  slides: DeckSlide[];
  slideStates: Record<string, DeckSlideState>;
  activeSlideId: string | null;
}

function SlideNav({ slides, slideStates, activeSlideId }: SlideNavProps) {
  return (
    <aside className="w-52 shrink-0 border-r border-slate-800 overflow-y-auto py-5 px-3">
      <p className="mb-3 px-2 text-xs font-semibold uppercase tracking-wider text-slate-600">
        Slides
      </p>
      <ol className="space-y-1">
        {slides.map((slide, idx) => {
          const st = slideStates[slide.id];
          const isActive = activeSlideId === slide.id;
          const isDone = st?.status === 'done';
          return (
            <li
              key={slide.id}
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
              <span className="line-clamp-2 leading-tight">
                <span className="mr-1 font-mono text-slate-600">{idx + 1}.</span>
                {slide.title}
              </span>
            </li>
          );
        })}
      </ol>
    </aside>
  );
}

// ── Generating view ───────────────────────────────────────────────────────────

interface GeneratingViewProps {
  topic: string;
  slides: DeckSlide[];
  slideStates: Record<string, DeckSlideState>;
  activeSlideId: string | null;
}

function GeneratingView({ topic, slides, slideStates, activeSlideId }: GeneratingViewProps) {
  const totalDone = slides.filter((s) => slideStates[s.id]?.status === 'done').length;
  const progressPct = Math.round((totalDone / slides.length) * 100);

  return (
    <div className="flex flex-1 overflow-hidden">
      <SlideNav slides={slides} slideStates={slideStates} activeSlideId={activeSlideId} />

      <div className="flex flex-1 flex-col overflow-hidden">
        {/* Progress bar */}
        <div className="shrink-0 border-b border-slate-800 px-5 py-3">
          <div className="mb-1.5 flex items-center justify-between text-xs">
            <span className="text-slate-400">
              {activeSlideId
                ? `Generating: ${slides.find((s) => s.id === activeSlideId)?.title ?? ''}`
                : 'Preparing…'}
            </span>
            <span className="text-slate-500">{totalDone}/{slides.length} slides</span>
          </div>
          <div className="h-1 w-full overflow-hidden rounded-full bg-slate-800">
            <div
              className="h-full rounded-full bg-indigo-500 transition-all duration-500"
              style={{ width: `${progressPct}%` }}
            />
          </div>
        </div>

        {/* Live slide preview */}
        <div className="flex-1 overflow-y-auto px-6 py-5 space-y-4">
          <h1 className="text-sm font-semibold text-slate-300">{topic}</h1>
          {slides.map((slide) => {
            const st = slideStates[slide.id];
            const isActive = activeSlideId === slide.id;
            if (!st || (st.status === 'pending' && !isActive)) return null;
            return (
              <div key={slide.id} className="rounded-xl border border-slate-800 bg-slate-900/50 p-4 space-y-2">
                <div className="flex items-center gap-2">
                  {st.status === 'done' ? (
                    <CheckCircle2 size={13} className="text-emerald-500 shrink-0" />
                  ) : (
                    <Loader2 size={13} className="animate-spin text-indigo-400 shrink-0" />
                  )}
                  <span className="text-sm font-medium text-slate-200">{slide.title}</span>
                </div>
                {st.bullets.length > 0 && (
                  <ul className="space-y-1 pl-5">
                    {st.bullets.map((b, i) => (
                      <li key={i} className="text-xs text-slate-400 list-disc">{b}</li>
                    ))}
                  </ul>
                )}
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}

// ── Final deck view ───────────────────────────────────────────────────────────

interface FinalDeckProps {
  topic: string;
  slides: DeckSlide[];
  slideStates: Record<string, DeckSlideState>;
  selectedTheme: ThemeId;
  onReset: () => void;
}

function FinalDeck({ topic, slides, slideStates, selectedTheme, onReset }: FinalDeckProps) {
  const [downloading, setDownloading] = useState(false);
  const theme = getTheme(selectedTheme);

  const handleDownload = async () => {
    setDownloading(true);
    try {
      await buildPptx(topic, slides, slideStates, selectedTheme);
    } finally {
      setDownloading(false);
    }
  };

  return (
    <div className="flex flex-1 flex-col overflow-hidden">
      {/* Action bar */}
      <div className="shrink-0 flex items-center justify-between border-b border-slate-800 bg-slate-950/80 px-6 py-3">
        <span className="text-xs text-slate-500">Deck complete — {slides.length} slides</span>
        <div className="flex items-center gap-2">
          <button
            onClick={onReset}
            className="flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs text-slate-400 transition hover:bg-slate-800 hover:text-slate-200"
          >
            <RotateCcw size={12} />
            Rebuild deck
          </button>
          <button
            onClick={handleDownload}
            disabled={downloading}
            className="flex items-center gap-1.5 rounded-lg bg-indigo-600 px-3 py-1.5 text-xs font-medium text-white transition hover:bg-indigo-500 disabled:opacity-60"
          >
            {downloading ? (
              <Loader2 size={12} className="animate-spin" />
            ) : (
              <Download size={12} />
            )}
            Download PPTX
          </button>
        </div>
      </div>

      {/* Slide cards grid */}
      <div className="flex-1 overflow-y-auto px-6 py-6">
        <div className="grid grid-cols-2 gap-4 xl:grid-cols-3">
          {slides.map((slide, idx) => {
            const st = slideStates[slide.id];
            const isTitle = slide.slide_type === 'title';
            const isSection = slide.slide_type === 'section';

            return (
              <div
                key={slide.id}
                className="flex flex-col overflow-hidden rounded-xl border border-slate-800"
                style={{ aspectRatio: '16/9' }}
              >
                {/* Slide header */}
                <div
                  className="shrink-0 px-3 py-2 flex items-center justify-between"
                  style={{ backgroundColor: `#${theme.headerBg}` }}
                >
                  <span
                    className="text-xs font-semibold truncate"
                    style={{ color: `#${theme.headerText}` }}
                  >
                    {isTitle ? slide.title : `${idx + 1}. ${slide.title}`}
                  </span>
                </div>

                {/* Slide body */}
                <div
                  className="flex-1 px-3 py-2 overflow-hidden"
                  style={{ backgroundColor: isTitle || isSection ? `#${theme.headerBg}` : `#${theme.background}` }}
                >
                  {isTitle ? (
                    <p className="text-xs truncate" style={{ color: `#${theme.headerText}`, opacity: 0.75 }}>
                      {st?.bullets[0] ?? ''}
                    </p>
                  ) : st?.bullets && st.bullets.length > 0 ? (
                    <ul className="space-y-0.5">
                      {st.bullets.slice(0, 4).map((b, i) => (
                        <li
                          key={i}
                          className="flex gap-1 text-xs leading-tight truncate"
                          style={{ color: `#${theme.bodyText}` }}
                        >
                          <span style={{ color: `#${theme.accent}` }}>•</span>
                          <span className="truncate">{b}</span>
                        </li>
                      ))}
                      {st.bullets.length > 4 && (
                        <li className="text-xs" style={{ color: `#${theme.slideNumberColor}` }}>
                          +{st.bullets.length - 4} more
                        </li>
                      )}
                    </ul>
                  ) : null}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}

// ── Public component ──────────────────────────────────────────────────────────

interface Props {
  topic: string;
  slides: DeckSlide[];
  slideStates: Record<string, DeckSlideState>;
  activeSlideId: string | null;
  selectedTheme: ThemeId;
  isComplete: boolean;
  onReset: () => void;
}

export function DeckView({
  topic,
  slides,
  slideStates,
  activeSlideId,
  selectedTheme,
  isComplete,
  onReset,
}: Props) {
  if (isComplete) {
    return (
      <FinalDeck
        topic={topic}
        slides={slides}
        slideStates={slideStates}
        selectedTheme={selectedTheme}
        onReset={onReset}
      />
    );
  }

  return (
    <GeneratingView
      topic={topic}
      slides={slides}
      slideStates={slideStates}
      activeSlideId={activeSlideId}
    />
  );
}
