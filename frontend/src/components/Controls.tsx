interface Props { conf: number; iou: number; onConf: (v: number) => void; onIou: (v: number) => void; disabled: boolean }

export function Controls({ conf, iou, onConf, onIou, disabled }: Props) {
  return (
    <fieldset className="controls" disabled={disabled}>
      <legend>Sensitivity</legend>
      <label>
        <span>Minimum confidence <output>{conf.toFixed(2)}</output></span>
        <input type="range" min={0.05} max={0.9} step={0.05} value={conf} onChange={(e) => onConf(+e.target.value)} />
        <small>Lower finds more regions but adds false alarms.</small>
      </label>
      <label>
        <span>Overlap merge (IoU) <output>{iou.toFixed(2)}</output></span>
        <input type="range" min={0.1} max={0.9} step={0.05} value={iou} onChange={(e) => onIou(+e.target.value)} />
        <small>Lower merges overlapping boxes more aggressively.</small>
      </label>
    </fieldset>
  );
}
