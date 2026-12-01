import { useState } from "react";
import {
  Brain,
  Eye,
  LineChart,
  MessageSquare,
  Network,
  Target,
  Workflow,
} from "lucide-react";
import SectionHeading from "../components/SectionHeading.jsx";
import { systems } from "../data/content.js";

const icons = {
  memory: Brain,
  goals: Target,
  observation: Eye,
  analysis: LineChart,
  automation: Workflow,
  devices: Network,
  assistant: MessageSquare,
};

const spans = {
  memory: "xl:col-span-3",
  goals: "xl:col-span-3",
  observation: "xl:col-span-2",
  analysis: "xl:col-span-2",
  automation: "xl:col-span-2",
  devices: "xl:col-span-3",
  assistant: "xl:col-span-3",
};

export default function Systems() {
  const [activeId, setActiveId] = useState(systems[0].id);
  const active = systems.find((item) => item.id === activeId) ?? systems[0];
  const ActiveIcon = icons[active.id];

  return (
    <section id="systems" className="mx-auto max-w-6xl px-5 py-20">
      <SectionHeading
        kicker="02  /  Systems"
        title="Seven cores of the operating model."
        text="Each card is a part of the design. Phase labels say when that part is meant to arrive. Learn more opens the note for that system."
      />

      <div className="mt-12 grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-6">
        {systems.map((system) => {
          const Icon = icons[system.id];
          const selected = system.id === active.id;
          return (
            <article
              key={system.id}
              className={`module-card rounded-2xl border bg-[#102226]/80 p-5 ${spans[system.id]} ${
                selected ? "border-accent/70" : "border-white/10"
              }`}
            >
              <div className="flex items-start justify-between gap-3">
                <span className="grid h-11 w-11 place-items-center rounded-xl border border-white/10 bg-primary text-secondary">
                  <Icon size={20} />
                </span>
                <span className="font-mono text-[10px] uppercase tracking-[0.16em] text-mist">{system.phase}</span>
              </div>
              <h3 className="mt-5 font-display text-xl">{system.name}</h3>
              <p className="mt-2 text-sm leading-6 text-mist">{system.summary}</p>
              <button
                type="button"
                className="mt-5 text-sm font-medium text-accent transition hover:text-[#f0a06a]"
                aria-expanded={selected}
                onClick={() => {
                  setActiveId(system.id);
                  document.getElementById("system-detail")?.scrollIntoView({ behavior: "smooth", block: "nearest" });
                }}
              >
                {selected ? "Viewing" : "Learn more"}
              </button>
            </article>
          );
        })}
      </div>

      <article id="system-detail" className="glass mt-4 rounded-2xl p-6 sm:p-8">
        <div className="flex flex-wrap items-center gap-3">
          <span className="grid h-11 w-11 place-items-center rounded-xl bg-accent/15 text-accent">
            <ActiveIcon size={20} />
          </span>
          <div>
            <p className="font-mono text-[11px] uppercase tracking-[0.16em] text-secondary">{active.phase}</p>
            <h3 className="font-display text-2xl">{active.name}</h3>
          </div>
        </div>
        <p className="mt-4 max-w-3xl text-sm leading-7 text-mist">{active.detail}</p>
        <ul className="mt-5 flex flex-wrap gap-2">
          {active.keeps.map((item) => (
            <li key={item} className="rounded-full border border-white/10 px-3 py-1 font-mono text-[11px] text-neutral/80">
              {item}
            </li>
          ))}
        </ul>
      </article>
    </section>
  );
}
