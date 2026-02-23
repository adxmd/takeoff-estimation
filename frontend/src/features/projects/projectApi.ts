import { apiRequest } from "../../lib/api/client";
import type {
  EffectiveMarker,
  Job,
  Project,
  ProjectDeleteResult,
  ProjectPage
} from "../../lib/api/types";
import { supabase } from "../auth/authApi";

const bucket = import.meta.env.VITE_SUPABASE_BUCKET ?? "blueprints";

export async function listProjects(token: string): Promise<Project[]> {
  return apiRequest<Project[]>("/projects", token);
}

export async function createProject(token: string, name: string, pdfPath: string): Promise<Project> {
  return apiRequest<Project>("/projects", token, {
    method: "POST",
    body: JSON.stringify({ name, pdf_path: pdfPath })
  });
}

export async function deleteProject(token: string, projectId: string): Promise<ProjectDeleteResult> {
  return apiRequest<ProjectDeleteResult>(`/projects/${projectId}`, token, {
    method: "DELETE"
  });
}

export async function queueIngest(
  token: string,
  projectId: string,
  payload: { pdfPath: string; dpi: number }
): Promise<Job> {
  return apiRequest<Job>(`/projects/${projectId}/ingest`, token, {
    method: "POST",
    body: JSON.stringify({ pdf_path: payload.pdfPath, dpi: payload.dpi })
  });
}

export async function listPages(token: string, projectId: string): Promise<ProjectPage[]> {
  return apiRequest<ProjectPage[]>(`/projects/${projectId}/pages`, token);
}

export async function listEffectiveMarkers(
  token: string,
  projectId: string,
  pageNumber?: number
): Promise<EffectiveMarker[]> {
  const suffix = pageNumber ? `?page_number=${pageNumber}` : "";
  return apiRequest<EffectiveMarker[]>(`/projects/${projectId}/effective-markers${suffix}`, token);
}

export async function uploadBlueprintPdf(file: File, userId: string): Promise<string> {
  const safeFileName = file.name.replace(/[^a-zA-Z0-9._-]/g, "_");
  const path = `${userId}/${Date.now()}_${safeFileName}`;

  const { error } = await supabase.storage.from(bucket).upload(path, file, {
    cacheControl: "3600",
    upsert: true,
    contentType: "application/pdf"
  });

  if (error) {
    throw error;
  }

  return path;
}

export async function getSignedImageUrl(path: string): Promise<string> {
  const { data, error } = await supabase.storage.from(bucket).createSignedUrl(path, 3600);
  if (error || !data?.signedUrl) {
    throw error ?? new Error("Failed to create signed image URL");
  }
  return data.signedUrl;
}
