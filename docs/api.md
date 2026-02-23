# API Summary

Base path: `/api/v1`

## Core Endpoints
- `POST /projects`
- `GET /projects`
- `DELETE /projects/{project_id}`
- `POST /projects/{project_id}/ingest`
- `GET /projects/{project_id}/pages`
- `GET /projects/{project_id}/effective-markers`
- `GET /projects/{project_id}/symbols`
- `POST /projects/{project_id}/symbols/preset`
- `POST /projects/{project_id}/symbols/custom`
- `PATCH /projects/{project_id}/symbols/{symbol_id}/price`
- `POST /projects/{project_id}/jobs/detect`
- `GET /jobs/{job_id}`
- `POST /projects/{project_id}/markers`
- `POST /projects/{project_id}/markers/remove`

## Auth
Bearer JWT from Supabase session is required.

## Errors
All errors follow:
```json
{
  "error": {
    "code": "STRING_CODE",
    "message": "Human-readable message",
    "details": {}
  }
}
```
