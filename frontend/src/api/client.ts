/**
 * Central Axios instance + typed request wrappers for the Atlas backend.
 * Every hook in `src/hooks` should import from here rather than calling
 * axios directly, so base URL / error shape stays consistent.
 */
import axios, { AxiosError } from "axios";

export const apiClient = axios.create({
  baseURL: "/api",
  timeout: 60_000,
});

export interface ApiErrorShape {
  detail: string;
}

export function getErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const err = error as AxiosError<ApiErrorShape>;
    return err.response?.data?.detail ?? err.message ?? "Something went wrong.";
  }
  return "Something went wrong.";
}

// --- Types mirrored from backend/schemas/schemas.py ---

export interface VideoResult {
  video_id: string;
  title: string;
  channel: string;
  thumbnail: string;
  description: string;
  published_at: string;
  url: string;
}

export interface SearchResponse {
  query: string;
  results: VideoResult[];
  saved_to: string;
}

export interface TranscriptResponse {
  video_id: string;
  language: string;
  transcript: string;
  word_count: number;
  saved_to: string;
}

export interface SummaryContent {
  overview: string;
  key_concepts: string[];
  important_points: string[];
  examples: string[];
  practical_applications: string[];
  interview_questions: string[];
  summary: string;
}

export interface SummaryResponse {
  video_id: string;
  title: string | null;
  content: SummaryContent;
  saved_to: string;
}

export interface ComparisonResponse {
  video_ids: string[];
  markdown_table: string;
  saved_to: string;
}

export type Difficulty = "easy" | "medium" | "hard";

export interface MCQ {
  question: string;
  options: string[];
  correct_answer: string;
}

export interface AssignmentContent {
  mcqs: MCQ[];
  short_questions: string[];
  long_questions: string[];
  programming_tasks: string[];
  mini_project_ideas: string[];
}

export interface AssignmentResponse {
  source: string;
  difficulty: Difficulty;
  content: AssignmentContent;
  markdown: string;
  saved_to: string;
}

export interface PaperUploadResponse {
  paper_id: string;
  filename: string;
  chunks_indexed: number;
  saved_to: string;
}

export interface SourceChunk {
  paper_id: string;
  chunk_text: string;
  score: number;
}

export interface PaperQueryResponse {
  question: string;
  answer: string;
  sources: SourceChunk[];
  confidence: number;
}

export interface HistoryItem {
  filename: string;
  size_bytes: number;
  modified_at: number;
}

// --- Endpoint wrappers ---

export const AtlasApi = {
  health: () => apiClient.get("/health"),

  search: (query: string, max_results = 10) =>
    apiClient.post<SearchResponse>("/search", { query, max_results }),

  transcript: (video_id: string, languages: string[] = ["en"], transcript?: string) =>
    apiClient.post<TranscriptResponse>("/transcript", { video_id, languages, transcript }),

  summary: (video_id: string, title?: string, transcript?: string) =>
    apiClient.post<SummaryResponse>("/summary", { video_id, title, transcript }),

  comparison: (video_ids: string[]) =>
    apiClient.post<ComparisonResponse>("/comparison", { video_ids }),

  assignment: (params: { video_id?: string; topic?: string; difficulty: Difficulty }) =>
    apiClient.post<AssignmentResponse>("/assignment", params),

  uploadPaper: (file: File) => {
    const formData = new FormData();
    formData.append("file", file);
    return apiClient.post<PaperUploadResponse>("/papers/upload", formData, {
      headers: { "Content-Type": "multipart/form-data" },
    });
  },

  queryPapers: (question: string, paper_id?: string, top_k = 5) =>
    apiClient.post<PaperQueryResponse>("/papers/query", { question, paper_id, top_k }),

  history: () => apiClient.get<HistoryItem[]>("/history"),
};
