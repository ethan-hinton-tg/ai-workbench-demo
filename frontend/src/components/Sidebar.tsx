import { RefreshCw, Layers, Globe, AlertCircle, CheckCircle, MessageSquare, Trash2, Clock, Plus, BrainCircuit } from 'lucide-react';
import { cn } from '../lib/utils';
import type { HistorySummary, SourceStatus } from '../types';

interface Props {
  status: SourceStatus | null;
  loading: boolean;
  onRefresh: () => void;
  onNew: () => void;
  history: HistorySummary[];
  historyLoading: boolean;
  onLoadHistory: (item: HistorySummary) => void;
  onDeleteHistory: (id: string) => void;
}

function StatusDot({ ok }: { ok: boolean }) {
  return (
    <span
      className={cn(
        'inline-block h-1.5 w-1.5 rounded-full',
        ok ? 'bg-emerald-400' : 'bg-red-400',
      )}
    />
  );
}

function SourceCard({
  icon: Icon,
  label,
  connected,
  children,
  iconColor,
}: {
  icon: React.ElementType;
  label: string;
  connected: boolean;
  children?: React.ReactNode;
  iconColor: string;
}) {
  return (
    <div className="rounded-lg border border-slate-800 bg-slate-900/50 p-3">
      <div className="flex items-center gap-2 mb-1.5">
        <Icon size={14} className={iconColor} />
        <span className="text-xs font-semibold text-slate-300">{label}</span>
        <StatusDot ok={connected} />
      </div>
      {children && (
        <div className="space-y-0.5 text-xs text-slate-500">{children}</div>
      )}
    </div>
  );
}

export function Sidebar({ status, loading, onRefresh, onNew, history, historyLoading, onLoadHistory, onDeleteHistory }: Props) {
  const chatHistory = history.filter((h) => h.type === 'chat');

  function formatDate(iso: string) {
    const d = new Date(iso);
    const now = new Date();
    const diffMs = now.getTime() - d.getTime();
    const diffDays = Math.floor(diffMs / 86_400_000);
    if (diffDays === 0) return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    if (diffDays === 1) return 'Yesterday';
    if (diffDays < 7) return `${diffDays}d ago`;
    return d.toLocaleDateString([], { month: 'short', day: 'numeric' });
  }

  return (
    <aside className="flex w-64 shrink-0 flex-col border-r border-slate-800 bg-slate-950">
      {/* Logo */}
      <div className="flex items-center gap-2 border-b border-slate-800 px-4 py-3.5">
        <div className="flex h-7 w-7 items-center justify-center rounded-lg bg-indigo-600">
          <span className="text-xs font-bold text-white">AI</span>
        </div>
        <span className="font-semibold text-slate-200">Workbench</span>
      </div>

      {/* New Chat */}
      <div className="shrink-0 border-b border-slate-800 px-3 py-3">
        <button
          onClick={onNew}
          className="flex w-full items-center gap-2.5 rounded-lg px-3 py-2 text-xs text-slate-400 hover:bg-slate-800 hover:text-slate-200 transition"
        >
          <MessageSquare size={13} />
          <span className="flex-1 text-left">New Chat</span>
          <Plus size={12} />
        </button>
      </div>

      {/* History */}
      <div className="shrink-0 border-b border-slate-800 px-3 py-3 max-h-52 overflow-y-auto">
        <div className="mb-2 flex items-center gap-1.5 px-1">
          <Clock size={11} className="text-slate-500" />
          <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">History</span>
          {historyLoading && <RefreshCw size={10} className="ml-auto animate-spin text-slate-600" />}
        </div>
        {chatHistory.length === 0 ? (
          <p className="px-1 text-xs text-slate-600 italic">No saved chat sessions yet.</p>
        ) : (
          <div className="space-y-0.5">
            {chatHistory.map((item) => (
              <div
                key={item.id}
                className="group flex items-center gap-1.5 rounded-lg px-2 py-1.5 hover:bg-slate-800 cursor-pointer"
                onClick={() => onLoadHistory(item)}
              >
                <span className="flex-1 truncate text-xs text-slate-400 group-hover:text-slate-200">
                  {item.title}
                </span>
                <span className="shrink-0 text-xs text-slate-600">{formatDate(item.updated_at)}</span>
                <button
                  onClick={(e) => { e.stopPropagation(); onDeleteHistory(item.id); }}
                  className="shrink-0 rounded p-0.5 text-slate-600 hover:text-red-400 transition-colors opacity-0 group-hover:opacity-100"
                  aria-label="Delete"
                >
                  <Trash2 size={11} />
                </button>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Sources */}
      <div className="flex-1 overflow-y-auto px-3 py-4">
        <div className="mb-2 flex items-center justify-between px-1">
          <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">
            Data Sources
          </span>
          <button
            onClick={onRefresh}
            className="rounded p-1 text-slate-500 hover:text-slate-300 transition-colors"
            aria-label="Refresh status"
          >
            <RefreshCw size={12} className={cn(loading && 'animate-spin')} />
          </button>
        </div>

        <div className="space-y-2">
          {/* Genie */}
          <SourceCard
            icon={BrainCircuit}
            label="Databricks Genie"
            connected={status?.genie.connected ?? false}
            iconColor="text-sky-400"
          >
            {status?.genie.connected ? (
              <p>Apex Manufacturing Analytics</p>
            ) : status?.genie.error ? (
              <p className="text-red-400 line-clamp-2">{status.genie.error}</p>
            ) : null}
          </SourceCard>

          {/* Vector Search */}
          <SourceCard
            icon={Layers}
            label="Vector Search"
            connected={status?.vector.connected ?? false}
            iconColor="text-violet-400"
          >
            {status?.vector.connected ? (
              <p>Manufacturing Research Document Index</p>
            ) : status?.vector.error ? (
              <p className="text-red-400 line-clamp-2">{status.vector.error}</p>
            ) : null}
          </SourceCard>

          {/* Web */}
          <SourceCard
            icon={Globe}
            label="Web Search"
            connected={status?.websearch.connected ?? true}
            iconColor="text-emerald-400"
          >
            <p>Powered by Tavily</p>
          </SourceCard>
        </div>

        {/* Legend */}
        <div className="mt-6 rounded-lg border border-slate-800 bg-slate-900/30 p-3 text-xs text-slate-500 space-y-1.5">
          <p className="font-semibold text-slate-400">How it works</p>
          <p><span className="text-sky-400">Genie</span> — 8 tables: orders, shipments, production runs, customers, products, suppliers, warehouses &amp; lines.</p>
          <p><span className="text-violet-400">Vector Search</span> — 909 chunks across 200 engineering docs: audits, QA reports, R&amp;D summaries, maintenance logs &amp; more.</p>
          <p><span className="text-emerald-400">Web Search</span> — live results via Tavily.</p>
        </div>
      </div>

      {/* Footer */}
      <div className="border-t border-slate-800 px-4 py-3">
        <div className="flex items-center gap-1.5 text-xs text-slate-600">
          {status ? (
            <>
              <CheckCircle size={11} className="text-emerald-500" />
              <span>API connected</span>
            </>
          ) : (
            <>
              <AlertCircle size={11} className="text-amber-500" />
              <span>Waiting for API…</span>
            </>
          )}
        </div>
      </div>
    </aside>
  );
}
