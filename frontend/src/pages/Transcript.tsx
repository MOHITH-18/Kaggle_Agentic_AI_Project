import { useState } from "react";
import { useSearchParams, Link } from "react-router-dom";
import PageHeader from "@/components/PageHeader";
import Loader from "@/components/Loader";
import CopyButton from "@/components/CopyButton";
import DownloadButton from "@/components/DownloadButton";
import { useTranscript } from "@/hooks/useAtlas";

export default function TranscriptPage() {
  const [params] = useSearchParams();
  const [videoId, setVideoId] = useState(params.get("video_id") ?? "");
  const { mutate, data, isPending } = useTranscript();

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!videoId.trim()) return;
    mutate({ video_id: videoId.trim() });
  }

  return (
    <div>
      <PageHeader
        eyebrow="Module 2"
        title="Transcript Extraction"
        description="Paste a YouTube video ID to pull its full transcript."
      />

      <form onSubmit={handleSubmit} className="flex gap-2 mb-8">
        <input
          value={videoId}
          onChange={(e) => setVideoId(e.target.value)}
          placeholder="Video ID, e.g. dQw4w9WgXcQ"
          className="flex-1 bg-atlas-surface border border-atlas-border rounded-md px-4 py-2.5 text-sm text-atlas-text placeholder:text-atlas-subtext focus:border-atlas-accent outline-none font-mono"
        />
        <button
          type="submit"
          className="px-4 py-2.5 rounded-md bg-atlas-accent text-atlas-bg font-medium text-sm hover:opacity-90"
        >
          Extract
        </button>
      </form>

      {isPending && <Loader label="Pulling transcript…" />}

      {data && (
        <div className="card p-6">
          <div className="flex items-center justify-between mb-4">
            <div>
              <p className="text-xs font-mono text-atlas-subtext">
                {data.language.toUpperCase()} · {data.word_count.toLocaleString()} words
              </p>
            </div>
            <div className="flex gap-2">
              <CopyButton text={data.transcript} />
              <DownloadButton content={data.transcript} filename={`transcript_${data.video_id}.txt`} />
              <Link
                to={`/summary?video_id=${data.video_id}`}
                className="text-xs font-mono px-2.5 py-1.5 rounded-md bg-atlas-accent text-atlas-bg hover:opacity-90"
              >
                Summarize →
              </Link>
            </div>
          </div>
          <p className="text-sm text-atlas-subtext leading-relaxed whitespace-pre-wrap max-h-[60vh] overflow-y-auto">
            {data.transcript}
          </p>
        </div>
      )}
    </div>
  );
}
