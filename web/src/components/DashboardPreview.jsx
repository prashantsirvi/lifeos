import { heroStatus } from "../data/content.js";

const bars = [46, 72, 58, 88, 40, 66, 52];
const days = ["M", "T", "W", "T", "F", "S", "S"];

export default function DashboardPreview() {
  return (
    <div className="preview-float">
      <div className="glass overflow-hidden rounded-2xl">
        <div className="flex items-center justify-between border-b border-white/10 px-4 py-3">
          <span className="flex gap-1.5" aria-hidden="true">
            <i className="h-2.5 w-2.5 rounded-full bg-[#c45c4a]" />
            <i className="h-2.5 w-2.5 rounded-full bg-[#d9a441]" />
            <i className="h-2.5 w-2.5 rounded-full bg-secondary" />
          </span>
          <span className="font-mono text-[11px] text-mist">lifeos — sample surface</span>
          <span className="rounded-full border border-secondary/40 px-2 py-0.5 font-mono text-[10px] text-secondary">
            PREVIEW
          </span>
        </div>

        <div className="grid min-h-[300px] grid-cols-1 sm:grid-cols-[92px_1fr]">
          <aside className="hidden border-r border-white/10 p-3 sm:block">
            {["Today", "Goals", "Memory", "Tasks"].map((item, index) => (
              <div
                key={item}
                className={`mb-1.5 rounded-md px-2 py-1.5 font-mono text-[11px] ${
                  index === 0 ? "bg-white/10 text-neutral" : "text-mist"
                }`}
              >
                {item}
              </div>
            ))}
          </aside>

          <div className="space-y-4 p-4">
            <div className="flex items-end justify-between gap-3">
              <div>
                <p className="font-mono text-[10px] uppercase tracking-[0.16em] text-mist">Sample week</p>
                <p className="font-display text-lg">Focus, drawn for layout</p>
              </div>
              <p className="font-mono text-[11px] text-secondary">not live data</p>
            </div>

            <div className="flex h-36 items-end gap-2" aria-hidden="true">
              {bars.map((height, index) => (
                <div key={days[index] + index} className="flex h-full flex-1 flex-col justify-end gap-1">
                  <div
                    className="bar-grow w-full shrink-0 rounded-t-md bg-gradient-to-t from-[#3f6f66] to-secondary"
                    style={{ height: `${height}px`, animationDelay: `${index * 80}ms` }}
                  />
                  <span className="text-center font-mono text-[10px] text-mist">{days[index]}</span>
                </div>
              ))}
            </div>

            <ul className="space-y-2">
              {[
                ["Document the architecture", "2 / 3 milestones"],
                ["Shape the personal core", "4 / 5 milestones"],
              ].map(([title, meta]) => (
                <li key={title} className="flex items-center justify-between rounded-lg border border-white/10 bg-white/[0.03] px-3 py-2">
                  <span className="text-sm">{title}</span>
                  <span className="font-mono text-[10px] text-mist">{meta}</span>
                </li>
              ))}
            </ul>
          </div>
        </div>

        <div className="grid grid-cols-2 gap-px border-t border-white/10 bg-white/10 sm:grid-cols-4">
          {heroStatus.map((item) => (
            <div key={item.label} className="bg-[#0c1a1d] px-3 py-2.5">
              <div className="flex items-center gap-2">
                <span
                  className={`h-1.5 w-1.5 rounded-full ${
                    item.tone === "live" ? "pulse-dot bg-secondary" : "bg-neutral/30"
                  }`}
                />
                <span className="font-mono text-[10px] uppercase tracking-wide text-mist">{item.label}</span>
              </div>
              <p className="mt-1 text-xs text-neutral">{item.value}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
