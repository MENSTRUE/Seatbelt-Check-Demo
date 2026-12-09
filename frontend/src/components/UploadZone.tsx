import { useRef, useState } from "react";

const ACCEPT = ["image/jpeg", "image/png", "image/webp"];
const MAX_MB = 8;

interface Props { onFile: (f: File) => void; onReject: (msg: string) => void; compact?: boolean }

export function UploadZone({ onFile, onReject, compact }: Props) {
  const input = useRef<HTMLInputElement>(null);
  const [over, setOver] = useState(false);

  const take = (f?: File | null) => {
    if (!f) return;
    if (!ACCEPT.includes(f.type)) return onReject("Use a JPEG, PNG or WebP image.");
    if (f.size > MAX_MB * 1024 * 1024) return onReject(`Images must be ${MAX_MB} MB or smaller.`);
    onFile(f);
  };

  return (
    <div
      className={`upload ${over ? "upload--over" : ""} ${compact ? "upload--compact" : ""}`}
      onDragOver={(e) => { e.preventDefault(); setOver(true); }}
      onDragLeave={() => setOver(false)}
      onDrop={(e) => { e.preventDefault(); setOver(false); take(e.dataTransfer.files?.[0]); }}
    >
      <input ref={input} type="file" accept={ACCEPT.join(",")} hidden
             onChange={(e) => { take(e.target.files?.[0]); e.target.value = ""; }} />
      {!compact && <p className="upload__lead">Drop a cabin photo here</p>}
      <button type="button" className="btn btn--primary" onClick={() => input.current?.click()}>
        {compact ? "Check another photo" : "Choose photo"}
      </button>
      {!compact && <p className="upload__hint">JPEG, PNG or WebP, up to {MAX_MB} MB. The photo is checked in memory and not saved.</p>}
    </div>
  );
}
