import { apiRequest } from "../../lib/api/client";
import type { SymbolItem } from "../../lib/api/types";

export async function listSymbols(token: string, projectId: string): Promise<SymbolItem[]> {
  return apiRequest<SymbolItem[]>(`/projects/${projectId}/symbols`, token);
}

export async function createPresetSymbol(
  token: string,
  projectId: string,
  payload: { presetKey: string; name: string }
): Promise<SymbolItem> {
  return apiRequest<SymbolItem>(`/projects/${projectId}/symbols/preset`, token, {
    method: "POST",
    body: JSON.stringify({ preset_key: payload.presetKey, name: payload.name })
  });
}

export async function createCustomSymbol(
  token: string,
  projectId: string,
  payload: {
    name: string;
    pageId: string;
    bbox: { x: number; y: number; w: number; h: number };
  }
): Promise<SymbolItem> {
  return apiRequest<SymbolItem>(`/projects/${projectId}/symbols/custom`, token, {
    method: "POST",
    body: JSON.stringify({
      name: payload.name,
      page_id: payload.pageId,
      bbox: payload.bbox
    })
  });
}

export async function updateSymbolPrice(
  token: string,
  projectId: string,
  symbolId: string,
  unitPrice: number
): Promise<SymbolItem> {
  return apiRequest<SymbolItem>(`/projects/${projectId}/symbols/${symbolId}/price`, token, {
    method: "PATCH",
    body: JSON.stringify({ unit_price: unitPrice })
  });
}
