import type { Detection } from "../types/api";

interface Props { src: string; width: number; height: number; detections: Detection[]; active: number | null; onHover: (i: number | null) => void }

export function DetectionView({ src, width, height, detections, active, onHover }: Props) {
  return (
    <figure className="view">
      <div className="view__frame">
        <img src={src} alt="Uploaded cabin photo" />
        <svg viewBox={`0 0 ${width} ${height}`} preserveAspectRatio="none" aria-hidden="true">
          {detections.map((d, i) => {
            const { x1, y1, x2, y2 } = d.box;
            const cls = d.class_name === "no_seatbelt" ? "box--off" : "box--on";
            const stroke = Math.max(2, Math.round(width / 260));
            return (
              <g key={i} className={`box ${cls} ${active === i ? "box--active" : ""}`}
                 onMouseEnter={() => onHover(i)} onMouseLeave={() => onHover(null)}>
                <rect x={x1} y={y1} width={x2 - x1} height={y2 - y1} strokeWidth={stroke} />
                <text x={x1 + stroke * 2} y={Math.max(y1 - stroke * 2, stroke * 8)} fontSize={Math.max(12, width / 40)}>
                  {d.class_name === "no_seatbelt" ? "No belt" : "Belt"} {(d.confidence * 100).toFixed(0)}%
                </text>
              </g>
            );
          })}
        </svg>
      </div>
      <figcaption>{width}×{height}px · boxes drawn from API coordinates</figcaption>
    </figure>
  );
}
