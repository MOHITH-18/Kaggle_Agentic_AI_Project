import { useRef, useState } from "react";
import { UploadCloud, FileCheck2 } from "lucide-react";
import PageHeader from "@/components/PageHeader";
import Loader from "@/components/Loader";
import { useUploadPaper, useQueryPapers } from "@/hooks/useAtlas";

export default function PapersPage() {
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [question, setQuestion] = useState("");
  const uploadMutation = useUploadPaper();
  const queryMutation = useQueryPapers();

  function handleFileChange(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (file) uploadMutation.mutate(file);
  }

  function handleAsk(e: React.FormEvent) {
    e.preventDefault();
    if (!question.trim()) return;
    queryMutation.mutate({
      question: question.trim(),
      paper_id: uploadMutation.data?.paper_id,
    });
  }

  return (
    <div>
      <PageHeader
        eyebrow="Module 6"
        title="Academic Papers RAG"
        description="Upload a PDF, then ask questions grounded in its content — powered by LlamaIndex, LanceDB, and Gemini."
      />

      <div className="card p-6 mb-6">
        <input ref={fileInputRef} type="file" accept="application/pdf" className="hidden" onChange={handleFileChange} />
        <button
          onClick={() => fileInputRef.current?.click()}
          className="w-full border-2 border-dashed border-atlas-border rounded-lg py-10 flex flex-col items-center gap-2 text-atlas-subtext hover:border-atlas-accent hover:text-atlas-accent transition-colors"
        >
          <UploadCloud className="w-6 h-6" />
          <span className="text-sm">Click to upload a PDF paper</span>
        </button>

        {uploadMutation.isPending && <Loader label="Chunking and embedding…" />}

        {uploadMutation.data && (
          <div className="mt-4 flex items-center gap-2 text-sm text-atlas-accent">
            <FileCheck2 className="w-4 h-4" />
            {uploadMutation.data.filename} indexed · {uploadMutation.data.chunks_indexed} chunks
          </div>
        )}
      </div>

      <form onSubmit={handleAsk} className="flex gap-2 mb-8">
        <input
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Ask a question about the uploaded paper(s)…"
          className="flex-1 bg-atlas-surface border border-atlas-border rounded-md px-4 py-2.5 text-sm placeholder:text-atlas-subtext focus:border-atlas-accent outline-none"
        />
        <button
          type="submit"
          className="px-4 py-2.5 rounded-md bg-atlas-accent text-atlas-bg font-medium text-sm hover:opacity-90"
        >
          Ask
        </button>
      </form>

      {queryMutation.isPending && <Loader label="Searching the archive…" />}

      {queryMutation.data && (
        <div className="space-y-4">
          <div className="card p-6">
            <div className="flex items-center justify-between mb-2">
              <p className="label-eyebrow">Answer</p>
              <p className="text-xs font-mono text-atlas-subtext">
                Confidence: {(queryMutation.data.confidence * 100).toFixed(0)}%
              </p>
            </div>
            <p className="text-atlas-text leading-relaxed">{queryMutation.data.answer}</p>
          </div>

          {queryMutation.data.sources.length > 0 && (
            <div className="card p-6">
              <p className="label-eyebrow mb-3">Sources</p>
              <div className="space-y-3">
                {queryMutation.data.sources.map((s, i) => (
                  <div key={i} className="border-l-2 border-atlas-border pl-4">
                    <p className="text-xs font-mono text-atlas-subtext mb-1">
                      Paper {s.paper_id} · score {s.score.toFixed(2)}
                    </p>
                    <p className="text-sm text-atlas-subtext leading-relaxed line-clamp-3">{s.chunk_text}</p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
