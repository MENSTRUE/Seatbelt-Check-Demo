export type Verdict = "no_seatbelt" | "seatbelt" | "inconclusive";

export interface Box { x1: number; y1: number; x2: number; y2: number }

export interface Detection {
  class_id: number;
  class_name: string;
  confidence: number;
  box: Box;
}

export interface PredictionResponse {
  verdict: Verdict;
  verdict_rule: string;
  detections: Detection[];
  counts: Record<string, number>;
  image: { width: number; height: number; format: string };
  thresholds: { conf: number; iou: number };
  timing_ms: Record<string, number>;
  model_sha256: string;
  disclaimer: string;
}

export interface Metrics {
  map50: number | null;
  map50_95: number | null;
  map75: number | null;
  precision: number | null;
  recall: number | null;
  per_class_ap50_95: Record<string, number> | null;
  split: string;
  protocol?: string | null;
  selected_as?: string | null;
}

export interface ModelInfo {
  task: string;
  architecture: string;
  classes: Record<string, string>;
  input_shape: (number | string)[];
  model_file: string;
  model_sha256: string;
  sha256_matches_report: boolean | null;
  ultralytics_version: string | null;
  export_date: string | null;
  license_note: string;
  validation_metrics: Metrics | null;
  test_metrics: Metrics | null;
  claim_boundaries: string[];
}

export interface Health { status: "ok" | "degraded"; model_loaded: boolean; detail: string | null }
