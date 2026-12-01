import SectionHeading from "../components/SectionHeading.jsx";
import { aboutBlocks, principles } from "../data/content.js";

export default function About() {
  return (
    <section id="about" className="mx-auto max-w-6xl px-5 py-20">
      <SectionHeading
        kicker="01  /  About"
        title="A system that keeps a model, not another pile of lists."
        text="LifeOS is the layer where the pieces of a life can refer to each other. The website explains that design. It does not claim the later engines are already running."
      />

      <div className="mt-12 grid gap-4 md:grid-cols-2">
        {aboutBlocks.map((block) => (
          <article key={block.title} className="glass rounded-2xl p-6">
            <h3 className="font-display text-xl">{block.title}</h3>
            <p className="mt-3 text-sm leading-7 text-mist">{block.text}</p>
          </article>
        ))}
      </div>

      <div className="mt-4 grid gap-4 lg:grid-cols-3">
        {principles.map((item) => (
          <article key={item.index} className="rounded-2xl border border-white/10 bg-primary/40 p-6">
            <p className="font-mono text-[11px] text-accent">{item.index}</p>
            <h3 className="mt-3 font-display text-lg">{item.title}</h3>
            <p className="mt-2 text-sm leading-6 text-mist">{item.text}</p>
          </article>
        ))}
      </div>
    </section>
  );
}
