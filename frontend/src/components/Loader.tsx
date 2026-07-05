import { motion } from "framer-motion";
import { Compass } from "lucide-react";

/** Compass-needle spinner, in keeping with the atlas/cartography motif. */
export default function Loader({ label = "Charting a course…" }: { label?: string }) {
  return (
    <div className="flex flex-col items-center justify-center gap-3 py-12 text-atlas-subtext">
      <motion.div
        animate={{ rotate: 360 }}
        transition={{ repeat: Infinity, duration: 1.6, ease: "linear" }}
      >
        <Compass className="w-8 h-8 text-atlas-accent" strokeWidth={1.5} />
      </motion.div>
      <p className="text-sm font-mono">{label}</p>
    </div>
  );
}
