-- Extensions
create extension if not exists "pgcrypto";

-- Enums
create type project_status as enum ('draft', 'ready', 'error');
create type symbol_source as enum ('preset', 'custom');
create type job_type as enum ('ingest', 'detect');
create type job_status as enum ('queued', 'running', 'succeeded', 'failed', 'canceled');
create type detection_source as enum ('ai', 'manual_add', 'manual_remove');

-- Tables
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

-- Indexes
create index if not exists ix_projects_owner on public.projects(owner_id);
create index if not exists ix_markers_lookup on public.markers(project_id, symbol_id, page_id, source, is_active);

-- RLS
alter table public.projects enable row level security;
alter table public.project_pages enable row level security;
alter table public.symbols enable row level security;
alter table public.jobs enable row level security;
alter table public.markers enable row level security;

-- Projects policies
create policy "projects_owner_select"
  on public.projects for select
  using (auth.uid()::text = owner_id);

create policy "projects_owner_insert"
  on public.projects for insert
  with check (auth.uid()::text = owner_id);

create policy "projects_owner_update"
  on public.projects for update
  using (auth.uid()::text = owner_id)
  with check (auth.uid()::text = owner_id);

create policy "projects_owner_delete"
  on public.projects for delete
  using (auth.uid()::text = owner_id);

-- Project-scoped policy helper pattern
create policy "project_pages_owner_all"
  on public.project_pages
  using (
    exists (
      select 1 from public.projects p
      where p.id = project_pages.project_id
      and p.owner_id = auth.uid()::text
    )
  )
  with check (
    exists (
      select 1 from public.projects p
      where p.id = project_pages.project_id
      and p.owner_id = auth.uid()::text
    )
  );

create policy "symbols_owner_all"
  on public.symbols
  using (
    exists (
      select 1 from public.projects p
      where p.id = symbols.project_id
      and p.owner_id = auth.uid()::text
    )
  )
  with check (
    exists (
      select 1 from public.projects p
      where p.id = symbols.project_id
      and p.owner_id = auth.uid()::text
    )
  );

create policy "jobs_owner_all"
  on public.jobs
  using (
    exists (
      select 1 from public.projects p
      where p.id = jobs.project_id
      and p.owner_id = auth.uid()::text
    )
  )
  with check (
    exists (
      select 1 from public.projects p
      where p.id = jobs.project_id
      and p.owner_id = auth.uid()::text
    )
  );

create policy "markers_owner_all"
  on public.markers
  using (
    exists (
      select 1 from public.projects p
      where p.id = markers.project_id
      and p.owner_id = auth.uid()::text
    )
  )
  with check (
    exists (
      select 1 from public.projects p
      where p.id = markers.project_id
      and p.owner_id = auth.uid()::text
    )
  );

-- Storage bucket note:
-- Create private bucket "blueprints" in Supabase UI.
-- Suggested policy if frontend uploads under {auth.uid()}/... inside the blueprints bucket.
create policy "blueprints_owner_select"
  on storage.objects for select
  using (
    bucket_id = 'blueprints'
    and (storage.foldername(name))[1] = auth.uid()::text
  );

create policy "blueprints_owner_insert"
  on storage.objects for insert
  with check (
    bucket_id = 'blueprints'
    and (storage.foldername(name))[1] = auth.uid()::text
  );

create policy "blueprints_owner_update"
  on storage.objects for update
  using (
    bucket_id = 'blueprints'
    and (storage.foldername(name))[1] = auth.uid()::text
  )
  with check (
    bucket_id = 'blueprints'
    and (storage.foldername(name))[1] = auth.uid()::text
  );

create policy "blueprints_owner_delete"
  on storage.objects for delete
  using (
    bucket_id = 'blueprints'
    and (storage.foldername(name))[1] = auth.uid()::text
  );
