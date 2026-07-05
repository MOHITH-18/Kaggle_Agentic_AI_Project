import { FileJson, FileText as FileTextIcon } from "lucide-react";
import PageHeader from "@/components/PageHeader";
import Loader from "@/components/Loader";
import { useHistory } from "@/hooks/useAtlas";

function formatBytes(bytes: number) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / 1024 / 1024).toFixed(1)} MB`;
}

export default function HistoryPage() {
  const { data, isLoading } = useHistory();

  return (
    <div>
      <PageHeader
        eyebrow="Archive"
        title="History"
        description="Every search, transcript, summary, comparison, and assignment ever generated, straight from pipeline_output/."
      />

      {isLoading && <Loader label="Unrolling the archive…" />}

      {data && data.length === 0 && (
        <div className="card p-10 text-center text-atlas-subtext text-sm">
          Nothing here yet — run a module and it'll show up.
        </div>
      )}

      {data && data.length > 0 && (
        <div className="card divide-y divide-atlas-border">
          {data.map((item) => (
            <div key={item.filename} className="flex items-center gap-3 px-5 py-3">
              {item.filename.endsWith(".json") ? (
                <FileJson className="w-4 h-4 text-atlas-accent shrink-0" />
              ) : (
                <FileTextIcon className="w-4 h-4 text-atlas-route shrink-0" />
              )}
              <span className="text-sm font-mono text-atlas-text flex-1 truncate">{item.filename}</span>
              <span className="text-xs text-atlas-subtext font-mono">{formatBytes(item.size_bytes)}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
