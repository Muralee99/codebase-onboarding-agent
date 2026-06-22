import { useCallback, useEffect, useState } from "react";
import { api } from "./client.js";

// Simple in-memory cache so navigating between Dashboard/Map/Learning
// doesn't re-query for the same target.
const cache = new Map();

export function useOnboarding(target) {
  const [data, setData] = useState(() => cache.get(target) || null);
  const [loading, setLoading] = useState(!cache.has(target));
  const [error, setError] = useState(null);

  const load = useCallback(
    async (refresh = false) => {
      if (!target) {
        setLoading(false);
        return;
      }
      setLoading(true);
      setError(null);
      try {
        const res = await api.onboarding(target, refresh);
        cache.set(target, res);
        setData(res);
      } catch (e) {
        setError(e);
      } finally {
        setLoading(false);
      }
    },
    [target]
  );

  useEffect(() => {
    if (target && !cache.has(target)) load();
    else if (cache.has(target)) setData(cache.get(target));
  }, [target, load]);

  const refresh = () => {
    cache.delete(target);
    load(true);
  };

  return { data, loading, error, refresh, reload: load };
}
