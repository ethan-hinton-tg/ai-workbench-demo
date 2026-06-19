import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { Bot, User } from 'lucide-react';
import { cn, normalizeMarkdownParagraphs } from '../lib/utils';
import { ToolCallCard } from './ToolCallCard';
import type { Message } from '../types';

interface Props {
  message: Message;
}

export function MessageBubble({ message }: Props) {
  const isUser = message.role === 'user';

  if (isUser) {
    return (
      <div className="flex justify-end gap-3 px-4 py-2">
        <div className="max-w-[80%] rounded-2xl rounded-tr-sm bg-indigo-600 px-4 py-2.5 text-sm text-white shadow">
          {message.content}
        </div>
        <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-indigo-700 text-white">
          <User size={15} />
        </div>
      </div>
    );
  }

  const hasContent = message.content.trim().length > 0;
  const hasToolCalls = (message.toolCalls?.length ?? 0) > 0;

  return (
    <div className="flex gap-3 px-4 py-2">
      {/* Avatar */}
      <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-slate-700 text-indigo-400">
        <Bot size={15} />
      </div>

      {/* Content */}
      <div className="min-w-0 flex-1 space-y-2">
        {/* Tool calls */}
        {hasToolCalls && (
          <div className="space-y-1.5">
            {message.toolCalls!.map((tc) => (
              <ToolCallCard key={tc.id} toolCall={tc} />
            ))}
          </div>
        )}

        {/* Text response */}
        {hasContent && (
          <div
            className={cn(
              'prose prose-sm prose-invert max-w-none text-slate-200',
              message.isStreaming && !hasContent && 'typing-cursor',
            )}
          >
            <ReactMarkdown remarkPlugins={[remarkGfm]}>
              {normalizeMarkdownParagraphs(message.content)}
            </ReactMarkdown>
            {message.isStreaming && (
              <span className="typing-cursor" />
            )}
          </div>
        )}

        {/* Pending (no content yet, just tool calls running) */}
        {!hasContent && !hasToolCalls && message.isStreaming && (
          <div className="flex items-center gap-2 text-sm text-slate-500">
            <span className="flex gap-0.5">
              {[0, 1, 2].map((i) => (
                <span
                  key={i}
                  className="inline-block h-1.5 w-1.5 animate-bounce rounded-full bg-slate-600"
                  style={{ animationDelay: `${i * 0.15}s` }}
                />
              ))}
            </span>
            <span>Thinking…</span>
          </div>
        )}
      </div>
    </div>
  );
}
