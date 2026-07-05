import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

export default function MarkdownRenderer({ content }: { content: string }) {
  return (
    <div className="prose-atlas">
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        components={{
          h1: (p) => <h1 className="font-display text-2xl mt-6 mb-3 text-atlas-text" {...p} />,
          h2: (p) => <h2 className="font-display text-xl mt-5 mb-2 text-atlas-text" {...p} />,
          h3: (p) => <h3 className="font-display text-lg mt-4 mb-2 text-atlas-text" {...p} />,
          p: (p) => <p className="text-atlas-subtext leading-relaxed mb-3" {...p} />,
          li: (p) => <li className="text-atlas-subtext leading-relaxed" {...p} />,
          strong: (p) => <strong className="text-atlas-text font-semibold" {...p} />,
          table: (p) => (
            <div className="overflow-x-auto my-4 rounded-md border border-atlas-border">
              <table className="w-full text-sm" {...p} />
            </div>
          ),
          th: (p) => (
            <th className="text-left px-3 py-2 bg-atlas-surface text-atlas-accent font-mono text-xs uppercase tracking-wide border-b border-atlas-border" {...p} />
          ),
          td: (p) => <td className="px-3 py-2 border-b border-atlas-border/50 text-atlas-subtext" {...p} />,
          code: (p) => <code className="font-mono text-atlas-accent bg-atlas-bg px-1.5 py-0.5 rounded text-sm" {...p} />,
        }}
      >
        {content}
      </ReactMarkdown>
    </div>
  );
}
