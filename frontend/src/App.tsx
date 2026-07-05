import { Routes, Route } from "react-router-dom";
import Sidebar from "@/components/Sidebar";
import Dashboard from "@/pages/Dashboard";
import SearchPage from "@/pages/Search";
import TranscriptPage from "@/pages/Transcript";
import SummaryPage from "@/pages/Summary";
import ComparisonPage from "@/pages/Comparison";
import AssignmentsPage from "@/pages/Assignments";
import PapersPage from "@/pages/Papers";
import HistoryPage from "@/pages/History";

export default function App() {
  return (
    <div className="flex min-h-screen">
      <Sidebar />
      <main className="flex-1 px-6 md:px-10 py-8 max-w-6xl mx-auto w-full">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/search" element={<SearchPage />} />
          <Route path="/transcript" element={<TranscriptPage />} />
          <Route path="/summary" element={<SummaryPage />} />
          <Route path="/comparison" element={<ComparisonPage />} />
          <Route path="/assignments" element={<AssignmentsPage />} />
          <Route path="/papers" element={<PapersPage />} />
          <Route path="/history" element={<HistoryPage />} />
        </Routes>
      </main>
    </div>
  );
}
