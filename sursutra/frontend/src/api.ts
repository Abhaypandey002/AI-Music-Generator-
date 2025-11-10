export type StylePreset = "hiphop" | "lofi" | "ballad" | "festival";

export interface GeneratePayload {
  style: StylePreset;
  mood: string;
  bpm: number;
  key: string;
  duration_sec: number;
  seed: number;
  use_indian_instruments: boolean;
  enable_drums_sfx: boolean;
  melody_ref_base64?: string | null;
}

export interface GenerationJobResult {
  job_id: string;
  status: "queued" | "running" | "done" | "error";
  result?: {
    mix_wav_url: string;
    mix_mp3_url: string;
    stems: Record<string, string>;
    seed: number;
    lufs: number;
  } | null;
  error?: string | null;
}

const API_URL = (import.meta.env.VITE_API_URL as string | undefined) ?? "http://localhost:8000";

async function request<T>(url: string, init?: RequestInit): Promise<T> {
  const response = await fetch(url, init);
  if (!response.ok) {
    const message = await response.text();
    throw new Error(message || `HTTP ${response.status}`);
  }
  return (await response.json()) as T;
}

export async function postGenerate(payload: GeneratePayload) {
  return request<{ job_id: string; status: string }>(`${API_URL}/generate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export async function pollJob(jobId: string): Promise<GenerationJobResult> {
  return request<GenerationJobResult>(`${API_URL}/jobs/${jobId}`);
}

