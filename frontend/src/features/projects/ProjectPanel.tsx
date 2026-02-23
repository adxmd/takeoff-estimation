import { useState } from "react";

import type { Job, Project } from "../../lib/api/types";

type ProjectPanelProps = {
  projects: Project[];
  selectedProjectId: string | null;
  onSelectProject: (projectId: string) => void;
  onDeleteProject: (projectId: string) => Promise<void>;
  onCreateAndIngest: (args: {
    name: string;
    file: File;
    dpi: number;
  }) => Promise<Job>;
};

export function ProjectPanel({
  projects,
  selectedProjectId,
  onSelectProject,
  onDeleteProject,
  onCreateAndIngest
}: ProjectPanelProps) {
  const [projectName, setProjectName] = useState("");
  const [dpi, setDpi] = useState(300);
  const [file, setFile] = useState<File | null>(null);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState<string | null>(null);

  return (
    <section className="rounded-2xl border border-steel/25 bg-white/80 p-4 shadow-card backdrop-blur-sm">
      <h2 className="font-display text-lg text-ink">Projects</h2>

      <div className="mt-3 space-y-2">
        {projects.map((project) => (
          <div
            key={project.id}
            className={`rounded-md border px-3 py-2 text-sm transition ${
              selectedProjectId === project.id
                ? "border-ink bg-sand text-ink"
                : "border-steel/20 bg-white text-steel"
            }`}
          >
            <button className="w-full text-left" onClick={() => onSelectProject(project.id)}>
              <div className="font-semibold">{project.name}</div>
              <div className="mt-1 text-xs uppercase tracking-wide">
                {project.page_count} pages • {project.status}
              </div>
            </button>
            <div className="mt-2 flex justify-end">
              <button
                className="rounded border border-ember/30 px-2 py-1 text-xs text-ember transition hover:bg-ember/10"
                onClick={async () => {
                  const confirmed = window.confirm(`Delete project "${project.name}"?`);
                  if (!confirmed) {
                    return;
                  }
                  setMessage(null);
                  try {
                    await onDeleteProject(project.id);
                    setMessage(`Deleted project "${project.name}".`);
                  } catch (error) {
                    setMessage((error as Error).message);
                  }
                }}
              >
                Delete
              </button>
            </div>
          </div>
        ))}
      </div>

      <form
        className="mt-4 space-y-3 border-t border-steel/20 pt-4"
        onSubmit={async (event) => {
          event.preventDefault();
          if (!file || !projectName.trim()) {
            setMessage("Project name and PDF are required.");
            return;
          }
          setBusy(true);
          setMessage(null);
          try {
            const job = await onCreateAndIngest({ name: projectName.trim(), file, dpi });
            setMessage(`Queued ingest job ${job.id.slice(0, 8)}...`);
            setProjectName("");
            setFile(null);
          } catch (error) {
            setMessage((error as Error).message);
          } finally {
            setBusy(false);
          }
        }}
      >
        <h3 className="text-sm font-semibold text-ink">Create Project</h3>
        <input
          className="w-full rounded-md border border-steel/30 px-3 py-2 text-sm"
          value={projectName}
          onChange={(event) => setProjectName(event.target.value)}
          placeholder="Project name"
        />
        <input
          className="w-full rounded-md border border-steel/30 px-3 py-2 text-sm"
          type="file"
          accept="application/pdf"
          onChange={(event) => setFile(event.target.files?.[0] ?? null)}
        />
        <label className="block text-xs text-steel">
          DPI
          <input
            className="mt-1 w-full rounded-md border border-steel/30 px-3 py-2 text-sm"
            type="number"
            min={100}
            max={600}
            value={dpi}
            onChange={(event) => setDpi(Number(event.target.value))}
          />
        </label>
        <button
          disabled={busy}
          className="w-full rounded-md bg-ink px-4 py-2 text-sm font-semibold text-white transition hover:bg-steel disabled:cursor-not-allowed disabled:opacity-60"
          type="submit"
        >
          {busy ? "Uploading..." : "Upload PDF + Queue Ingest"}
        </button>
      </form>

      {message ? <p className="mt-3 text-xs text-steel">{message}</p> : null}
    </section>
  );
}
