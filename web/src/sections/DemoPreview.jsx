import { Link } from "react-router-dom";
import { ArrowRight } from "lucide-react";
import SectionHeading from "../components/SectionHeading.jsx";

const tiles = [
  { label: "Sample goals", value: "3 records", note: "Milestone ratios" },
  { label: "Sample tasks", value: "Check, filter, add", note: "This tab only" },
  { label: "Assistant", value: "Scripted replies", note: "No model call" },
];

export default function DemoPreview() {
  return (
    <section id="preview" className="mx-auto max-w-6xl px-5 py-20">
      <div className="glass overflow-hidden rounded-3xl">
        <div className="grid gap-8 p-6 sm:p-10 lg:grid-cols-[1.1fr_0.9fr] lg:items-center">
          <div>
            <SectionHeading
              kicker="04  /  Demo"
              title="A dashboard you can click, filled with sample records."
              text="Open the preview to move through overview, profile, goals, tasks, memory, analytics, activity, and a scripted assistant. Every figure is labeled. Nothing is monitored, saved, or sent to a model."
            />
            <Link
              to="/demo"
              className="mt-8 inline-flex items-center gap-2 rounded-full bg-accent px-5 py-2.5 text-sm font-medium text-ink transition hover:bg-[#e78445]"
            >
              Open the demo dashboard
              <ArrowRight size={16} />
            </Link>
          </div>
          <div className="grid gap-3">
            {tiles.map((tile) => (
              <div key={tile.label} className="rounded-2xl border border-white/10 bg-ink/40 px-4 py-4">
                <p className="font-mono text-[10px] uppercase tracking-[0.16em] text-mist">{tile.label}</p>
                <p className="mt-1 font-display text-xl">{tile.value}</p>
                <p className="text-sm text-secondary">{tile.note}</p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}
