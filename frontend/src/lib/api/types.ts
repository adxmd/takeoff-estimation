export type UUID = string;

export type ProjectStatus = "draft" | "ready" | "error";
export type SymbolSource = "preset" | "custom";
export type JobType = "ingest" | "detect";
export type JobStatus = "queued" | "running" | "succeeded" | "failed" | "canceled";
export type DetectionSource = "ai" | "manual_add" | "manual_remove";

export type BBox = {
  x1: number;
  y1: number;
  x2: number;
  y2: number;
};

export type CropBBox = {
  x: number;
  y: number;
  w: number;
  h: number;
};

export type ApiEnvelope<T> = {
  data: T;
};

export type Project = {
  id: UUID;
  owner_id: string;
  name: string;
  pdf_path: string;
  page_count: number;
  status: ProjectStatus;
  created_at: string;
  updated_at: string;
};

export type ProjectDeleteResult = {
  project_id: UUID;
  deleted: boolean;
};

export type ProjectPage = {
  id: UUID;
  project_id: UUID;
  page_number: number;
  full_image_path: string;
  display_image_path: string;
  width: number;
  height: number;
  created_at: string;
};

export type SymbolItem = {
  id: UUID;
  project_id: UUID;
  name: string;
  source: SymbolSource;
  template_path: string;
  template_page_id: UUID | null;
  template_bbox: Record<string, number> | null;
  unit_price: string;
  is_active: boolean;
  created_at: string;
};

export type Job = {
  id: UUID;
  project_id: UUID;
  type: JobType;
  status: JobStatus;
  params: Record<string, unknown>;
  progress_current: number;
  progress_total: number;
  error_message: string | null;
  created_by: string;
  created_at: string;
  updated_at: string;
};

export type Marker = {
  id: UUID;
  project_id: UUID;
  page_id: UUID;
  symbol_id: UUID;
  source: DetectionSource;
  bbox: BBox;
  confidence: number | null;
  run_id: UUID | null;
  is_active: boolean;
  created_by: string;
  created_at: string;
};

export type EffectiveMarker = {
  page_id: UUID;
  symbol_id: UUID;
  marker_id: UUID;
  source: DetectionSource;
  bbox: BBox;
  confidence: number | null;
};

export type DetectRequest = {
  symbol_ids: UUID[];
  page_numbers: number[] | null;
  threshold: number;
  scale_min: number;
  scale_max: number;
  num_scales: number;
  nms_iou: number;
};
