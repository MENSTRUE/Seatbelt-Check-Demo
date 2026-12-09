import type { Health, ModelInfo, PredictionResponse } from "../types/api";

const BASE = "/api";

export class ApiError extends Error {
  constructor(message: string, public status: number) { super(message); }
}

async function handle<T>(res: Response): Promise<T> {
  if (res.ok) return res.json() as Promise<T>;
  let msg = `Request failed (${res.status})`;
  try {
    const body = await res.json();
    if (typeof body.detail === "string") msg = body.detail;
    else if (Array.isArray(body.detail)) msg = body.detail.map((d: { msg: string }) => d.msg).join("; ");
  } catch { /* keep default */ }
  throw new ApiError(msg, res.status);
}

export const getHealth = (signal?: AbortSignal) => fetch(`${BASE}/health`, { signal }).then((r) => handle<Health>(r));
export const getModelInfo = (signal?: AbortSignal) => fetch(`${BASE}/model`, { signal }).then((r) => handle<ModelInfo>(r));

export function predict(file: File, conf: number, iou: number, signal?: AbortSignal) {
  const form = new FormData();
  form.append("file", file);
  const q = new URLSearchParams({ conf: conf.toFixed(2), iou: iou.toFixed(2) });
  return fetch(`${BASE}/predict?${q}`, { method: "POST", body: form, signal }).then((r) => handle<PredictionResponse>(r));
}
