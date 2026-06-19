import { useState } from 'react';
import { GripVertical, Plus, Trash2, Zap } from 'lucide-react';
import { cn } from '../../lib/utils';
import { THEMES } from '../../lib/slideThemes';
import type { DeckSlide, SlideType, ThemeId } from '../../types';

const SLIDE_TYPE_LABELS: Record<SlideType, string> = {
  title: 'Title',
  content: 'Content',
  section: 'Section',
  summary: 'Summary',
};

const SLIDE_TYPE_STYLES: Record<SlideType, string> = {
  title: 'bg-indigo-950/60 text-indigo-300 ring-indigo-500/30',
  content: 'bg-slate-800/60 text-slate-400 ring-slate-600/30',
  section: 'bg-amber-950/60 text-amber-300 ring-amber-500/30',
  summary: 'bg-emerald-950/60 text-emerald-300 ring-emerald-500/30',
};

// ── Theme Picker ──────────────────────────────────────────────────────────────

interface ThemePickerProps {
  selected: ThemeId;
  onChange: (id: ThemeId) => void;
}

function ThemePicker({ selected, onChange }: ThemePickerProps) {
  return (
    <div className="shrink-0 border-b border-slate-800 bg-slate-950/60 px-6 py-4">
      <p className="mb-3 text-xs font-semibold uppercase tracking-wider text-slate-500">Theme</p>
      <div className="flex flex-wrap gap-3">
        {THEMES.map((theme) => (
          <button
            key={theme.id}
            onClick={() => onChange(theme.id)}
            className={cn(
              'flex items-center gap-2.5 rounded-lg border px-3 py-2 text-xs transition',
              selected === theme.id
                ? 'border-indigo-500 bg-indigo-600/15 text-indigo-300'
                : 'border-slate-700 text-slate-400 hover:border-slate-600 hover:text-slate-200',
            )}
          >
            {/* Colour swatch */}
            <span className="flex h-5 w-8 overflow-hidden rounded-sm border border-white/10">
              <span className="flex-1" style={{ backgroundColor: theme.preview[0] }} />
              <span className="flex-1" style={{ backgroundColor: theme.preview[1] }} />
            </span>
            {theme.name}
          </button>
        ))}
      </div>
    </div>
  );
}

// ── Slide Row ─────────────────────────────────────────────────────────────────

interface SlideRowProps {
  slide: DeckSlide;
  index: number;
  total: number;
  onChange: (updated: DeckSlide) => void;
  onDelete: () => void;
  onMoveUp: () => void;
  onMoveDown: () => void;
}

function SlideRow({ slide, index, total, onChange, onDelete, onMoveUp, onMoveDown }: SlideRowProps) {
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
      <div className="flex items-start gap-3">
        {/* Order controls */}
        <div className="mt-1 flex flex-col items-center gap-0.5">
          <button
            onClick={onMoveUp}
            disabled={index === 0}
            className="rounded p-0.5 text-slate-600 transition hover:text-slate-400 disabled:opacity-30"
          >
            <GripVertical size={14} />
          </button>
          <span className="text-xs font-mono text-slate-600">{index + 1}</span>
          <button
            onClick={onMoveDown}
            disabled={index === total - 1}
            className="rounded p-0.5 text-slate-600 transition hover:text-slate-400 disabled:opacity-30"
          >
            <GripVertical size={14} />
          </button>
        </div>

        {/* Content */}
        <div className="flex-1 space-y-2">
          <div className="flex items-center gap-2">
            <input
              value={slide.title}
              onChange={(e) => onChange({ ...slide, title: e.target.value })}
              className="flex-1 rounded-lg border border-slate-700 bg-slate-800/50 px-3 py-1.5 text-sm font-medium text-slate-100 outline-none transition focus:border-indigo-500"
              placeholder="Slide title"
            />
            {/* Type badge */}
            <span
              className={cn(
                'shrink-0 rounded-full px-2.5 py-1 text-xs font-medium ring-1',
                SLIDE_TYPE_STYLES[slide.slide_type],
              )}
            >
              {SLIDE_TYPE_LABELS[slide.slide_type]}
            </span>
          </div>
          <textarea
            value={slide.description}
            onChange={(e) => onChange({ ...slide, description: e.target.value })}
            rows={2}
            className="w-full resize-none rounded-lg border border-slate-700 bg-slate-800/50 px-3 py-1.5 text-xs text-slate-400 outline-none transition focus:border-indigo-500 focus:text-slate-300"
            placeholder="What should this slide cover? (used as generation guidance)"
          />
        </div>

        {/* Delete */}
        <button
          onClick={onDelete}
          disabled={slide.slide_type === 'title'}
          className="mt-1 rounded p-1 text-slate-600 transition hover:text-red-400 disabled:opacity-20"
          aria-label="Delete slide"
        >
          <Trash2 size={14} />
        </button>
      </div>
    </div>
  );
}

// ── Main Editor ───────────────────────────────────────────────────────────────

interface Props {
  topic: string;
  slides: DeckSlide[];
  selectedTheme: ThemeId;
  onChange: (slides: DeckSlide[]) => void;
  onThemeChange: (id: ThemeId) => void;
  onGenerate: () => void;
}

export function SlideEditor({ topic, slides, selectedTheme, onChange, onThemeChange, onGenerate }: Props) {
  const [generating, setGenerating] = useState(false);

  const updateSlide = (idx: number, updated: DeckSlide) => {
    const next = [...slides];
    next[idx] = updated;
    onChange(next);
  };

  const deleteSlide = (idx: number) => {
    onChange(slides.filter((_, i) => i !== idx));
  };

  const addSlide = () => {
    const newSlide: DeckSlide = {
      id: `slide_${Date.now()}`,
      title: 'New Slide',
      description: 'Describe what this slide should cover.',
      slide_type: 'content',
    };
    // Insert before the last (summary) slide if present
    const lastIdx = slides.length - 1;
    const lastIsSummary = slides[lastIdx]?.slide_type === 'summary';
    const insertAt = lastIsSummary ? lastIdx : slides.length;
    const next = [...slides];
    next.splice(insertAt, 0, newSlide);
    onChange(next);
  };

  const moveSlide = (from: number, to: number) => {
    if (to < 0 || to >= slides.length) return;
    const next = [...slides];
    const [item] = next.splice(from, 1);
    next.splice(to, 0, item);
    onChange(next);
  };

  const handleGenerate = () => {
    setGenerating(true);
    onGenerate();
  };

  return (
    <div className="flex flex-1 flex-col overflow-hidden">
      {/* Header */}
      <div className="shrink-0 border-b border-slate-800 bg-slate-950/80 px-6 py-4">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-sm font-semibold text-slate-200">Slide Structure</h2>
            <p className="mt-0.5 text-xs text-slate-500 line-clamp-1">Topic: {topic}</p>
          </div>
          <button
            onClick={handleGenerate}
            disabled={slides.length === 0 || generating}
            className="flex items-center gap-2 rounded-lg bg-indigo-600 px-4 py-2 text-xs font-medium text-white transition hover:bg-indigo-500 disabled:cursor-not-allowed disabled:opacity-50"
          >
            <Zap size={13} />
            Generate Deck
          </button>
        </div>
      </div>

      {/* Theme picker */}
      <ThemePicker selected={selectedTheme} onChange={onThemeChange} />

      {/* Slides list */}
      <div className="flex-1 overflow-y-auto px-6 py-5 space-y-3">
        {slides.map((slide, idx) => (
          <SlideRow
            key={slide.id}
            slide={slide}
            index={idx}
            total={slides.length}
            onChange={(updated) => updateSlide(idx, updated)}
            onDelete={() => deleteSlide(idx)}
            onMoveUp={() => moveSlide(idx, idx - 1)}
            onMoveDown={() => moveSlide(idx, idx + 1)}
          />
        ))}

        <button
          onClick={addSlide}
          className="flex w-full items-center justify-center gap-2 rounded-xl border border-dashed border-slate-700 py-3 text-xs text-slate-500 transition hover:border-slate-500 hover:text-slate-300"
        >
          <Plus size={13} />
          Add slide
        </button>
      </div>
    </div>
  );
}
