import { Link } from "react-router-dom";
import { navLinks } from "../data/content.js";

export default function Footer() {
  return (
    <footer className="border-t border-white/10 bg-[#061012]">
      <div className="mx-auto grid max-w-6xl gap-10 px-5 py-14 md:grid-cols-[1.4fr_1fr_1fr]">
        <div>
          <div className="flex items-center gap-2.5">
            <span className="grid h-9 w-9 place-items-center rounded-lg border border-accent/70 bg-primary font-display text-lg">
              L
            </span>
            <span className="font-display text-xl">LifeOS</span>
          </div>
          <p className="mt-4 max-w-sm text-sm leading-6 text-mist">
            A personal digital operating system. LifeOS doesn’t just organize your life. It models your life.
          </p>
        </div>

        <div>
          <p className="font-mono text-[11px] uppercase tracking-[0.18em] text-secondary">Navigate</p>
          <ul className="mt-4 space-y-2 text-sm">
            {navLinks.map((link) => (
              <li key={link.label}>
                <Link to={link.href} className="text-neutral/80 transition hover:text-neutral">
                  {link.label}
                </Link>
              </li>
            ))}
          </ul>
        </div>

        <div>
          <p className="font-mono text-[11px] uppercase tracking-[0.18em] text-secondary">Development status</p>
          <p className="mt-4 text-sm leading-6 text-mist">
            Phase 1 showcase website. The sample demo is not connected to a device, a model, or the local Python core in this repository. Observation, automation, and the assistant are later phases.
          </p>
        </div>
      </div>
      <div className="border-t border-white/10">
        <p className="mx-auto max-w-6xl px-5 py-4 font-mono text-[11px] text-mist">
          © {new Date().getFullYear()} LifeOS. All rights reserved.
        </p>
      </div>
    </footer>
  );
}
