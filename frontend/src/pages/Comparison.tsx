import { useState } from "react";
import { Plus, X } from "lucide-react";
import PageHeader from "@/components/PageHeader";
import Loader from "@/components/Loader";
import MarkdownRenderer from "@/components/MarkdownRenderer";
import CopyButton from "@/components/CopyButton";
import DownloadButton from "@/components/DownloadButton";
import { useComparison } from "@/hooks/useAtlas";

export default function ComparisonPage() {
  const [ids, setIds] = useState<string[]>(["", ""]);
  const { mutate, data, isPending } = useComparison();

  function updateId(index: number, value: string) {
    setIds((prev) => prev.map((v, i) => (i === index ? value : v)));
  }

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    const clean = ids.map((v) => v.trim()).filter(Boolean);
    if (clean.length < 2) return;
    mutate(clean);
  }

  return (
    <div>
      <PageHeader
        eyebrow="Module 4"
        title="Video Comparison"
        description="Compare teaching quality, depth, and audience fit across already-summarized videos."
      />

      <form onSubmit={handleSubmit} className="mb-8 space-y-2">
        {ids.map((id, i) => (
          <div key={i} className="flex gap-2">
            <input
              value={id}
              onChange={(e) => updateId(i, e.target.value)}
              placeholder={`Video ID #${i + 1} (must be summarized already)`}
              className="flex-1 bg-atlas-surface border border-atlas-border rounded-md px-4 py-2.5 text-sm font-mono placeholder:text-atlas-subtext focus:border-atlas-accent outline-none"
            />
            {ids.length > 2 && (
              <button
                type="button"
                onClick={() => setIds((prev) => prev.filter((_, idx) => idx !== i))}
                className="px-3 rounded-md border border-atlas-border text-atlas-subtext hover:text-atlas-text"
              >
                <X className="w-4 h-4" />
              </button>
            )}
          </div>
        ))}
        <div className="flex gap-2 pt-1">
          <button
            type="button"
            onClick={() => setIds((prev) => [...prev, ""])}
            className="inline-flex items-center gap-1.5 text-sm text-atlas-subtext hover:text-atlas-accent"
          >
            <Plus className="w-4 h-4" /> Add video
          </button>
          <button
            type="submit"
            className="ml-auto px-4 py-2 rounded-md bg-atlas-accent text-atlas-bg font-medium text-sm hover:opacity-90"
          >
            Compare
          </button>
        </div>
      </form>

      {isPending && <Loader label="Weighing the options…" />}

      {data && (
        <div className="card p-6">
          <div className="flex items-center justify-between mb-4">
            <p className="label-eyebrow">Comparison</p>
            <div className="flex gap-2">
              <CopyButton text={data.markdown_table} />
              <DownloadButton content={data.markdown_table} filename="comparison.md" />
            </div>
          </div>
          <MarkdownRenderer content={data.markdown_table} />
        </div>
      )}
    </div>
  );
}
