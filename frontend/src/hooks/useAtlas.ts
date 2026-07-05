/**
 * TanStack Query hooks wrapping every Atlas endpoint. Components should
 * consume these instead of calling AtlasApi directly, so caching,
 * invalidation, and loading/error states stay uniform across pages.
 */
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import toast from "react-hot-toast";
import { AtlasApi, Difficulty, getErrorMessage } from "@/api/client";

export function useSearch() {
  return useMutation({
    mutationFn: ({ query, max_results }: { query: string; max_results?: number }) =>
      AtlasApi.search(query, max_results).then((r) => r.data),
    onError: (err) => toast.error(getErrorMessage(err)),
  });
}

export function useTranscript() {
  return useMutation({
    mutationFn: ({ video_id, languages, transcript }: { video_id: string; languages?: string[]; transcript?: string }) =>
      AtlasApi.transcript(video_id, languages, transcript).then((r) => r.data),
    onSuccess: () => toast.success("Transcript extracted"),
    onError: (err) => toast.error(getErrorMessage(err)),
  });
}

export function useSummary() {
  return useMutation({
    mutationFn: ({ video_id, title, transcript }: { video_id: string; title?: string; transcript?: string }) =>
      AtlasApi.summary(video_id, title, transcript).then((r) => r.data),
    onSuccess: () => toast.success("Summary generated"),
    onError: (err) => toast.error(getErrorMessage(err)),
  });
}

export function useComparison() {
  return useMutation({
    mutationFn: (video_ids: string[]) => AtlasApi.comparison(video_ids).then((r) => r.data),
    onSuccess: () => toast.success("Comparison ready"),
    onError: (err) => toast.error(getErrorMessage(err)),
  });
}

export function useAssignment() {
  return useMutation({
    mutationFn: (params: { video_id?: string; topic?: string; difficulty: Difficulty }) =>
      AtlasApi.assignment(params).then((r) => r.data),
    onSuccess: () => toast.success("Assignment generated"),
    onError: (err) => toast.error(getErrorMessage(err)),
  });
}

export function useUploadPaper() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (file: File) => AtlasApi.uploadPaper(file).then((r) => r.data),
    onSuccess: () => {
      toast.success("Paper indexed");
      qc.invalidateQueries({ queryKey: ["history"] });
    },
    onError: (err) => toast.error(getErrorMessage(err)),
  });
}

export function useQueryPapers() {
  return useMutation({
    mutationFn: ({ question, paper_id, top_k }: { question: string; paper_id?: string; top_k?: number }) =>
      AtlasApi.queryPapers(question, paper_id, top_k).then((r) => r.data),
    onError: (err) => toast.error(getErrorMessage(err)),
  });
}

export function useHistory() {
  return useQuery({
    queryKey: ["history"],
    queryFn: () => AtlasApi.history().then((r) => r.data),
  });
}
