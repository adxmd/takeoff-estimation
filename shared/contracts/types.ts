export type BBox = { x1: number; y1: number; x2: number; y2: number };

export type JobStatus = "queued" | "running" | "succeeded" | "failed" | "canceled";
export type DetectionSource = "ai" | "manual_add" | "manual_remove";

export type ApiEnvelope<T> = { data: T };
