import { useRef, useState, type KeyboardEvent } from 'react';
import { ArrowUp, Square } from 'lucide-react';
import { cn } from '../lib/utils';

interface Props {
  onSend: (content: string) => void;
  isLoading: boolean;
}

export function InputArea({ onSend, isLoading }: Props) {
  const [value, setValue] = useState('');
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const submit = () => {
    const trimmed = value.trim();
    if (!trimmed || isLoading) return;
    onSend(trimmed);
    setValue('');
    if (textareaRef.current) textareaRef.current.style.height = 'auto';
  };

  const handleKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      submit();
    }
  };

  const handleInput = () => {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = 'auto';
    el.style.height = `${Math.min(el.scrollHeight, 200)}px`;
  };

  return (
    <div className="border-t border-slate-800 bg-slate-950 px-4 py-3">
      <div className="mx-auto max-w-3xl">
        <div className="rounded-xl border border-slate-700 bg-slate-900 px-3 py-2 focus-within:border-indigo-600 transition-colors">
          {/* Textarea + send */}
          <div className="flex items-end gap-2">
            <textarea
              ref={textareaRef}
              value={value}
              onChange={(e) => setValue(e.target.value)}
              onKeyDown={handleKeyDown}
              onInput={handleInput}
              placeholder="Ask about orders, production, research docs, or search the web…"
              rows={1}
              className="flex-1 resize-none bg-transparent text-sm text-slate-200 placeholder-slate-500 outline-none"
            />
            <button
              onClick={submit}
              disabled={!value.trim() || isLoading}
              className={cn(
                'flex h-8 w-8 shrink-0 items-center justify-center rounded-lg transition-colors',
                value.trim() && !isLoading
                  ? 'bg-indigo-600 text-white hover:bg-indigo-500'
                  : 'bg-slate-700 text-slate-500 cursor-not-allowed',
              )}
              aria-label="Send"
            >
              {isLoading ? <Square size={14} /> : <ArrowUp size={14} />}
            </button>
          </div>
        </div>
        <p className="mt-1.5 text-center text-xs text-slate-600">
          Press Enter to send · Shift+Enter for new line
        </p>
      </div>
    </div>
  );
}

