import { useState } from 'react';
import { FileText, Loader2 } from 'lucide-react';

interface Props {
  onSubmit: (topic: string) => void;
  isLoading: boolean;
}

export function TopicInput({ onSubmit, isLoading }: Props) {
  const [topic, setTopic] = useState('');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (topic.trim() && !isLoading) onSubmit(topic.trim());
  };

  return (
    <div className="flex flex-1 flex-col items-center justify-center p-8">
      <div className="w-full max-w-2xl">
        <div className="mb-8 text-center">
          <div className="mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-2xl bg-indigo-600/20 ring-1 ring-indigo-500/30">
            <FileText size={26} className="text-indigo-400" />
          </div>
          <h2 className="text-2xl font-semibold text-slate-100">Research Paper Generator</h2>
          <p className="mt-2 text-sm text-slate-400">
            Describe your topic and the AI will plan, research, and write a structured paper using live data.
          </p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <textarea
            value={topic}
            onChange={(e) => setTopic(e.target.value)}
            placeholder="e.g. Consumer sentiment trends and sales performance in the UK beverage market over the past year"
            rows={4}
            className="w-full resize-none rounded-xl border border-slate-700 bg-slate-900 px-4 py-3 text-sm text-slate-200 placeholder-slate-500 outline-none transition focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500"
            disabled={isLoading}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) handleSubmit(e as unknown as React.FormEvent);
            }}
          />
          <button
            type="submit"
            disabled={!topic.trim() || isLoading}
            className="flex w-full items-center justify-center gap-2 rounded-xl bg-indigo-600 px-4 py-3 text-sm font-medium text-white transition hover:bg-indigo-500 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {isLoading ? (
              <>
                <Loader2 size={16} className="animate-spin" />
                Planning paper structure…
              </>
            ) : (
              'Plan Paper Structure →'
            )}
          </button>
        </form>

        <p className="mt-4 text-center text-xs text-slate-600">
          Tip: The AI will suggest which data sources to use for each section — you can customise before generating.
        </p>
      </div>
    </div>
  );
}
