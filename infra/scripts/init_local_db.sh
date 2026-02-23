#!/usr/bin/env sh
set -eu

until pg_isready -h db -U postgres -d takeoff >/dev/null 2>&1; do
  sleep 1
done

existing_jobs_table="$(psql -h db -U postgres -d takeoff -tAc "SELECT to_regclass('public.jobs')")"

if [ -n "$existing_jobs_table" ] && [ "$existing_jobs_table" != "null" ]; then
  echo "Local schema already initialized; skipping."
  exit 0
fi

echo "Applying local schema migration..."
psql -v ON_ERROR_STOP=1 -h db -U postgres -d takeoff -f /migrations/001_init.sql

echo "Local schema migration complete."
