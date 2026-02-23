import type { ApiEnvelope } from "./types";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1";

export class ApiError extends Error {
  readonly status: number;
  readonly code: string;
  readonly details: unknown;

  constructor(message: string, status: number, code: string, details: unknown) {
    super(message);
    this.status = status;
    this.code = code;
    this.details = details;
  }
}

export async function apiRequest<T>(
  path: string,
  token: string,
  options: RequestInit = {}
): Promise<T> {
  const headers = new Headers(options.headers);
  headers.set("Authorization", `Bearer ${token}`);
  if (!headers.has("Content-Type") && options.body && !(options.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers
  });

  if (!response.ok) {
    let message = "Request failed";
    let code = "UNKNOWN";
    let details: unknown = null;

    try {
      const payload = await response.json();
      if (payload?.error) {
        message = payload.error.message ?? message;
        code = payload.error.code ?? code;
        details = payload.error.details ?? null;
      }
    } catch {
      // Ignore JSON parse errors and keep fallback message.
    }

    throw new ApiError(message, response.status, code, details);
  }

  const envelope = (await response.json()) as ApiEnvelope<T>;
  return envelope.data;
}
