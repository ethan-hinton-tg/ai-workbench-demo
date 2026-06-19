import { useCallback, useEffect, useState } from 'react';
import type { HistoryItemType, HistorySummary } from '../types';

export function useHistory() {
  const [items, setItems] = useState<HistorySummary[]>([]);
  const [loading, setLoading] = useState(false);

  const fetchHistory = useCallback(async (type?: HistoryItemType) => {
    setLoading(true);
    try {
      const url = type ? `/api/history?type=${type}` : '/api/history';
      const res = await fetch(url);
      if (!res.ok) return;
      const data: HistorySummary[] = await res.json();
      setItems(data);
    } catch {
      // History unavailable — silently ignore
    } finally {
      setLoading(false);
    }
  }, []);

  const deleteItem = useCallback(
    async (id: string) => {
      try {
        await fetch(`/api/history/${id}`, { method: 'DELETE' });
        setItems((prev) => prev.filter((i) => i.id !== id));
      } catch {
        // Ignore
      }
    },
    [],
  );

  const getItem = useCallback(async <T>(id: string): Promise<T | null> => {
    try {
      const res = await fetch(`/api/history/${id}`);
      if (!res.ok) return null;
      return res.json() as Promise<T>;
    } catch {
      return null;
    }
  }, []);

  // Initial load
  useEffect(() => {
    fetchHistory();
  }, [fetchHistory]);

  // Refresh whenever any hook fires the save event
  useEffect(() => {
    const handler = () => fetchHistory();
    window.addEventListener('ai-history-saved', handler);
    return () => window.removeEventListener('ai-history-saved', handler);
  }, [fetchHistory]);

  return { items, loading, fetchHistory, deleteItem, getItem };
}
