import { NavLink } from "react-router-dom";
import {
  Compass,
  Search,
  FileText,
  Sparkles,
  GitCompare,
  ClipboardList,
  BookOpen,
  History,
  LayoutDashboard,
} from "lucide-react";

const NAV = [
  { to: "/", label: "Dashboard", icon: LayoutDashboard, end: true },
  { to: "/search", label: "Search", icon: Search },
  { to: "/transcript", label: "Transcript", icon: FileText },
  { to: "/summary", label: "Summary", icon: Sparkles },
  { to: "/comparison", label: "Comparison", icon: GitCompare },
  { to: "/assignments", label: "Assignments", icon: ClipboardList },
  { to: "/papers", label: "Academic Papers", icon: BookOpen },
  { to: "/history", label: "History", icon: History },
];

export default function Sidebar() {
  return (
    <aside className="hidden md:flex md:w-64 flex-col border-r border-atlas-border bg-atlas-surface/60 shrink-0">
      <div className="flex items-center gap-2 px-6 h-16 border-b border-atlas-border">
        <Compass className="w-5 h-5 text-atlas-accent" strokeWidth={1.75} />
        <span className="font-display text-lg font-semibold tracking-wide">Atlas</span>
      </div>
      <nav className="flex-1 px-3 py-4 space-y-1">
        {NAV.map(({ to, label, icon: Icon, end }) => (
          <NavLink
            key={to}
            to={to}
            end={end}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2 rounded-md text-sm transition-colors ${
                isActive
                  ? "bg-atlas-accent/10 text-atlas-accent border border-atlas-accent/30"
                  : "text-atlas-subtext hover:text-atlas-text hover:bg-atlas-bg/60 border border-transparent"
              }`
            }
          >
            <Icon className="w-4 h-4" strokeWidth={1.75} />
            {label}
          </NavLink>
        ))}
      </nav>
      <div className="px-6 py-4 border-t border-atlas-border text-xs text-atlas-subtext font-mono">
        Powered by Gemini 2.5 Flash
      </div>
    </aside>
  );
}
