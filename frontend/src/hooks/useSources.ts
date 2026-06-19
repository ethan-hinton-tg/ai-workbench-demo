import { useCallback, useEffect, useState } from 'react';
import type { SourceStatus } from '../types';

export function useSources() {
  const [status, setStatus] = useState<SourceStatus | null>(null);
  const [loading, setLoading] = useState(true);

  const refresh = useCallback(async () => {
    setLoading(true);
    try {
      const res = await fetch('/api/sources/status');
      if (res.ok) {
        const data: SourceStatus = await res.json();
        setStatus(data);
      }
    } catch {
      // silently fail — status will remain null
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refresh();
    // Poll every 60 seconds
    const id = setInterval(refresh, 60_000);
    return () => clearInterval(id);
  }, [refresh]);

  return { status, loading, refresh };
}
