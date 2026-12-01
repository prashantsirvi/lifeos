import { useState } from "react";

const filters = ["All", "Open", "Done"];

export default function TasksPanel({ tasks, onToggle, onAdd }) {
  const [filter, setFilter] = useState("All");
  const [draft, setDraft] = useState("");

  const visible = tasks.filter((task) => {
    if (filter === "Open") return !task.done;
    if (filter === "Done") return task.done;
    return true;
  });

  function submit(event) {
    event.preventDefault();
    const title = draft.trim();
    if (!title) return;
    onAdd(title);
    setDraft("");
  }

  return (
    <div className="space-y-5">
      <header>
        <p className="font-mono text-[11px] uppercase tracking-[0.18em] text-secondary">Tasks</p>
        <h1 className="mt-1 font-display text-3xl">Sample tasks</h1>
        <p className="mt-2 max-w-2xl text-sm leading-6 text-mist">
          Checks and new tasks stay in this browser tab. They are not written to the LifeOS database.
        </p>
      </header>

      <div className="flex flex-wrap gap-2">
        {filters.map((item) => (
          <button
            key={item}
            type="button"
            onClick={() => setFilter(item)}
            className={`rounded-full px-3 py-1.5 text-sm ${
              filter === item ? "bg-accent text-ink" : "border border-white/15 text-neutral"
            }`}
          >
            {item}
          </button>
        ))}
      </div>

      <form onSubmit={submit} className="flex flex-col gap-2 sm:flex-row">
        <label className="sr-only" htmlFor="new-task">
          New sample task
        </label>
        <input
          id="new-task"
          value={draft}
          onChange={(event) => setDraft(event.target.value)}
          placeholder="Add a sample task"
          className="flex-1 rounded-xl border border-white/15 bg-ink/60 px-3 py-2.5 text-sm outline-none placeholder:text-mist/70"
        />
        <button type="submit" className="rounded-xl bg-secondary px-4 py-2.5 text-sm font-medium text-ink">
          Add task
        </button>
      </form>

      <ul className="space-y-2">
        {visible.length === 0 && <li className="text-sm text-mist">Nothing in this filter.</li>}
        {visible.map((task) => (
          <li key={task.id} className="flex items-start gap-3 rounded-xl border border-white/10 bg-[#102226]/80 px-3 py-3">
            <input
              type="checkbox"
              checked={task.done}
              onChange={() => onToggle(task.id)}
              aria-label={`Mark ${task.title}`}
              className="mt-1 accent-[#7CA982]"
            />
            <div>
              <p className={`text-sm ${task.done ? "text-mist line-through" : ""}`}>{task.title}</p>
              <p className="font-mono text-[10px] uppercase tracking-[0.14em] text-mist">
                {task.area} · {task.due}
              </p>
            </div>
          </li>
        ))}
      </ul>
    </div>
  );
}
