import { apiRequest } from "../../lib/api/client";
import type { DetectRequest, Job } from "../../lib/api/types";

export async function queueDetectJob(
  token: string,
  projectId: string,
  payload: DetectRequest
): Promise<Job> {
  return apiRequest<Job>(`/projects/${projectId}/jobs/detect`, token, {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export async function getJob(token: string, jobId: string): Promise<Job> {
  return apiRequest<Job>(`/jobs/${jobId}`, token);
}
