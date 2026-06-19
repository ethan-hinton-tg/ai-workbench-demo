import { useCallback, useEffect, useRef, useState } from 'react';
import type { ChatHistoryItem, Message, SSEEvent, ToolCall } from '../types';

export function useChat() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const messagesRef = useRef<Message[]>([]);
  const threadIdRef = useRef<string | null>(null);
  const historyIdRef = useRef<string | null>(null);

  useEffect(() => {
    messagesRef.current = messages;
  }, [messages]);

  const sendMessage = useCallback(
    async (content: string) => {
      if (!content.trim() || isLoading) return;

      const userMsg: Message = {
        id: crypto.randomUUID(),
        role: 'user',
        content,
      };
      const assistantId = crypto.randomUUID();
      const assistantMsg: Message = {
        id: assistantId,
        role: 'assistant',
        content: '',
        toolCalls: [],
        isStreaming: true,
      };

      setMessages((prev) => [...prev, userMsg, assistantMsg]);
      setIsLoading(true);

      // Build conversation history for the request
      const history = messagesRef.current.map((m) => ({
        role: m.role,
        content: m.content,
      }));

      let pendingSeparator = false;

      function handleEvent(event: SSEEvent) {
        switch (event.type) {
        case 'thread': {
            threadIdRef.current = event.thread_id;
            break;
          }
          case 'tool_call_start': {
            const tc: ToolCall = {
              id: event.tool_call_id,
              name: event.tool_name,
              label: event.tool_label,
              tag: event.tool_tag as ToolCall['tag'],
              arguments: event.arguments,
            };
            setMessages((prev) =>
              prev.map((m) => {
                if (m.id !== assistantId) return m;
                const existing = m.toolCalls ?? [];
                // Genie uses a start-then-poll pattern — merge into one card
                if (tc.tag === 'database') {
                  const idx = existing.findIndex((t) => t.tag === 'database');
                  if (idx >= 0) {
                    const updated = [...existing];
                    updated[idx] = tc;
                    return { ...m, toolCalls: updated };
                  }
                }
                return { ...m, toolCalls: [...existing, tc] };
              }),
            );
            break;
          }
          case 'tool_result': {
            pendingSeparator = true;
            setMessages((prev) =>
              prev.map((m) => {
                if (m.id !== assistantId) return m;
                return {
                  ...m,
                  toolCalls: (m.toolCalls ?? []).map((tc) =>
                    tc.id === event.tool_call_id
                      ? { ...tc, result: event.result }
                      : tc,
                  ),
                };
              }),
            );
            break;
          }
          case 'text_delta': {
            const prefix = pendingSeparator ? '\n\n' : '';
            pendingSeparator = false;
            setMessages((prev) =>
              prev.map((m) =>
                m.id === assistantId
                  ? { ...m, content: m.content + prefix + event.content }
                  : m,
              ),
            );
            break;
          }
          case 'done': {
            setMessages((prev) =>
              prev.map((m) =>
                m.id === assistantId ? { ...m, isStreaming: false } : m,
              ),
            );
            break;
          }
          case 'error': {
            setMessages((prev) =>
              prev.map((m) =>
                m.id === assistantId
                  ? {
                      ...m,
                      content: m.content || `Error: ${event.message}`,
                      isStreaming: false,
                    }
                  : m,
              ),
            );
            break;
          }
        }
      }

      try {
        const response = await fetch('/api/chat', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            messages: [...history, { role: 'user', content }],
            thread_id: threadIdRef.current ?? undefined,
          }),
        });

        if (!response.body) throw new Error('No response body');

        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        let buffer = '';

        while (true) {
          const { done, value } = await reader.read();
          if (done) break;

          buffer += decoder.decode(value, { stream: true });
          const lines = buffer.split('\n');
          buffer = lines.pop() ?? '';

          for (const line of lines) {
            if (!line.startsWith('data: ')) continue;
            const raw = line.slice(6).trim();
            if (!raw) continue;
            try {
              const event: SSEEvent = JSON.parse(raw);
              handleEvent(event);
            } catch {
              // Ignore malformed SSE frames
            }
          }
        }

        // Auto-save the conversation after the stream completes
        try {
          const allMessages = messagesRef.current;
          const title = allMessages.find((m) => m.role === 'user')?.content.slice(0, 60) ?? 'Chat';
          const res = await fetch('/api/history/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
              id: historyIdRef.current ?? undefined,
              thread_id: threadIdRef.current ?? '',
              title,
              messages: allMessages.map((m) => ({ role: m.role, content: m.content })),
            }),
          });
          if (res.ok) {
            const data = await res.json();
            historyIdRef.current = data.id;
            window.dispatchEvent(new CustomEvent('ai-history-saved'));
          }
        } catch {
          // Save failure is non-fatal
        }
      } catch (err) {
        const msg = err instanceof Error ? err.message : 'An unknown error occurred.';
        setMessages((prev) =>
          prev.map((m) =>
            m.id === assistantId
              ? { ...m, content: m.content || `Error: ${msg}`, isStreaming: false }
              : m,
          ),
        );
      } finally {
        setIsLoading(false);
      }
    },
    [isLoading],
  );

  const clearChat = useCallback(() => {
    setMessages([]);
    threadIdRef.current = null;
    historyIdRef.current = null;
  }, []);

  const loadFromHistory = useCallback((item: ChatHistoryItem) => {
    const restored: Message[] = item.messages.map((m) => ({
      id: crypto.randomUUID(),
      role: m.role as Message['role'],
      content: m.content,
    }));
    setMessages(restored);
    threadIdRef.current = item.thread_id;
    historyIdRef.current = item.id;
  }, []);

  return { messages, isLoading, sendMessage, clearChat, loadFromHistory };
}
