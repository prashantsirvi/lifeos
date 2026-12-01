import SectionHeading from "../components/SectionHeading.jsx";
import { initials, team } from "../data/content.js";

export default function Team() {
  return (
    <section id="team" className="mx-auto max-w-6xl px-5 py-20">
      <SectionHeading
        kicker="06  /  Team"
        title="The people building LifeOS."
        text="Development team for the personal operating system."
      />
      <ul className="mt-12 grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
        {team.map((name) => (
          <li key={name} className="module-card rounded-2xl border border-white/10 bg-[#102226]/80 p-5">
            <span className="grid h-12 w-12 place-items-center rounded-full border border-secondary/40 bg-primary font-display text-secondary">
              {initials(name)}
            </span>
            <h3 className="mt-4 font-display text-lg leading-tight">{name}</h3>
            <p className="mt-2 font-mono text-[10px] uppercase tracking-[0.16em] text-mist">Development team</p>
          </li>
        ))}
      </ul>
    </section>
  );
}
