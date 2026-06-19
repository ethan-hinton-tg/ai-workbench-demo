import { RefreshCw, Database, Layers, Globe, AlertCircle, CheckCircle, MessageSquare, FileText, PresentationIcon, Trash2, Clock, Plus } from 'lucide-react';
import { cn } from '../lib/utils';
import type { HistorySummary, SourceStatus } from '../types';
import type { AppTab } from '../App';

interface Props {
  status: SourceStatus | null;
  loading: boolean;
  onRefresh: () => void;
  activeTab: AppTab;
  onTabChange: (tab: AppTab) => void;
  onNew: (tab: AppTab) => void;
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

export function Sidebar({ status, loading, onRefresh, activeTab, onTabChange, onNew, history, historyLoading, onLoadHistory, onDeleteHistory }: Props) {
  const tabHistory = history.filter((h) => h.type === activeTab);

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

      {/* Navigation */}
      <div className="shrink-0 border-b border-slate-800 px-3 py-3">
        <p className="mb-2 px-1 text-xs font-semibold uppercase tracking-wider text-slate-500">Mode</p>
        <div className="space-y-0.5">
          {/* Chat */}
          <div className="flex items-center gap-1">
            <button
              onClick={() => onTabChange('chat')}
              className={cn(
                'flex flex-1 items-center gap-2.5 rounded-lg px-3 py-2 text-xs transition',
                activeTab === 'chat'
                  ? 'bg-indigo-600/20 text-indigo-300'
                  : 'text-slate-400 hover:bg-slate-800 hover:text-slate-200',
              )}
            >
              <MessageSquare size={13} />
              Chat
            </button>
            <button
              onClick={() => onNew('chat')}
              title="New chat"
              className="rounded-lg p-1.5 text-slate-500 hover:bg-slate-800 hover:text-slate-200 transition"
            >
              <Plus size={12} />
            </button>
          </div>
          {/* Research Paper */}
          <div className="flex items-center gap-1">
            <button
              onClick={() => onTabChange('research')}
              className={cn(
                'flex flex-1 items-center gap-2.5 rounded-lg px-3 py-2 text-xs transition',
                activeTab === 'research'
                  ? 'bg-indigo-600/20 text-indigo-300'
                  : 'text-slate-400 hover:bg-slate-800 hover:text-slate-200',
              )}
            >
              <FileText size={13} />
              Research Paper
            </button>
            <button
              onClick={() => onNew('research')}
              title="New research paper"
              className="rounded-lg p-1.5 text-slate-500 hover:bg-slate-800 hover:text-slate-200 transition"
            >
              <Plus size={12} />
            </button>
          </div>
          {/* Slides */}
          <div className="flex items-center gap-1">
            <button
              onClick={() => onTabChange('slides')}
              className={cn(
                'flex flex-1 items-center gap-2.5 rounded-lg px-3 py-2 text-xs transition',
                activeTab === 'slides'
                  ? 'bg-indigo-600/20 text-indigo-300'
                  : 'text-slate-400 hover:bg-slate-800 hover:text-slate-200',
              )}
            >
              <PresentationIcon size={13} />
              Slide Deck
            </button>
            <button
              onClick={() => onNew('slides')}
              title="New slide deck"
              className="rounded-lg p-1.5 text-slate-500 hover:bg-slate-800 hover:text-slate-200 transition"
            >
              <Plus size={12} />
            </button>
          </div>
        </div>
      </div>

      {/* History */}
      <div className="shrink-0 border-b border-slate-800 px-3 py-3 max-h-52 overflow-y-auto">
        <div className="mb-2 flex items-center gap-1.5 px-1">
          <Clock size={11} className="text-slate-500" />
          <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">History</span>
          {historyLoading && <RefreshCw size={10} className="ml-auto animate-spin text-slate-600" />}
        </div>
        {tabHistory.length === 0 ? (
          <p className="px-1 text-xs text-slate-600 italic">No saved {activeTab} sessions yet.</p>
        ) : (
          <div className="space-y-0.5">
            {tabHistory.map((item) => (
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
          {/* SQL */}
          <SourceCard
            icon={Database}
            label="Sales Database"
            connected={status?.sql.connected ?? false}
            iconColor="text-sky-400"
          >
            {status?.sql.connected ? (
              <>
                <p>{status.sql.tables} tables</p>
                <p>{status.sql.order_count?.toLocaleString()} orders</p>
                <p>{status.sql.customer_count?.toLocaleString()} customers</p>
              </>
            ) : status?.sql.error ? (
              <p className="text-red-400 line-clamp-2">{status.sql.error}</p>
            ) : null}
          </SourceCard>

          {/* Vector */}
          <SourceCard
            icon={Layers}
            label="Sentiment Reports"
            connected={status?.vector.connected ?? false}
            iconColor="text-violet-400"
          >
            {status?.vector.connected ? (
              <p>
                {status.vector.document_count === 0
                  ? 'No documents indexed'
                  : `${status.vector.document_count} document${status.vector.document_count === 1 ? '' : 's'}`}
              </p>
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
          <p>The AI selects tools automatically based on your question.</p>
          <p>Click any tool call card in the chat to inspect arguments and results.</p>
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
