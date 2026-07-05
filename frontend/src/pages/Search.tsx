import { useState } from "react";
import { Search as SearchIcon } from "lucide-react";
import { Link } from "react-router-dom";
import PageHeader from "@/components/PageHeader";
import Loader from "@/components/Loader";
import { useSearch } from "@/hooks/useAtlas";

export default function SearchPage() {
  const [query, setQuery] = useState("");
  const { mutate, data, isPending } = useSearch();

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (query.trim().length < 2) return;
    mutate({ query: query.trim(), max_results: 10 });
  }

  return (
    <div>
      <PageHeader
        eyebrow="Module 1"
        title="Search YouTube"
        description="Search by topic and pull structured metadata for every result."
      />

      <form onSubmit={handleSubmit} className="flex gap-2 mb-8">
        <input
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="e.g. Machine Learning"
          className="flex-1 bg-atlas-surface border border-atlas-border rounded-md px-4 py-2.5 text-sm text-atlas-text placeholder:text-atlas-subtext focus:border-atlas-accent outline-none"
        />
        <button
          type="submit"
          className="inline-flex items-center gap-2 px-4 py-2.5 rounded-md bg-atlas-accent text-atlas-bg font-medium text-sm hover:opacity-90"
        >
          <SearchIcon className="w-4 h-4" />
          Search
        </button>
      </form>

      {isPending && <Loader label="Searching YouTube…" />}

      {data && (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {data.results.map((video) => (
            <div key={video.video_id} className="card overflow-hidden flex flex-col">
              <img src={video.thumbnail} alt={video.title} className="w-full aspect-video object-cover" />
              <div className="p-4 flex flex-col gap-2 flex-1">
                <h3 className="font-display text-sm leading-snug line-clamp-2">{video.title}</h3>
                <p className="text-xs text-atlas-subtext">{video.channel}</p>
                <p className="text-xs text-atlas-subtext line-clamp-2 flex-1">{video.description}</p>
                <div className="flex items-center justify-between pt-2 mt-auto">
                  <a
                    href={video.url}
                    target="_blank"
                    rel="noreferrer"
                    className="text-xs font-mono text-atlas-route hover:text-atlas-accent"
                  >
                    Watch ↗
                  </a>
                  <Link
                    to={`/transcript?video_id=${video.video_id}`}
                    className="text-xs font-mono text-atlas-accent hover:underline"
                  >
                    Get transcript →
                  </Link>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
