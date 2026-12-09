import { useEffect, useRef, useState } from "react";
import { Controls } from "../components/Controls";
import { DetectionTable } from "../components/DetectionTable";
import { DetectionView } from "../components/DetectionView";
import { ModelPanel } from "../components/ModelPanel";
import { UploadZone } from "../components/UploadZone";
import { VerdictPlate } from "../components/VerdictPlate";
import { useBackendStatus, usePrediction } from "../hooks/useBackend";

export function InspectPage() {
  const { health, model, error: apiError, refresh } = useBackendStatus();
  const { result, loading, error, run, reset } = usePrediction();
  const [file, setFile] = useState<File | null>(null);
  const [url, setUrl] = useState<string | null>(null);
  const [conf, setConf] = useState(0.25);
  const [iou, setIou] = useState(0.45);
  const [active, setActive] = useState<number | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const timer = useRef<number>();

  useEffect(() => () => { if (url) URL.revokeObjectURL(url); }, [url]);

  useEffect(() => {
    if (!file) return;
    window.clearTimeout(timer.current);
    timer.current = window.setTimeout(() => void run(file, conf, iou), 350);
    return () => window.clearTimeout(timer.current);
  }, [file, conf, iou, run]);

  const pick = (f: File) => { setNotice(null); reset(); setFile(f); setUrl(URL.createObjectURL(f)); };

  const exportJson = () => {
    if (!result || !file) return;
    const blob = new Blob([JSON.stringify({ file: file.name, checked_at: new Date().toISOString(), ...result }, null, 2)],
                          { type: "application/json" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `${file.name.replace(/\.[^.]+$/, "")}_seatbelt_check.json`;
    a.click();
    URL.revokeObjectURL(a.href);
  };

  const ready = health?.model_loaded === true;

  return (
    <div className="page">
      <header className="top">
        <div>
          <h1>Seatbelt check</h1>
          <p className="lede">Upload a cabin photo to see where the model finds belted and unbelted occupants.</p>
        </div>
        <button type="button" className={`status status--${ready ? "ok" : "down"}`} onClick={() => void refresh()}
                title="Recheck the API connection">
          {ready ? "Model ready" : health ? "Model not loaded" : "API offline"}
        </button>
      </header>

      {(apiError || (health && !health.model_loaded)) && (
        <p className="alert" role="alert">
          {apiError ?? `The API is running but the model did not load: ${health?.detail}`}
        </p>
      )}

      <main className="grid">
        <section className="stage">
          {url && result ? (
            <DetectionView src={url} width={result.image.width} height={result.image.height}
                           detections={result.detections} active={active} onHover={setActive} />
          ) : url ? (
            <figure className="view"><div className="view__frame"><img src={url} alt="Uploaded cabin photo" /></div>
              <figcaption>{loading ? "Running the model…" : "Waiting for the API"}</figcaption></figure>
          ) : (
            <UploadZone onFile={pick} onReject={setNotice} />
          )}
          {url && <UploadZone compact onFile={pick} onReject={setNotice} />}
          {(notice || error) && <p className="alert" role="alert">{notice ?? error}</p>}
        </section>

        <aside className="side">
          <VerdictPlate result={result} loading={loading} />
          <Controls conf={conf} iou={iou} onConf={setConf} onIou={setIou} disabled={!ready} />
          {result && (
            <>
              <h2>Detected regions</h2>
              <DetectionTable detections={result.detections} active={active} onHover={setActive} />
              <button type="button" className="btn" onClick={exportJson}>Download result (JSON)</button>
              <p className="muted small">{result.verdict_rule}</p>
            </>
          )}
        </aside>
      </main>

      <footer className="foot">
        <ModelPanel model={model} />
        <p className="muted small">Research prototype for fleet-safety exploration. Not a certified safety or enforcement system.</p>
      </footer>
    </div>
  );
}
