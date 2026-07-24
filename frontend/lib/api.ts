export type Lead = {
  id: number;
  name: string;
  niche: string;
  location: string;
  email: string;
  website: string | null;
  has_website: boolean;
  is_email_sent: boolean;
  created_at: string;
};

export type Draft = {
  id: number;
  subject: string;
  body: string;
  qa_score: number | null;
  qa_feedback: string | null;
  rewrite_count: number;
  approved: boolean;
  sent: boolean;
  created_at: string;
};

export type WeeklyReport = {
  id: number;
  week_start: string;
  week_end: string;
  total_emails_sent: number;
  niche_breakdown: Record<string, number>;
  response_breakdown: Record<string, number>;
  ai_insight_summary: string;
  created_at: string;
};

export type PipelineStatus = { running: boolean; last_log: string[] };

const API_BASE = "http://127.0.0.1:8000";

async function apiFetch<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: { "Content-Type": "application/json", ...(options?.headers || {}) },
    cache: "no-store",
  });
  if (!res.ok) throw new Error(`API error ${res.status}: ${await res.text()}`);
  return res.json();
}

export const api = {
  runPipeline: (niche: string, location: string) =>
    apiFetch<{ status: string }>("/pipeline/run", {
      method: "POST",
      body: JSON.stringify({ niche, location }),
    }),
  pipelineStatus: () => apiFetch<PipelineStatus>("/pipeline/status"),
  listLeads: (params?: { niche?: string; sent?: boolean }) => {
    const q = new URLSearchParams();
    if (params?.niche) q.set("niche", params.niche);
    if (params?.sent !== undefined) q.set("sent", String(params.sent));
    const qs = q.toString();
    return apiFetch<Lead[]>(`/leads${qs ? `?${qs}` : ""}`);
  },
  getDrafts: (businessId: number) => apiFetch<Draft[]>(`/leads/${businessId}/drafts`),
  getWeeklyReports: () => apiFetch<WeeklyReport[]>("/reports/weekly"),
  logResponse: (businessId: number, status: string, notes?: string) =>
    apiFetch(`/responses/${businessId}`, {
      method: "POST",
      body: JSON.stringify({ status, notes }),
    }),
};
