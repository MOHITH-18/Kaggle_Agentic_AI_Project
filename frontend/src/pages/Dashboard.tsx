import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import { Search, FileText, Sparkles, GitCompare, ClipboardList, BookOpen } from "lucide-react";
import PageHeader from "@/components/PageHeader";

const MODULES = [
  { to: "/search", icon: Search, title: "Search", desc: "Find YouTube videos on any topic." },
  { to: "/transcript", icon: FileText, title: "Transcript", desc: "Pull the full transcript of a video." },
  { to: "/summary", icon: Sparkles, title: "Summary", desc: "Turn a transcript into a study guide." },
  { to: "/comparison", icon: GitCompare, title: "Comparison", desc: "Compare multiple summarized videos." },
  { to: "/assignments", icon: ClipboardList, title: "Assignments", desc: "Generate MCQs, tasks, and projects." },
  { to: "/papers", icon: BookOpen, title: "Academic Papers", desc: "Ask questions across uploaded PDFs." },
];

export default function Dashboard() {
  return (
    <div>
      <PageHeader
        eyebrow="Atlas · Educational AI"
        title="Chart a course through anything you're learning."
        description="Search YouTube, extract transcripts, generate study guides, compare teaching styles, build assignments, and query academic papers — all in one place."
      />
      <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {MODULES.map(({ to, icon: Icon, title, desc }, i) => (
          <motion.div
            key={to}
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.05, duration: 0.35 }}
          >
            <Link
              to={to}
              className="card p-5 flex flex-col gap-3 h-full hover:border-atlas-accent/50 transition-colors group"
            >
              <Icon className="w-5 h-5 text-atlas-accent" strokeWidth={1.75} />
              <div>
                <h3 className="font-display text-lg text-atlas-text group-hover:text-atlas-accent transition-colors">
                  {title}
                </h3>
                <p className="text-sm text-atlas-subtext mt-1">{desc}</p>
              </div>
            </Link>
          </motion.div>
        ))}
      </div>
    </div>
  );
}
