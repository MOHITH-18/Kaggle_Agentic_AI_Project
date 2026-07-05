import { useState } from "react";
import { useSearchParams } from "react-router-dom";
import PageHeader from "@/components/PageHeader";
import Loader from "@/components/Loader";
import DownloadButton from "@/components/DownloadButton";
import { useSummary } from "@/hooks/useAtlas";
import type { SummaryContent } from "@/api/client";

const SECTIONS: { key: keyof Omit<SummaryContent, "overview" | "summary">; label: string }[] = [
  { key: "key_concepts", label: "Key Concepts" },
  { key: "important_points", label: "Important Points" },
  { key: "examples", label: "Examples" },
  { key: "practical_applications", label: "Practical Applications" },
  { key: "interview_questions", label: "Interview Questions" },
];

export default function SummaryPage() {
  const [params] = useSearchParams();
  const [videoId, setVideoId] = useState(params.get("video_id") ?? "");
  const [title, setTitle] = useState("");
  const { mutate, data, isPending } = useSummary();

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!videoId.trim()) return;
    mutate({ video_id: videoId.trim(), title: title.trim() || undefined });
  }

  return (
    <div>
      <PageHeader
        eyebrow="Module 3"
        title="AI Summarization"
        description="Generate a structured study guide from a video's transcript, using Gemini 2.5 Flash."
      />

      <form onSubmit={handleSubmit} className="grid sm:grid-cols-[1fr,1fr,auto] gap-2 mb-8">
        <input
          value={videoId}
          onChange={(e) => setVideoId(e.target.value)}
          placeholder="Video ID (must have a transcript already)"
          className="bg-atlas-surface border border-atlas-border rounded-md px-4 py-2.5 text-sm font-mono placeholder:text-atlas-subtext focus:border-atlas-accent outline-none"
        />
        <input
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          placeholder="Title (optional)"
          className="bg-atlas-surface border border-atlas-border rounded-md px-4 py-2.5 text-sm placeholder:text-atlas-subtext focus:border-atlas-accent outline-none"
        />
        <button
          type="submit"
          className="px-4 py-2.5 rounded-md bg-atlas-accent text-atlas-bg font-medium text-sm hover:opacity-90"
        >
          Summarize
        </button>
      </form>

      {isPending && <Loader label="Reading between the lines…" />}

      {data && (
        <div className="space-y-6">
          <div className="card p-6">
            <div className="flex items-center justify-between mb-2">
              <p className="label-eyebrow">Overview</p>
              <DownloadButton content={JSON.stringify(data, null, 2)} filename={`summary_${data.video_id}.json`} mimeType="application/json" />
            </div>
            <p className="text-atlas-text leading-relaxed">{data.content.overview}</p>
          </div>

          {SECTIONS.map(({ key, label }) => (
            <div key={key} className="card p-6">
              <p className="label-eyebrow mb-3">{label}</p>
              <ul className="space-y-2">
                {data.content[key].map((item, i) => (
                  <li key={i} className="text-sm text-atlas-subtext leading-relaxed pl-4 border-l-2 border-atlas-border">
                    {item}
                  </li>
                ))}
              </ul>
            </div>
          ))}

          <div className="card p-6">
            <p className="label-eyebrow mb-2">Summary</p>
            <p className="text-sm text-atlas-subtext leading-relaxed">{data.content.summary}</p>
          </div>
        </div>
      )}
    </div>
  );
}
