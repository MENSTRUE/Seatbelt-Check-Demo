import { useCallback, useEffect, useRef, useState } from "react";
import { getHealth, getModelInfo, predict } from "../services/api";
import type { Health, ModelInfo, PredictionResponse } from "../types/api";

export function useBackendStatus() {
  const [health, setHealth] = useState<Health | null>(null);
  const [model, setModel] = useState<ModelInfo | null>(null);
  const [error, setError] = useState<string | null>(null);

  const refresh = useCallback(async () => {
    setError(null);
    try {
      const h = await getHealth();
      setHealth(h);
      if (h.model_loaded) setModel(await getModelInfo());
    } catch {
      setHealth(null);
      setError("Can't reach the API on port 8000. Start the backend, then retry.");
    }
  }, []);

  useEffect(() => { void refresh(); }, [refresh]);
  return { health, model, error, refresh };
}

export function usePrediction() {
  const [result, setResult] = useState<PredictionResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const ctrl = useRef<AbortController | null>(null);

  const run = useCallback(async (file: File, conf: number, iou: number) => {
    ctrl.current?.abort();
    const c = new AbortController();
    ctrl.current = c;
    setLoading(true);
    setError(null);
    try {
      setResult(await predict(file, conf, iou, c.signal));
    } catch (e) {
      if ((e as Error).name === "AbortError") return;
      setResult(null);
      setError((e as Error).message || "The check failed.");
    } finally {
      if (ctrl.current === c) setLoading(false);
    }
  }, []);

  const reset = useCallback(() => { ctrl.current?.abort(); setResult(null); setError(null); setLoading(false); }, []);
  return { result, loading, error, run, reset };
}
