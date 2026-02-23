# Architecture

## Stack
- Frontend: React + Vite + Tailwind + react-konva
- Backend: FastAPI + OpenCV + NumPy + pdf2image
- Data/Auth/Storage: Supabase Postgres + Supabase Auth + private Storage

## Runtime
- Backend exposes `/api/v1`.
- In-process queue executes ingest and detect jobs with concurrency `1`.
- Jobs persist status/progress in DB for durability and polling.

## Detection
- Multi-scale template matching on grayscale page images.
- Scale range and threshold are globally configured per run.
- NMS removes duplicate overlapping boxes.
- Re-run semantics: replace AI detections in scope, keep manual overrides.

## Manual Overrides
- `manual_add`: explicit accepted markers.
- `manual_remove`: suppression mask over AI/manual-add markers with IoU threshold.
