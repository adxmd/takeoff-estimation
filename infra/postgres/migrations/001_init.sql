-- Local Postgres schema for docker-compose development
-- This intentionally excludes Supabase-specific schemas/policies.

create extension if not exists "pgcrypto";

DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'project_status') THEN
    CREATE TYPE project_status AS ENUM ('draft', 'ready', 'error');
  END IF;
END $$;

DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'symbol_source') THEN
    CREATE TYPE symbol_source AS ENUM ('preset', 'custom');
  END IF;
END $$;

DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'job_type') THEN
    CREATE TYPE job_type AS ENUM ('ingest', 'detect');
  END IF;
END $$;

DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'job_status') THEN
    CREATE TYPE job_status AS ENUM ('queued', 'running', 'succeeded', 'failed', 'canceled');
  END IF;
END $$;

DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'detection_source') THEN
    CREATE TYPE detection_source AS ENUM ('ai', 'manual_add', 'manual_remove');
  END IF;
END $$;

create table if not exists public.projects (
  id uuid primary key default gen_random_uuid(),
  owner_id text not null,
  name text not null,
  pdf_path text not null,
  page_count integer not null default 0,
  status project_status not null default 'draft',
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.project_pages (
  id uuid primary key default gen_random_uuid(),
  project_id uuid not null references public.projects(id) on delete cascade,
  page_number integer not null,
  full_image_path text not null,
  display_image_path text not null,
  width integer not null,
  height integer not null,
  created_at timestamptz not null default now(),
  unique(project_id, page_number)
);

create table if not exists public.symbols (
  id uuid primary key default gen_random_uuid(),
  project_id uuid not null references public.projects(id) on delete cascade,
  name text not null,
  source symbol_source not null,
  template_path text not null,
  template_page_id uuid references public.project_pages(id),
  template_bbox jsonb,
  unit_price numeric(12,2) not null default 0,
  is_active boolean not null default true,
  created_at timestamptz not null default now()
);

create table if not exists public.jobs (
  id uuid primary key default gen_random_uuid(),
  project_id uuid not null references public.projects(id) on delete cascade,
  type job_type not null,
  status job_status not null,
  params jsonb not null,
  progress_current integer not null default 0,
  progress_total integer not null default 0,
  error_message text,
  created_by text not null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.markers (
  id uuid primary key default gen_random_uuid(),
  project_id uuid not null references public.projects(id) on delete cascade,
  page_id uuid not null references public.project_pages(id) on delete cascade,
  symbol_id uuid not null references public.symbols(id) on delete cascade,
  source detection_source not null,
  bbox jsonb not null,
  confidence double precision,
  run_id uuid references public.jobs(id),
  is_active boolean not null default true,
  created_by text not null,
  created_at timestamptz not null default now()
);

create index if not exists ix_projects_owner on public.projects(owner_id);
create index if not exists ix_markers_lookup on public.markers(project_id, symbol_id, page_id, source, is_active);
