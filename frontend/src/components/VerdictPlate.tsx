import type { PredictionResponse } from "../types/api";

const COPY = {
  no_seatbelt: { title: "No seatbelt seen", body: "At least one region was detected as not wearing a seatbelt." },
  seatbelt: { title: "Seatbelt seen", body: "Only seatbelt-worn regions were detected." },
  inconclusive: { title: "Nothing detected", body: "No region passed the confidence threshold. Try a clearer cabin view or lower the threshold." },
} as const;

export function VerdictPlate({ result, loading }: { result: PredictionResponse | null; loading: boolean }) {
  if (!result) {
    return (
      <section className="plate plate--idle" aria-live="polite">
        <p className="plate__title">{loading ? "Checking…" : "Waiting for a photo"}</p>
        <p className="plate__body">The result appears here after the model runs.</p>
      </section>
    );
  }
  const c = COPY[result.verdict];
  return (
    <section className={`plate plate--${result.verdict} ${loading ? "plate--stale" : ""}`} aria-live="polite">
      <span className="plate__belt" aria-hidden="true" />
      <p className="plate__title">{c.title}</p>
      <p className="plate__body">{c.body}</p>
      <p className="plate__meta">
        {result.counts.seatbelt ?? 0} with belt, {result.counts.no_seatbelt ?? 0} without, in {result.timing_ms.total_ms.toFixed(0)} ms
      </p>
    </section>
  );
}
