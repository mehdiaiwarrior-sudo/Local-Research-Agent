"use client";

export const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
export const WS_URL = process.env.NEXT_PUBLIC_WS_URL || "ws://127.0.0.1:8000";

export type ResearchEvent = {
  node: string;
  payload: any;
};

export type DocumentInfo = {
  source_id: string;
  filename: string;
  source_type: string;
  chunks: number;
  preview: string;
};

export type SearchResult = {
  score: number;
  text: string;
  filename: string;
  source_type: string;
  source_id: string;
};

export type HistoryItem = {
  id: string;
  topic: string;
  iterations: number;
  created_at: string;
  report_chars: number;
};

export type HistoryDetail = {
  id: string;
  topic: string;
  report: string;
  plan: string[];
  sources: { title: string; url: string; summary: string }[];
  critique: string;
  iterations: number;
  created_at: string;
};

export async function uploadDocument(file: File) {
  const form = new FormData();
  form.append("file", file);
  const res = await fetch(`${API_URL}/documents/upload`, { method: "POST", body: form });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function searchDocuments(query: string, topK = 6) {
  const res = await fetch(`${API_URL}/documents/search?q=${encodeURIComponent(query)}&top_k=${topK}`);
  if (!res.ok) throw new Error(await res.text());
  return res.json() as Promise<{ query: string; results: SearchResult[] }>;
}

export async function listDocuments() {
  const res = await fetch(`${API_URL}/documents/list`);
  if (!res.ok) throw new Error(await res.text());
  return res.json() as Promise<{ documents: DocumentInfo[]; total: number }>;
}

export async function exportReport(markdown: string, format: "pdf" | "docx", filename = "report"): Promise<Blob> {
  const res = await fetch(`${API_URL}/reports/export/${format}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ markdown, filename }),
  });
  if (!res.ok) throw new Error(await res.text());
  return res.blob();
}

export async function listHistory(limit = 50) {
  const res = await fetch(`${API_URL}/history?limit=${limit}`);
  if (!res.ok) throw new Error(await res.text());
  return res.json() as Promise<{ researches: HistoryItem[] }>;
}

export async function getHistory(id: string) {
  const res = await fetch(`${API_URL}/history/${id}`);
  if (!res.ok) throw new Error(await res.text());
  return res.json() as Promise<HistoryDetail>;
}

export async function deleteHistory(id: string) {
  const res = await fetch(`${API_URL}/history/${id}`, { method: "DELETE" });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}