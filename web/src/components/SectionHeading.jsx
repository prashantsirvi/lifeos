export default function SectionHeading({ kicker, title, text }) {
  return (
    <div className="max-w-2xl">
      <p className="font-mono text-[11px] uppercase tracking-[0.22em] text-accent">{kicker}</p>
      <h2 className="mt-3 font-display text-3xl tracking-tight text-neutral sm:text-4xl">{title}</h2>
      {text && <p className="mt-4 text-base leading-7 text-mist">{text}</p>}
    </div>
  );
}
