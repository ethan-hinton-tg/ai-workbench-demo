import { Trash2 } from 'lucide-react';

interface Props {
  onClear: () => void;
  hasMessages: boolean;
}

export function Header({ onClear, hasMessages }: Props) {
  return (
    <header className="flex h-12 shrink-0 items-center justify-between border-b border-slate-800 bg-slate-950 px-4">
      <span className="text-sm font-medium text-slate-300">Chat</span>
      {hasMessages && (
        <button
          onClick={onClear}
          className="flex items-center gap-1.5 rounded-md px-2.5 py-1 text-xs text-slate-500 hover:bg-slate-800 hover:text-slate-300 transition-colors"
        >
          <Trash2 size={12} />
          Clear
        </button>
      )}
    </header>
  );
}
