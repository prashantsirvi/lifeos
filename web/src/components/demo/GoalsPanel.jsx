import { useState } from "react";
import { milestoneProgress, sampleGoals } from "../../data/demo.js";

export default function GoalsPanel() {
  const [openId, setOpenId] = useState(sampleGoals[0].id);

  return (
    <div className="space-y-5">
      <header>
        <p className="font-mono text-[11px] uppercase tracking-[0.18em] text-secondary">Goals</p>
        <h1 className="mt-1 font-display text-3xl">Sample goals</h1>
        <p className="mt-2 max-w-2xl text-sm leading-6 text-mist">
          Progress = completed milestones / total milestones. These milestones are sample data and cannot be edited.
        </p>
      </header>

      <div className="space-y-3">
        {sampleGoals.map((goal) => {
          const progress = milestoneProgress(goal);
          const open = openId === goal.id;
          return (
            <article key={goal.id} className="rounded-2xl border border-white/10 bg-[#102226]/80 p-5">
              <div className="flex flex-wrap items-start justify-between gap-3">
                <div>
                  <p className="font-mono text-[10px] uppercase tracking-[0.16em] text-mist">{goal.area}</p>
                  <h2 className="mt-1 font-display text-xl">{goal.title}</h2>
                </div>
                <p className="font-mono text-sm text-secondary">
                  {progress.done}/{progress.total}
                </p>
              </div>
              <div className="mt-4 h-2 overflow-hidden rounded-full bg-white/10">
                <div className="h-full rounded-full bg-gradient-to-r from-secondary to-accent" style={{ width: `${progress.ratio * 100}%` }} />
              </div>
              <button
                type="button"
                className="mt-4 text-sm text-accent"
                aria-expanded={open}
                onClick={() => setOpenId(open ? "" : goal.id)}
              >
                {open ? "Hide milestones" : "Show milestones"}
              </button>
              {open && (
                <ul className="mt-3 space-y-2">
                  {goal.milestones.map((item) => (
                    <li key={item.title} className="flex items-center gap-2 text-sm text-mist">
                      <span className={`h-2 w-2 rounded-full ${item.done ? "bg-secondary" : "bg-white/25"}`} />
                      <span className={item.done ? "text-neutral" : ""}>{item.title}</span>
                    </li>
                  ))}
                </ul>
              )}
            </article>
          );
        })}
      </div>
    </div>
  );
}
