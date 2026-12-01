import { milestoneProgress, sampleGoals } from "../../data/demo.js";

export default function OverviewPanel({ tasks, habitLogged, onLogHabit, onOpen }) {
  const openTasks = tasks.filter((task) => !task.done).length;
  const streak = habitLogged ? 7 : 6;

  return (
    <div className="space-y-5">
      <header>
        <p className="font-mono text-[11px] uppercase tracking-[0.18em] text-secondary">Overview</p>
        <h1 className="mt-1 font-display text-3xl">Sample day</h1>
        <p className="mt-2 max-w-2xl text-sm leading-6 text-mist">
          A layout of the personal core for Sample User. Counts below come from the sample records in this tab.
        </p>
      </header>

      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        {[
          ["Goals", String(sampleGoals.length), "Sample records"],
          ["Open tasks", String(openTasks), "After your checks"],
          ["Habit counter", `${streak} days`, "Preview only"],
          ["Memories", "4", "Sample entries"],
        ].map(([label, value, note]) => (
          <article key={label} className="rounded-2xl border border-white/10 bg-[#102226]/80 p-4">
            <p className="font-mono text-[10px] uppercase tracking-[0.16em] text-mist">{label}</p>
            <p className="mt-2 font-display text-3xl">{value}</p>
            <p className="text-xs text-secondary">{note}</p>
          </article>
        ))}
      </div>

      <div className="grid gap-4 lg:grid-cols-2">
        <article className="rounded-2xl border border-white/10 p-5">
          <h2 className="font-display text-xl">Goals in the sample</h2>
          <ul className="mt-4 space-y-3">
            {sampleGoals.map((goal) => {
              const progress = milestoneProgress(goal);
              return (
                <li key={goal.id}>
                  <div className="flex items-center justify-between gap-3 text-sm">
                    <span>{goal.title}</span>
                    <span className="font-mono text-[11px] text-mist">
                      {progress.done}/{progress.total}
                    </span>
                  </div>
                  <div className="mt-2 h-1.5 overflow-hidden rounded-full bg-white/10">
                    <div className="h-full rounded-full bg-secondary" style={{ width: `${progress.ratio * 100}%` }} />
                  </div>
                </li>
              );
            })}
          </ul>
          <button type="button" className="mt-4 text-sm text-accent" onClick={() => onOpen("goals")}>
            Open goals
          </button>
        </article>

        <article className="rounded-2xl border border-white/10 p-5">
          <h2 className="font-display text-xl">Sample habit</h2>
          <p className="mt-2 text-sm leading-6 text-mist">
            Deep work block. The counter is a preview. A real streak counts consecutive local days and resets on a gap. Logging here does not write a database.
          </p>
          <p className="mt-4 font-display text-4xl text-secondary">{streak}</p>
          <p className="font-mono text-[11px] text-mist">illustrative days</p>
          <button
            type="button"
            className="mt-4 rounded-full border border-white/15 px-4 py-2 text-sm disabled:opacity-60"
            onClick={onLogHabit}
            disabled={habitLogged}
          >
            {habitLogged ? "Sample log kept in this tab" : "Log sample habit"}
          </button>
        </article>
      </div>
    </div>
  );
}
