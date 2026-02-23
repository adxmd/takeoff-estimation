import { create } from "zustand";

import type { EffectiveMarker, Job, Project, ProjectPage, SymbolItem, UUID } from "../api/types";

export type InteractionMode = "idle" | "symbol_crop" | "manual_add" | "manual_remove";

export type DetectionControls = {
  threshold: number;
  scaleMin: number;
  scaleMax: number;
  numScales: number;
  nmsIou: number;
};

type TakeoffState = {
  projects: Project[];
  selectedProjectId: UUID | null;
  pages: ProjectPage[];
  selectedPageNumber: number | null;
  symbols: SymbolItem[];
  selectedSymbolId: UUID | null;
  markers: EffectiveMarker[];
  activeJob: Job | null;
  mode: InteractionMode;
  controls: DetectionControls;
  pageImageUrls: Record<string, string>;
  setProjects: (projects: Project[]) => void;
  setSelectedProjectId: (projectId: UUID | null) => void;
  setPages: (pages: ProjectPage[]) => void;
  setSelectedPageNumber: (pageNumber: number | null) => void;
  setSymbols: (symbols: SymbolItem[]) => void;
  setSelectedSymbolId: (symbolId: UUID | null) => void;
  setMarkers: (markers: EffectiveMarker[]) => void;
  setActiveJob: (job: Job | null) => void;
  setMode: (mode: InteractionMode) => void;
  setControls: (patch: Partial<DetectionControls>) => void;
  setPageImageUrl: (pageId: string, url: string) => void;
  resetWorkspace: () => void;
};

const initialControls: DetectionControls = {
  threshold: 0.8,
  scaleMin: 0.8,
  scaleMax: 1.2,
  numScales: 9,
  nmsIou: 0.3
};

export const useTakeoffStore = create<TakeoffState>((set) => ({
  projects: [],
  selectedProjectId: null,
  pages: [],
  selectedPageNumber: null,
  symbols: [],
  selectedSymbolId: null,
  markers: [],
  activeJob: null,
  mode: "idle",
  controls: initialControls,
  pageImageUrls: {},
  setProjects: (projects) => set({ projects }),
  setSelectedProjectId: (selectedProjectId) => set({ selectedProjectId }),
  setPages: (pages) =>
    set({
      pages,
      selectedPageNumber: pages.length > 0 ? pages[0].page_number : null
    }),
  setSelectedPageNumber: (selectedPageNumber) => set({ selectedPageNumber }),
  setSymbols: (symbols) =>
    set((state) => ({
      symbols,
      selectedSymbolId: symbols.some((item) => item.id === state.selectedSymbolId)
        ? state.selectedSymbolId
        : symbols[0]?.id ?? null
    })),
  setSelectedSymbolId: (selectedSymbolId) => set({ selectedSymbolId }),
  setMarkers: (markers) => set({ markers }),
  setActiveJob: (activeJob) => set({ activeJob }),
  setMode: (mode) => set({ mode }),
  setControls: (patch) => set((state) => ({ controls: { ...state.controls, ...patch } })),
  setPageImageUrl: (pageId, url) =>
    set((state) => ({ pageImageUrls: { ...state.pageImageUrls, [pageId]: url } })),
  resetWorkspace: () =>
    set({
      selectedProjectId: null,
      pages: [],
      selectedPageNumber: null,
      symbols: [],
      selectedSymbolId: null,
      markers: [],
      activeJob: null,
      mode: "idle",
      controls: initialControls,
      pageImageUrls: {}
    })
}));
