export default function ActivityPanel({ activity }) {
  return (
    <div className="space-y-5">
      <header>
        <p className="font-mono text-[11px] uppercase tracking-[0.18em] text-secondary">Activity</p>
        <h1 className="mt-1 font-display text-3xl">Preview log</h1>
        <p className="mt-2 max-w-2xl text-sm leading-6 text-mist">
          Entries describe what you did in this showcase tab. They are not a device event stream.
        </p>
      </header>
      <ol className="space-y-3">
        {activity.map((item) => (
          <li key={item.id} className="rounded-2xl border border-white/10 bg-[#102226]/80 px-4 py-3">
            <p className="text-sm">{item.text}</p>
            <p className="mt-1 font-mono text-[10px] uppercase tracking-[0.14em] text-mist">{item.time}</p>
          </li>
        ))}
      </ol>
    </div>
  );
}
