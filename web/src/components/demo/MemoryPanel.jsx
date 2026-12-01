import { useMemo, useState } from "react";
import { sampleMemories } from "../../data/demo.js";

export default function MemoryPanel() {
  const [query, setQuery] = useState("");
  const [tag, setTag] = useState("All");
  const tags = ["All", ...new Set(sampleMemories.map((item) => item.tag))];

  const visible = useMemo(() => {
    const q = query.trim().toLowerCase();
    return sampleMemories.filter((item) => {
      const tagged = tag === "All" || item.tag === tag;
      const matched = !q || `${item.title} ${item.body} ${item.tag}`.toLowerCase().includes(q);
      return tagged && matched;
    });
  }, [query, tag]);

  return (
    <div className="space-y-5">
      <header>
        <p className="font-mono text-[11px] uppercase tracking-[0.18em] text-secondary">Personal memory</p>
        <h1 className="mt-1 font-display text-3xl">Sample memories</h1>
        <p className="mt-2 max-w-2xl text-sm leading-6 text-mist">
          Four written examples. Search filters this list in the page. There is no knowledge graph and no file access.
        </p>
      </header>

      <label className="block">
        <span className="sr-only">Search sample memories</span>
        <input
          value={query}
          onChange={(event) => setQuery(event.target.value)}
          placeholder="Search sample memories"
          className="w-full rounded-xl border border-white/15 bg-ink/60 px-3 py-2.5 text-sm outline-none placeholder:text-mist/70"
        />
      </label>

      <div className="flex flex-wrap gap-2">
        {tags.map((item) => (
          <button
            key={item}
            type="button"
            onClick={() => setTag(item)}
            className={`rounded-full px-3 py-1.5 text-sm ${
              tag === item ? "bg-primary text-neutral" : "border border-white/15 text-mist"
            }`}
          >
            {item}
          </button>
        ))}
      </div>

      <div className="grid gap-3">
        {visible.length === 0 && <p className="text-sm text-mist">No sample memory matches that filter.</p>}
        {visible.map((item) => (
          <article key={item.id} className="rounded-2xl border border-white/10 bg-[#102226]/80 p-5">
            <p className="font-mono text-[10px] uppercase tracking-[0.16em] text-accent">{item.tag}</p>
            <h2 className="mt-2 font-display text-xl">{item.title}</h2>
            <p className="mt-2 text-sm leading-6 text-mist">{item.body}</p>
          </article>
        ))}
      </div>
    </div>
  );
}
