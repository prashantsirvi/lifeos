import SectionHeading from "../components/SectionHeading.jsx";
import { roadmap } from "../data/content.js";

export default function Roadmap() {
  return (
    <section id="roadmap" className="mx-auto max-w-6xl px-5 py-20">
      <SectionHeading
        kicker="05  /  Roadmap"
        title="Seven phases. This site is the front door to the first."
        text="Phase 1 is the personal core. Later phases add analysis, agents, search, an assistant, and presence. They are listed so the sequence is visible, not because they are finished."
      />

      <ol className="relative mt-12 space-y-4 border-l border-white/15 pl-6">
        {roadmap.map((item) => {
          const current = item.state === "Current";
          return (
            <li key={item.phase} className="relative">
              <span
                className={`absolute -left-[1.85rem] top-5 h-3 w-3 rounded-full border ${
                  current ? "border-accent bg-accent shadow-[0_0_12px_#D96B27]" : "border-secondary bg-ink"
                }`}
              />
              <article className={`rounded-2xl border p-5 ${current ? "border-accent/50 bg-accent/10" : "border-white/10 bg-[#102226]/70"}`}>
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <p className="font-mono text-[11px] uppercase tracking-[0.18em] text-mist">Phase {item.phase}</p>
                  <span className={`rounded-full px-2.5 py-1 font-mono text-[10px] uppercase tracking-wide ${current ? "bg-accent text-ink" : "border border-white/15 text-mist"}`}>
                    {item.state}
                  </span>
                </div>
                <h3 className="mt-2 font-display text-2xl">{item.title}</h3>
                <p className="mt-2 max-w-3xl text-sm leading-6 text-mist">{item.text}</p>
              </article>
            </li>
          );
        })}
      </ol>
    </section>
  );
}
