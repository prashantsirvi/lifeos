import { useState } from "react";
import { analyticsSets } from "../../data/demo.js";

export default function AnalyticsPanel() {
  const [range, setRange] = useState("week");
  const set = analyticsSets[range];

  return (
    <div className="space-y-5">
      <header>
        <p className="font-mono text-[11px] uppercase tracking-[0.18em] text-secondary">Analytics</p>
        <h1 className="mt-1 font-display text-3xl">Illustrative chart</h1>
        <p className="mt-2 max-w-2xl text-sm leading-6 text-mist">
          The bars are drawn for the layout. They are not a behavior model and they are not calculated from activity on this machine.
        </p>
      </header>

      <div className="flex gap-2">
        {[
          ["week", "Sample week"],
          ["month", "Sample month"],
        ].map(([id, label]) => (
          <button
            key={id}
            type="button"
            onClick={() => setRange(id)}
            className={`rounded-full px-3 py-1.5 text-sm ${
              range === id ? "bg-accent text-ink" : "border border-white/15"
            }`}
          >
            {label}
          </button>
        ))}
      </div>

      <article className="rounded-2xl border border-white/10 bg-[#102226]/80 p-5">
        <div className="flex flex-wrap items-end justify-between gap-3">
          <div>
            <p className="font-mono text-[10px] uppercase tracking-[0.16em] text-mist">{set.label}</p>
            <p className="mt-1 text-sm text-neutral">Focus shape · {set.focus}</p>
          </div>
          <p className="text-sm text-secondary">{set.completion}</p>
        </div>
        <div className="mt-6 flex h-44 items-end gap-3" aria-hidden="true">
          {set.bars.map((height, index) => (
            <div key={set.days[index]} className="flex h-full flex-1 flex-col justify-end gap-2">
              <div
                className="w-full shrink-0 rounded-t-md bg-gradient-to-t from-primary to-accent"
                style={{ height: `${Math.round(height * 1.35)}px` }}
              />
              <span className="text-center font-mono text-[10px] text-mist">{set.days[index]}</span>
            </div>
          ))}
        </div>
      </article>
    </div>
  );
}
