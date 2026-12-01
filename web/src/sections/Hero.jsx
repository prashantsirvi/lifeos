import { ArrowRight } from "lucide-react";
import DashboardPreview from "../components/DashboardPreview.jsx";

export default function Hero() {
  return (
    <section className="mx-auto grid max-w-6xl items-center gap-12 px-5 py-16 lg:grid-cols-[1.05fr_0.95fr] lg:py-24">
      <div>
        <p className="reveal font-mono text-[11px] uppercase tracking-[0.22em] text-secondary">
          Personal digital operating system
        </p>
        <h1 className="reveal reveal-delay-1 mt-4 font-display text-4xl leading-[1.05] tracking-tight sm:text-6xl">
          Your Life.
          <span className="mt-1 block text-accent">Your Intelligence.</span>
          Your Operating System.
        </h1>
        <p className="reveal reveal-delay-2 mt-6 max-w-xl text-base leading-7 text-mist sm:text-lg">
          LifeOS keeps a model of the goals, habits, memory, and timeline you choose to store, then gives that model a place to be read and acted on. It is built to stay close to you, with permissions you can see.
        </p>
        <div className="reveal reveal-delay-3 mt-8 flex flex-wrap gap-3">
          <a
            href="#about"
            className="inline-flex items-center gap-2 rounded-full bg-accent px-5 py-2.5 text-sm font-medium text-ink transition hover:bg-[#e78445]"
          >
            Explore LifeOS
            <ArrowRight size={16} />
          </a>
          <a
            href="#architecture"
            className="inline-flex items-center gap-2 rounded-full border border-white/15 px-5 py-2.5 text-sm text-neutral transition hover:border-secondary/60"
          >
            View Architecture
          </a>
        </div>
        <p className="mt-6 font-mono text-[11px] text-mist">
          Tagline — LifeOS doesn’t just organize your life. It models your life.
        </p>
      </div>
      <DashboardPreview />
    </section>
  );
}
