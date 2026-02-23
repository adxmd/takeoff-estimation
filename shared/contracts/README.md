# Shared Contracts

This folder defines TypeScript API contracts used by the frontend and mirrored by backend Pydantic schemas.

- Source of truth for frontend compile-time typing: `shared/contracts/types.ts`.
- Backend mirror: `backend/app/models/schemas.py`.

For breaking API changes, update both in the same commit.
