import { useState } from "react";
import PageHeader from "@/components/PageHeader";
import Loader from "@/components/Loader";
import MarkdownRenderer from "@/components/MarkdownRenderer";
import CopyButton from "@/components/CopyButton";
import DownloadButton from "@/components/DownloadButton";
import { useAssignment } from "@/hooks/useAtlas";
import type { Difficulty } from "@/api/client";

const DIFFICULTIES: Difficulty[] = ["easy", "medium", "hard"];

export default function AssignmentsPage() {
  const [mode, setMode] = useState<"video" | "topic">("video");
  const [videoId, setVideoId] = useState("");
  const [topic, setTopic] = useState("");
  const [difficulty, setDifficulty] = useState<Difficulty>("medium");
  const { mutate, data, isPending } = useAssignment();

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (mode === "video" && videoId.trim()) mutate({ video_id: videoId.trim(), difficulty });
    if (mode === "topic" && topic.trim()) mutate({ topic: topic.trim(), difficulty });
  }

  return (
    <div>
      <PageHeader
        eyebrow="Module 5"
        title="Assignment Generator"
        description="Generate MCQs, short/long questions, programming tasks, and mini-projects."
      />

      <form onSubmit={handleSubmit} className="mb-8 space-y-3">
        <div className="flex gap-2">
          {(["video", "topic"] as const).map((m) => (
            <button
              key={m}
              type="button"
              onClick={() => setMode(m)}
              className={`px-3 py-1.5 rounded-md text-xs font-mono border ${
                mode === m
                  ? "bg-atlas-accent text-atlas-bg border-atlas-accent"
                  : "border-atlas-border text-atlas-subtext"
              }`}
            >
              {m === "video" ? "From summarized video" : "From raw topic"}
            </button>
          ))}
        </div>

        <div className="grid sm:grid-cols-[1fr,auto,auto] gap-2">
          {mode === "video" ? (
            <input
              value={videoId}
              onChange={(e) => setVideoId(e.target.value)}
              placeholder="Video ID (must be summarized already)"
              className="bg-atlas-surface border border-atlas-border rounded-md px-4 py-2.5 text-sm font-mono placeholder:text-atlas-subtext focus:border-atlas-accent outline-none"
            />
          ) : (
            <input
              value={topic}
              onChange={(e) => setTopic(e.target.value)}
              placeholder="Topic, e.g. Binary Search Trees"
              className="bg-atlas-surface border border-atlas-border rounded-md px-4 py-2.5 text-sm placeholder:text-atlas-subtext focus:border-atlas-accent outline-none"
            />
          )}
          <select
            value={difficulty}
            onChange={(e) => setDifficulty(e.target.value as Difficulty)}
            className="bg-atlas-surface border border-atlas-border rounded-md px-3 py-2.5 text-sm capitalize"
          >
            {DIFFICULTIES.map((d) => (
              <option key={d} value={d}>
                {d}
              </option>
            ))}
          </select>
          <button
            type="submit"
            className="px-4 py-2.5 rounded-md bg-atlas-accent text-atlas-bg font-medium text-sm hover:opacity-90"
          >
            Generate
          </button>
        </div>
      </form>

      {isPending && <Loader label="Setting the exam…" />}

      {data && (
        <div className="card p-6">
          <div className="flex items-center justify-between mb-4">
            <p className="label-eyebrow">
              {data.source} · {data.difficulty}
            </p>
            <div className="flex gap-2">
              <CopyButton text={data.markdown} />
              <DownloadButton content={data.markdown} filename={`assignment_${data.source}.md`} />
            </div>
          </div>
          <MarkdownRenderer content={data.markdown} />
        </div>
      )}
    </div>
  );
}
