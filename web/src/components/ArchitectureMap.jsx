function Node({ title, caption, emphasis = false }) {
  return (
    <div
      className={`relative rounded-xl border px-3 py-3 text-center ${
        emphasis
          ? "border-accent/70 bg-accent/15 shadow-[0_0_28px_rgba(217,107,39,0.18)]"
          : "border-white/10 bg-[#102226]/90"
      }`}
    >
      <p className="font-display text-sm text-neutral sm:text-base">{title}</p>
      {caption && <p className="mt-1 font-mono text-[10px] uppercase tracking-[0.14em] text-mist">{caption}</p>}
    </div>
  );
}

function Row({ children, className = "" }) {
  return <div className={`grid gap-3 ${className}`}>{children}</div>;
}

export default function ArchitectureMap() {
  return (
    <div className="glass relative overflow-hidden rounded-3xl p-5 sm:p-8">
      <div className="relative">
        <div className="pointer-events-none absolute top-1/2 right-[8%] left-[8%] hidden h-px bg-secondary/35 md:block" />
        <Row className="relative md:grid-cols-3">
          <Node title="User Data" caption="You provide" />
          <Node title="PC Agent" caption="Planned · Phase 3" />
          <Node title="Android Agent" caption="Planned · Phase 4" />
        </Row>
      </div>

      <div className="spine" aria-hidden="true" />

      <Node title="LifeOS Personal Core" caption="Records, permissions, events" emphasis />

      <div className="spine" aria-hidden="true" />

      <div className="grid gap-2 sm:grid-cols-5">
        {["Memory", "Goals", "Tasks", "Habits", "Timeline"].map((item) => (
          <div key={item} className="rounded-full border border-secondary/40 bg-secondary/10 px-3 py-2 text-center font-mono text-[11px] uppercase tracking-[0.14em] text-secondary">
            {item}
          </div>
        ))}
      </div>

      <div className="spine" aria-hidden="true" />
      <Node title="Context Engine" caption="Planned" />
      <div className="spine" aria-hidden="true" />
      <Node title="Analysis / Insight Engine" caption="Planned · Phase 2" />
      <div className="spine" aria-hidden="true" />
      <Node title="Recommendation + Action Engine" caption="Planned" />
      <div className="spine" aria-hidden="true" />

      <div className="relative">
        <div className="pointer-events-none absolute top-1/2 right-[8%] left-[8%] hidden h-px bg-secondary/35 md:block" />
        <Row className="relative md:grid-cols-3">
          <Node title="PC" caption="Surface" />
          <Node title="Phone" caption="Surface" />
          <Node title="User Interface" caption="This layer" />
        </Row>
      </div>
    </div>
  );
}
