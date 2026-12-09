import type { Detection } from "../types/api";

interface Props { detections: Detection[]; active: number | null; onHover: (i: number | null) => void }

export function DetectionTable({ detections, active, onHover }: Props) {
  if (detections.length === 0) return <p className="muted">No regions above the threshold.</p>;
  return (
    <div className="table-wrap">
      <table>
        <thead><tr><th>#</th><th>Region</th><th>Confidence</th><th>Box (x1, y1, x2, y2)</th></tr></thead>
        <tbody>
          {detections.map((d, i) => (
            <tr key={i} className={active === i ? "row--active" : ""} onMouseEnter={() => onHover(i)} onMouseLeave={() => onHover(null)}>
              <td>{i + 1}</td>
              <td><span className={`tag tag--${d.class_name === "no_seatbelt" ? "off" : "on"}`}>{d.class_name === "no_seatbelt" ? "No belt" : "Belt"}</span></td>
              <td>{(d.confidence * 100).toFixed(1)}%</td>
              <td className="num">{[d.box.x1, d.box.y1, d.box.x2, d.box.y2].map((v) => v.toFixed(0)).join(", ")}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
