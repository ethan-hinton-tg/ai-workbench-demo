import { useState } from 'react';
import { ChevronDown, ChevronRight, Database, Globe, Layers } from 'lucide-react';
import { cn, formatToolName } from '../lib/utils';
import type { ToolCall } from '../types';

const TAG_STYLES = {
  database: {
    icon: Database,
    label: 'SQL',
    border: 'border-sky-800/50',
    bg: 'bg-sky-950/40',
    badge: 'bg-sky-900/60 text-sky-300',
    iconColor: 'text-sky-400',
    dot: 'bg-sky-400',
  },
  vector: {
    icon: Layers,
    label: 'Vector',
    border: 'border-violet-800/50',
    bg: 'bg-violet-950/40',
    badge: 'bg-violet-900/60 text-violet-300',
    iconColor: 'text-violet-400',
    dot: 'bg-violet-400',
  },
  web: {
    icon: Globe,
    label: 'Web',
    border: 'border-emerald-800/50',
    bg: 'bg-emerald-950/40',
    badge: 'bg-emerald-900/60 text-emerald-300',
    iconColor: 'text-emerald-400',
    dot: 'bg-emerald-400',
  },
  unknown: {
    icon: Database,
    label: 'Tool',
    border: 'border-slate-700/50',
    bg: 'bg-slate-900/40',
    badge: 'bg-slate-800 text-slate-300',
    iconColor: 'text-slate-400',
    dot: 'bg-slate-400',
  },
} as const;

interface Props {
  toolCall: ToolCall;
}

function getDisplayName(toolCall: ToolCall): string {
  // Prefer showing the actual query/question being made over the technical tool name
  const args = toolCall.arguments;
  const query =
    (typeof args.query === 'string' && args.query) ||
    (typeof args.question === 'string' && args.question) ||
    (typeof args.q === 'string' && args.q) ||
    null;
  if (query) return query.length > 80 ? query.slice(0, 77) + '…' : query;
  return formatToolName(toolCall.name);
}

export function ToolCallCard({ toolCall }: Props) {
  const [expanded, setExpanded] = useState(false);
  const style = TAG_STYLES[toolCall.tag] ?? TAG_STYLES.unknown;
  const Icon = style.icon;
  const isPending = toolCall.result === undefined;

  return (
    <div
      className={cn(
        'rounded-lg border text-sm',
        style.border,
        style.bg,
      )}
    >
      {/* Header row */}
      <button
        onClick={() => setExpanded((v) => !v)}
        className="flex w-full items-center gap-2 px-3 py-2 text-left"
      >
        <Icon size={14} className={style.iconColor} />
        <span className={cn('rounded px-1.5 py-0.5 text-xs font-medium', style.badge)}>
          {toolCall.label}
        </span>
        <span className="flex-1 font-medium text-slate-200">
          {getDisplayName(toolCall)}
        </span>
        {isPending ? (
          <span className="flex items-center gap-1 text-xs text-slate-400">
            <span
              className={cn(
                'inline-block h-1.5 w-1.5 animate-pulse rounded-full',
                style.dot,
              )}
            />
            Running…
          </span>
        ) : (
          <>
            <span className="text-xs text-slate-500">Done</span>
            {expanded ? (
              <ChevronDown size={14} className="text-slate-400" />
            ) : (
              <ChevronRight size={14} className="text-slate-400" />
            )}
          </>
        )}
      </button>

      {/* Expanded detail */}
      {expanded && !isPending && (
        <div className="border-t border-white/5 px-3 pb-3 pt-2 space-y-2">
          {Object.keys(toolCall.arguments).length > 0 && (
            <div>
              <p className="mb-1 text-xs font-semibold uppercase tracking-wider text-slate-500">
                Arguments
              </p>
              <pre className="overflow-x-auto rounded bg-black/30 p-2 text-xs text-slate-300">
                {JSON.stringify(toolCall.arguments, null, 2)}
              </pre>
            </div>
          )}
          {toolCall.result && (
            <div>
              <p className="mb-1 text-xs font-semibold uppercase tracking-wider text-slate-500">
                Result
              </p>
              <pre className="max-h-64 overflow-auto rounded bg-black/30 p-2 text-xs text-slate-300 whitespace-pre-wrap break-words">
                {toolCall.result}
              </pre>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
