import { Download } from "lucide-react";

interface Props {
  content: string;
  filename: string;
  mimeType?: string;
}

/** Triggers a client-side file download of already-fetched content. */
export default function DownloadButton({ content, filename, mimeType = "text/plain" }: Props) {
  function handleDownload() {
    const blob = new Blob([content], { type: mimeType });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
  }

  return (
    <button
      onClick={handleDownload}
      className="inline-flex items-center gap-1.5 text-xs font-mono px-2.5 py-1.5 rounded-md border border-atlas-border text-atlas-subtext hover:text-atlas-accent hover:border-atlas-accent transition-colors"
    >
      <Download className="w-3.5 h-3.5" />
      Download
    </button>
  );
}
