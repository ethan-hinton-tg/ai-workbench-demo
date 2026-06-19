import { useEffect, useRef } from 'react';
import type { Message } from '../types';
import { MessageBubble } from './Message';

interface Props {
  messages: Message[];
}

export function MessageList({ messages }: Props) {
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  if (messages.length === 0) {
    return (
      <div className="flex flex-1 flex-col items-center justify-center gap-4 text-center px-8">
        <div className="rounded-2xl border border-slate-800 bg-slate-900/50 p-8 max-w-md">
          <h2 className="mb-2 text-lg font-semibold text-slate-200">
            AI Workbench
          </h2>
          <p className="text-sm text-slate-400 leading-relaxed">
            Ask anything about sales performance, search consumer sentiment
            reports, or look up live market intelligence.
          </p>
          <div className="mt-6 grid grid-cols-1 gap-2 text-left">
            {[
              'What are the top 5 products by revenue this year?',
              'Which region has the most customers?',
              'Search for consumer opinions on electronics',
              'What are current e-commerce trends in Europe?',
            ].map((prompt) => (
              <p
                key={prompt}
                className="rounded-lg border border-slate-800 bg-slate-900 px-3 py-2 text-xs text-slate-400"
              >
                {prompt}
              </p>
            ))}
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="flex flex-1 flex-col overflow-y-auto py-4">
      {messages.map((msg) => (
        <MessageBubble key={msg.id} message={msg} />
      ))}
      <div ref={bottomRef} />
    </div>
  );
}
