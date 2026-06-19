import { useState } from 'react';
import { Database, Globe, GripVertical, Layers, Plus, Trash2, Zap } from 'lucide-react';
import { cn } from '../../lib/utils';
import type { ResearchSection } from '../../types';

const SOURCE_META = {
  sql: { label: 'Sales DB', icon: Database, color: 'text-sky-400', ring: 'ring-sky-500/40 bg-sky-950/40' },
  vector: { label: 'Sentiment', icon: Layers, color: 'text-violet-400', ring: 'ring-violet-500/40 bg-violet-950/40' },
  websearch: { label: 'Web', icon: Globe, color: 'text-emerald-400', ring: 'ring-emerald-500/40 bg-emerald-950/40' },
} as const;

type SourceKey = keyof typeof SOURCE_META;

interface SectionRowProps {
  section: ResearchSection;
  index: number;
  total: number;
  onChange: (updated: ResearchSection) => void;
  onDelete: () => void;
  onMoveUp: () => void;
  onMoveDown: () => void;
}

function SectionRow({ section, index, total, onChange, onDelete, onMoveUp, onMoveDown }: SectionRowProps) {
  const toggleTool = (key: SourceKey) => {
    const has = section.enabled_tools.includes(key);
    const next = has
      ? section.enabled_tools.filter((t) => t !== key)
      : [...section.enabled_tools, key];
    onChange({ ...section, enabled_tools: next });
  };

  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
      <div className="flex items-start gap-3">
        {/* Order controls */}
        <div className="mt-1 flex flex-col items-center gap-0.5">
          <button
            onClick={onMoveUp}
            disabled={index === 0}
            className="rounded p-0.5 text-slate-600 transition hover:text-slate-400 disabled:opacity-30"
            aria-label="Move up"
          >
            <GripVertical size={14} />
          </button>
          <span className="text-xs font-mono text-slate-600">{index + 1}</span>
          <button
            onClick={onMoveDown}
            disabled={index === total - 1}
            className="rounded p-0.5 text-slate-600 transition hover:text-slate-400 disabled:opacity-30"
            aria-label="Move down"
          >
            <GripVertical size={14} />
          </button>
        </div>

        {/* Content */}
        <div className="flex-1 space-y-2">
          <input
            value={section.title}
            onChange={(e) => onChange({ ...section, title: e.target.value })}
            className="w-full rounded-lg border border-slate-700 bg-slate-800/50 px-3 py-1.5 text-sm font-medium text-slate-100 outline-none transition focus:border-indigo-500"
            placeholder="Section title"
          />
          <textarea
            value={section.description}
            onChange={(e) => onChange({ ...section, description: e.target.value })}
            rows={2}
            className="w-full resize-none rounded-lg border border-slate-700 bg-slate-800/50 px-3 py-1.5 text-xs text-slate-400 outline-none transition focus:border-indigo-500 focus:text-slate-300"
            placeholder="What should this section cover?"
          />

          {/* Tool toggles */}
          <div className="flex flex-wrap items-center gap-2 pt-0.5">
            <span className="text-xs text-slate-600">Sources:</span>
            {(Object.keys(SOURCE_META) as SourceKey[]).map((key) => {
              const meta = SOURCE_META[key];
              const Icon = meta.icon;
              const active = section.enabled_tools.includes(key);
              return (
                <button
                  key={key}
                  onClick={() => toggleTool(key)}
                  className={cn(
                    'flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs ring-1 transition',
                    active
                      ? `${meta.ring} ${meta.color} font-medium`
                      : 'bg-slate-800/30 text-slate-500 ring-slate-700/40 hover:text-slate-400',
                  )}
                  aria-pressed={active}
                >
                  <Icon size={11} />
                  {meta.label}
                </button>
              );
            })}
          </div>
        </div>

        {/* Delete */}
        <button
          onClick={onDelete}
          className="mt-1 rounded p-1 text-slate-600 transition hover:text-red-400"
          aria-label="Delete section"
        >
          <Trash2 size={14} />
        </button>
      </div>
    </div>
  );
}

interface Props {
  topic: string;
  sections: ResearchSection[];
  onChange: (sections: ResearchSection[]) => void;
  onGenerate: () => void;
}

export function PlanEditor({ topic, sections, onChange, onGenerate }: Props) {
  const [generating, setGenerating] = useState(false);

  const updateSection = (idx: number, updated: ResearchSection) => {
    const next = [...sections];
    next[idx] = updated;
    onChange(next);
  };

  const deleteSection = (idx: number) => {
    onChange(sections.filter((_, i) => i !== idx));
  };

  const addSection = () => {
    const next: ResearchSection = {
      id: `sec_${Date.now()}`,
      title: 'New Section',
      description: 'Describe what this section should cover.',
      enabled_tools: ['websearch'],
    };
    onChange([...sections, next]);
  };

  const moveSection = (from: number, to: number) => {
    if (to < 0 || to >= sections.length) return;
    const next = [...sections];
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
            <h2 className="text-sm font-semibold text-slate-200">Paper Structure</h2>
            <p className="mt-0.5 text-xs text-slate-500 line-clamp-1">Topic: {topic}</p>
          </div>
          <button
            onClick={handleGenerate}
            disabled={sections.length === 0 || generating}
            className="flex items-center gap-2 rounded-lg bg-indigo-600 px-4 py-2 text-xs font-medium text-white transition hover:bg-indigo-500 disabled:cursor-not-allowed disabled:opacity-50"
          >
            <Zap size={13} />
            Generate Paper
          </button>
        </div>
      </div>

      {/* Sections list */}
      <div className="flex-1 overflow-y-auto px-6 py-5 space-y-3">
        {sections.map((sec, idx) => (
          <SectionRow
            key={sec.id}
            section={sec}
            index={idx}
            total={sections.length}
            onChange={(updated) => updateSection(idx, updated)}
            onDelete={() => deleteSection(idx)}
            onMoveUp={() => moveSection(idx, idx - 1)}
            onMoveDown={() => moveSection(idx, idx + 1)}
          />
        ))}

        <button
          onClick={addSection}
          className="flex w-full items-center justify-center gap-2 rounded-xl border border-dashed border-slate-700 py-3 text-xs text-slate-500 transition hover:border-slate-500 hover:text-slate-400"
        >
          <Plus size={14} />
          Add section
        </button>
      </div>
    </div>
  );
}
