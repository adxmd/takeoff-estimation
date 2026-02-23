import { useCallback, useEffect, useMemo, useState } from "react";

import { AuthGate } from "./features/auth/AuthGate";
import { BlueprintCanvas } from "./features/canvas/BlueprintCanvas";
import { addManualMarker, addManualRemove } from "./features/canvas/canvasApi";
import { ExportPanel } from "./features/export/ExportPanel";
import { getJob, queueDetectJob } from "./features/jobs/jobApi";
import { JobStatusBar } from "./features/jobs/JobStatusBar";
import {
  createProject,
  deleteProject,
  getSignedImageUrl,
  listEffectiveMarkers,
  listPages,
  listProjects,
  queueIngest,
  uploadBlueprintPdf
} from "./features/projects/projectApi";
import { ProjectPanel } from "./features/projects/ProjectPanel";
import { createCustomSymbol, createPresetSymbol, listSymbols, updateSymbolPrice } from "./features/symbols/symbolApi";
import { SymbolPanel } from "./features/symbols/SymbolPanel";
import { useTakeoffStore } from "./lib/state/store";

function Workspace({ token, userId }: { token: string; userId: string }) {
  const {
    projects,
    selectedProjectId,
    pages,
    selectedPageNumber,
    symbols,
    selectedSymbolId,
    markers,
    activeJob,
    mode,
    controls,
    pageImageUrls,
    setProjects,
    setSelectedProjectId,
    setPages,
    setSelectedPageNumber,
    setSymbols,
    setSelectedSymbolId,
    setMarkers,
    setActiveJob,
    setMode,
    setControls,
    setPageImageUrl,
    resetWorkspace
  } = useTakeoffStore();

  const [pendingCustomSymbolName, setPendingCustomSymbolName] = useState<string | null>(null);
  const [globalMessage, setGlobalMessage] = useState<string | null>(null);

  const selectedPage = useMemo(
    () => pages.find((page) => page.page_number === selectedPageNumber) ?? null,
    [pages, selectedPageNumber]
  );

  const selectedProject = useMemo(
    () => projects.find((project) => project.id === selectedProjectId) ?? null,
    [projects, selectedProjectId]
  );

  const visibleMarkers = useMemo(() => {
    if (!selectedPage) {
      return [];
    }
    return markers.filter((marker) => marker.page_id === selectedPage.id);
  }, [markers, selectedPage]);

  const symbolColors = useMemo(() => {
    const palette = ["#bc4f42", "#2f6f5f", "#d97706", "#4f46e5", "#0f766e"];
    const mapping: Record<string, string> = {};
    symbols.forEach((symbol, index) => {
      mapping[symbol.id] = palette[index % palette.length];
    });
    return mapping;
  }, [symbols]);

  const refreshProjects = useCallback(async () => {
    const rows = await listProjects(token);
    setProjects(rows);
  }, [setProjects, token]);

  const refreshProjectWorkspace = useCallback(
    async (projectId: string) => {
      const [nextPages, nextSymbols, nextMarkers] = await Promise.all([
        listPages(token, projectId),
        listSymbols(token, projectId),
        listEffectiveMarkers(token, projectId)
      ]);
      setPages(nextPages);
      setSymbols(nextSymbols);
      setMarkers(nextMarkers);
    },
    [setMarkers, setPages, setSymbols, token]
  );

  useEffect(() => {
    refreshProjects().catch((error: Error) => {
      setGlobalMessage(error.message);
    });

    return () => {
      resetWorkspace();
    };
  }, [refreshProjects, resetWorkspace]);

  useEffect(() => {
    if (!selectedProjectId || !selectedPage) {
      return;
    }
    if (pageImageUrls[selectedPage.id]) {
      return;
    }

    getSignedImageUrl(selectedPage.display_image_path)
      .then((url) => setPageImageUrl(selectedPage.id, url))
      .catch((error: Error) => setGlobalMessage(error.message));
  }, [pageImageUrls, selectedPage, selectedProjectId, setPageImageUrl]);

  useEffect(() => {
    if (!activeJob?.id) {
      return;
    }

    let cancelled = false;
    let intervalId = 0;

    const poll = async () => {
      try {
        const job = await getJob(token, activeJob.id);
        if (cancelled) {
          return;
        }
        setActiveJob(job);
        if (job.status === "succeeded" || job.status === "failed" || job.status === "canceled") {
          if (selectedProjectId) {
            await refreshProjectWorkspace(selectedProjectId);
          }
          window.clearInterval(intervalId);
        }
      } catch (error) {
        if (!cancelled) {
          setGlobalMessage((error as Error).message);
        }
        window.clearInterval(intervalId);
      }
    };

    void poll();
    intervalId = window.setInterval(() => {
      void poll();
    }, 2000);

    return () => {
      cancelled = true;
      window.clearInterval(intervalId);
    };
  }, [activeJob?.id, refreshProjectWorkspace, selectedProjectId, setActiveJob, token]);

  const handleCreateProject = useCallback(
    async ({ name, file, dpi }: { name: string; file: File; dpi: number }) => {
      setGlobalMessage(null);
      const pdfPath = await uploadBlueprintPdf(file, userId);
      const project = await createProject(token, name, pdfPath);
      await refreshProjects();
      setSelectedProjectId(project.id);
      await refreshProjectWorkspace(project.id);
      const ingestJob = await queueIngest(token, project.id, { pdfPath, dpi });
      setActiveJob(ingestJob);
      return ingestJob;
    },
    [refreshProjectWorkspace, refreshProjects, setActiveJob, setSelectedProjectId, token, userId]
  );

  const handleSelectProject = useCallback(
    async (projectId: string) => {
      setSelectedProjectId(projectId);
      setGlobalMessage(null);
      await refreshProjectWorkspace(projectId);
    },
    [refreshProjectWorkspace, setSelectedProjectId]
  );

  const handleDeleteProject = useCallback(
    async (projectId: string) => {
      setGlobalMessage(null);
      await deleteProject(token, projectId);

      const nextProjects = await listProjects(token);
      setProjects(nextProjects);

      if (selectedProjectId !== projectId) {
        return;
      }

      setActiveJob(null);
      setPages([]);
      setSelectedPageNumber(null);
      setSymbols([]);
      setSelectedSymbolId(null);
      setMarkers([]);

      if (nextProjects.length === 0) {
        setSelectedProjectId(null);
        return;
      }

      const fallbackProjectId = nextProjects[0].id;
      setSelectedProjectId(fallbackProjectId);
      await refreshProjectWorkspace(fallbackProjectId);
    },
    [
      refreshProjectWorkspace,
      selectedProjectId,
      setActiveJob,
      setMarkers,
      setPages,
      setProjects,
      setSelectedPageNumber,
      setSelectedProjectId,
      setSelectedSymbolId,
      setSymbols,
      token
    ]
  );

  const handleCreatePresetSymbol = useCallback(
    async (presetKey: string, name: string) => {
      if (!selectedProjectId) {
        throw new Error("Select a project first.");
      }
      const created = await createPresetSymbol(token, selectedProjectId, { presetKey, name });
      const nextSymbols = await listSymbols(token, selectedProjectId);
      setSymbols(nextSymbols);
      setSelectedSymbolId(created.id);
    },
    [selectedProjectId, setSelectedSymbolId, setSymbols, token]
  );

  const handleBeginCustomSymbol = useCallback(
    (symbolName: string) => {
      if (!selectedProjectId || !selectedPage) {
        setGlobalMessage("Select a project and page first.");
        return;
      }
      setPendingCustomSymbolName(symbolName);
      setMode("symbol_crop");
      setGlobalMessage("Draw a crop box on the canvas to create a custom symbol.");
    },
    [selectedPage, selectedProjectId, setMode]
  );

  const handleSymbolCrop = useCallback(
    async (bbox: { x: number; y: number; w: number; h: number }) => {
      if (!selectedProjectId || !selectedPage || !pendingCustomSymbolName) {
        return;
      }
      const created = await createCustomSymbol(token, selectedProjectId, {
        name: pendingCustomSymbolName,
        pageId: selectedPage.id,
        bbox
      });
      const nextSymbols = await listSymbols(token, selectedProjectId);
      setSymbols(nextSymbols);
      setSelectedSymbolId(created.id);
      setPendingCustomSymbolName(null);
      setMode("idle");
      setGlobalMessage("Custom symbol created.");
    },
    [
      pendingCustomSymbolName,
      selectedPage,
      selectedProjectId,
      setMode,
      setSelectedSymbolId,
      setSymbols,
      token
    ]
  );

  const handleRunDetect = useCallback(async () => {
    if (!selectedProjectId) {
      throw new Error("Select a project first.");
    }
    if (symbols.length === 0) {
      throw new Error("Add at least one symbol before running detection.");
    }

    const detectJob = await queueDetectJob(token, selectedProjectId, {
      symbol_ids: symbols.map((symbol) => symbol.id),
      page_numbers: null,
      threshold: controls.threshold,
      scale_min: controls.scaleMin,
      scale_max: controls.scaleMax,
      num_scales: controls.numScales,
      nms_iou: controls.nmsIou
    });
    setActiveJob(detectJob);
  }, [controls, selectedProjectId, setActiveJob, symbols, token]);

  const handleManualAdd = useCallback(
    async (bbox: { x1: number; y1: number; x2: number; y2: number }) => {
      if (!selectedProjectId || !selectedPage || !selectedSymbolId) {
        setGlobalMessage("Select a symbol before manual editing.");
        return;
      }
      await addManualMarker(token, selectedProjectId, selectedPage.id, selectedSymbolId, bbox);
      const nextMarkers = await listEffectiveMarkers(token, selectedProjectId);
      setMarkers(nextMarkers);
    },
    [selectedPage, selectedProjectId, selectedSymbolId, setMarkers, token]
  );

  const handleManualRemove = useCallback(
    async (bbox: { x1: number; y1: number; x2: number; y2: number }) => {
      if (!selectedProjectId || !selectedPage || !selectedSymbolId) {
        setGlobalMessage("Select a symbol before manual editing.");
        return;
      }
      await addManualRemove(token, selectedProjectId, selectedPage.id, selectedSymbolId, bbox);
      const nextMarkers = await listEffectiveMarkers(token, selectedProjectId);
      setMarkers(nextMarkers);
    },
    [selectedPage, selectedProjectId, selectedSymbolId, setMarkers, token]
  );

  return (
    <main className="mx-auto grid max-w-[1500px] grid-cols-1 gap-4 p-4 lg:grid-cols-[300px_minmax(0,1fr)_320px]">
      <div className="space-y-4">
        <ProjectPanel
          projects={projects}
          selectedProjectId={selectedProjectId}
          onSelectProject={(projectId) => {
            handleSelectProject(projectId).catch((error: Error) => setGlobalMessage(error.message));
          }}
          onDeleteProject={handleDeleteProject}
          onCreateAndIngest={handleCreateProject}
        />
        <ExportPanel symbols={symbols} markers={markers} />
      </div>

      <section className="space-y-4">
        <JobStatusBar job={activeJob} />

        <div className="rounded-2xl border border-steel/25 bg-white/75 p-3 shadow-card">
          <div className="mb-2 flex flex-wrap items-center gap-2">
            <span className="text-sm font-semibold text-ink">{selectedProject?.name ?? "No project selected"}</span>
            {pages.map((page) => (
              <button
                key={page.id}
                className={`rounded-md px-2 py-1 text-xs ${
                  page.page_number === selectedPageNumber ? "bg-ink text-white" : "bg-sand text-steel"
                }`}
                onClick={() => setSelectedPageNumber(page.page_number)}
              >
                Page {page.page_number}
              </button>
            ))}
          </div>

          <BlueprintCanvas
            imageUrl={selectedPage ? pageImageUrls[selectedPage.id] ?? null : null}
            pageWidth={selectedPage?.width ?? 0}
            pageHeight={selectedPage?.height ?? 0}
            markers={visibleMarkers}
            selectedSymbolId={selectedSymbolId}
            symbolColors={symbolColors}
            mode={mode}
            onCropSelection={async (bbox) => handleSymbolCrop(bbox)}
            onManualAdd={handleManualAdd}
            onManualRemove={handleManualRemove}
          />
        </div>
      </section>

      <SymbolPanel
        symbols={symbols}
        selectedSymbolId={selectedSymbolId}
        controls={controls}
        mode={mode}
        onSelectSymbol={setSelectedSymbolId}
        onCreatePreset={handleCreatePresetSymbol}
        onBeginCustomSymbol={handleBeginCustomSymbol}
        onUpdatePrice={async (symbolId, unitPrice) => {
          if (!selectedProjectId) {
            throw new Error("Select a project first.");
          }
          await updateSymbolPrice(token, selectedProjectId, symbolId, unitPrice);
          const nextSymbols = await listSymbols(token, selectedProjectId);
          setSymbols(nextSymbols);
        }}
        onSetMode={setMode}
        onUpdateControls={setControls}
        onRunDetect={handleRunDetect}
      />

      {globalMessage ? (
        <aside className="fixed bottom-4 right-4 rounded-md bg-ink px-4 py-2 text-xs text-white shadow-lg">
          {globalMessage}
        </aside>
      ) : null}
    </main>
  );
}

export default function App() {
  return (
    <AuthGate>
      {(session) => <Workspace token={session.access_token} userId={session.user.id} />}
    </AuthGate>
  );
}
