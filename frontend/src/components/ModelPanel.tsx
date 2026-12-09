import type { Metrics, ModelInfo } from "../types/api";

const pct = (v: number | null | undefined) => (v == null ? "n/a" : `${(v * 100).toFixed(1)}%`);

function MetricRow({ label, m }: { label: string; m: Metrics | null }) {
  if (!m) return <tr><th>{label}</th><td colSpan={4}>Not available</td></tr>;
  return (
    <tr><th>{label}</th><td>{pct(m.map50)}</td><td>{pct(m.map50_95)}</td><td>{pct(m.precision)}</td><td>{pct(m.recall)}</td></tr>
  );
}

export function ModelPanel({ model }: { model: ModelInfo | null }) {
  if (!model) return null;
  return (
    <details className="model">
      <summary>About the model and its limits</summary>
      <p>{model.architecture}. Classes: {Object.values(model.classes).join(", ")}. Input {model.input_shape.join("×")}.</p>
      <div className="table-wrap">
        <table>
          <thead><tr><th>Split</th><th>mAP50</th><th>mAP50-95</th><th>Precision</th><th>Recall</th></tr></thead>
          <tbody>
            <MetricRow label="Validation (selection)" m={model.validation_metrics} />
            <MetricRow label="Test (retained)" m={model.test_metrics} />
          </tbody>
        </table>
      </div>
      {model.test_metrics?.protocol && <p className="muted">Test protocol: {model.test_metrics.protocol}.</p>}
      <ul>{model.claim_boundaries.map((c) => <li key={c}>{c}</li>)}</ul>
      <p className="muted">
        File {model.model_file}, SHA-256 {model.model_sha256.slice(0, 16)}… {model.sha256_matches_report ? "(matches reports/onnx_verification.json)" : "(not matched to reports)"}. {model.license_note}
      </p>
    </details>
  );
}
