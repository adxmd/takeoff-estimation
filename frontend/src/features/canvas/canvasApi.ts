import { apiRequest } from "../../lib/api/client";
import type { BBox, Marker } from "../../lib/api/types";

export async function addManualMarker(
  token: string,
  projectId: string,
  pageId: string,
  symbolId: string,
  bbox: BBox
): Promise<Marker> {
  return apiRequest<Marker>(`/projects/${projectId}/markers`, token, {
    method: "POST",
    body: JSON.stringify({ page_id: pageId, symbol_id: symbolId, action: "add", bbox })
  });
}

export async function addManualRemove(
  token: string,
  projectId: string,
  pageId: string,
  symbolId: string,
  bbox: BBox
): Promise<Marker> {
  return apiRequest<Marker>(`/projects/${projectId}/markers/remove`, token, {
    method: "POST",
    body: JSON.stringify({ page_id: pageId, symbol_id: symbolId, bbox })
  });
}
