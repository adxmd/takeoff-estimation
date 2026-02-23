import type { Job } from "../../lib/api/types";

type JobStatusBarProps = {
  job: Job | null;
};

export function JobStatusBar({ job }: JobStatusBarProps) {
  if (!job) {
    return (
      <div className="rounded-lg border border-steel/20 bg-white/70 px-4 py-3 text-sm text-steel">
        No active job.
      </div>
    );
  }

  const total = Math.max(job.progress_total, 1);
  const pct = Math.min(100, Math.round((job.progress_current / total) * 100));

  return (
    <div className="rounded-lg border border-steel/20 bg-white/70 px-4 py-3">
      <div className="flex items-center justify-between text-sm">
        <span className="font-semibold uppercase tracking-wide text-ink">
          {job.type} • {job.status}
        </span>
        <span className="text-steel">{job.progress_current}/{job.progress_total}</span>
      </div>
      <div className="mt-2 h-2 rounded-full bg-sand">
        <div className="h-full rounded-full bg-ember transition-all" style={{ width: `${pct}%` }} />
      </div>
      {job.error_message ? <p className="mt-2 text-xs text-ember">{job.error_message}</p> : null}
    </div>
  );
}
