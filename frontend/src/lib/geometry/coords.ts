import type { BBox } from "../api/types";

export type Point = { x: number; y: number };

export type Rect = {
  x: number;
  y: number;
  width: number;
  height: number;
};

export function normalizeRect(start: Point, end: Point): Rect {
  const x = Math.min(start.x, end.x);
  const y = Math.min(start.y, end.y);
  const width = Math.abs(end.x - start.x);
  const height = Math.abs(end.y - start.y);
  return { x, y, width, height };
}

export function stageRectToImageCrop(rect: Rect, imageScale: number): {
  x: number;
  y: number;
  w: number;
  h: number;
} {
  return {
    x: Math.max(0, Math.round(rect.x / imageScale)),
    y: Math.max(0, Math.round(rect.y / imageScale)),
    w: Math.max(1, Math.round(rect.width / imageScale)),
    h: Math.max(1, Math.round(rect.height / imageScale))
  };
}

export function stageRectToImageBBox(rect: Rect, imageScale: number): BBox {
  const crop = stageRectToImageCrop(rect, imageScale);
  return {
    x1: crop.x,
    y1: crop.y,
    x2: crop.x + crop.w,
    y2: crop.y + crop.h
  };
}

export function imageBBoxToStageRect(bbox: BBox, imageScale: number): Rect {
  return {
    x: bbox.x1 * imageScale,
    y: bbox.y1 * imageScale,
    width: (bbox.x2 - bbox.x1) * imageScale,
    height: (bbox.y2 - bbox.y1) * imageScale
  };
}
