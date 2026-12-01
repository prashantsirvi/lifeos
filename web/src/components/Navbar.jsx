import { useEffect, useState } from "react";
import { Link, useLocation } from "react-router-dom";
import { Menu, X } from "lucide-react";
import { navLinks } from "../data/content.js";

function useSectionClick() {
  const location = useLocation();

  return function onClick(event, href) {
    if (href === "/" && location.pathname === "/") {
      event.preventDefault();
      window.scrollTo({ top: 0, behavior: "smooth" });
      window.history.replaceState(null, "", "/");
      return;
    }
    if (href.startsWith("/#") && location.pathname === "/") {
      event.preventDefault();
      const id = href.slice(2);
      document.getElementById(id)?.scrollIntoView({ behavior: "smooth", block: "start" });
      window.history.replaceState(null, "", href);
    }
  };
}

export default function Navbar() {
  const location = useLocation();
  const onSectionClick = useSectionClick();
  const [open, setOpen] = useState(false);

  useEffect(() => {
    setOpen(false);
  }, [location.pathname, location.hash]);

  useEffect(() => {
    function onKey(event) {
      if (event.key === "Escape") setOpen(false);
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  return (
    <header className="sticky top-0 z-40 border-b border-white/10 bg-[#071214]/80 backdrop-blur-xl">
      <div className="mx-auto flex max-w-6xl items-center justify-between gap-4 px-5 py-3.5">
        <Link to="/" className="flex items-center gap-2.5" onClick={(event) => onSectionClick(event, "/")}>
          <span className="grid h-9 w-9 place-items-center rounded-lg border border-accent/70 bg-primary font-display text-lg text-neutral shadow-[0_0_18px_rgba(217,107,39,0.28)]">
            L
          </span>
          <span className="leading-none">
            <span className="block font-display text-lg tracking-tight">LifeOS</span>
            <span className="font-mono text-[10px] uppercase tracking-[0.18em] text-mist">Phase 1 showcase</span>
          </span>
        </Link>

        <nav className="hidden items-center gap-6 lg:flex" aria-label="Primary">
          {navLinks.map((link) => (
            <Link
              key={link.label}
              to={link.href}
              onClick={(event) => onSectionClick(event, link.href)}
              className={`text-sm text-neutral/80 transition hover:text-neutral ${
                link.href === "/demo" && location.pathname === "/demo" ? "text-accent" : ""
              }`}
            >
              {link.label}
            </Link>
          ))}
        </nav>

        <div className="flex items-center gap-2">
          <Link
            to="/demo"
            className="hidden rounded-full bg-accent px-4 py-2 text-sm font-medium text-ink transition hover:bg-[#e78445] sm:inline-flex"
          >
            Explore Demo
          </Link>
          <button
            type="button"
            className="grid h-10 w-10 place-items-center rounded-lg border border-white/15 lg:hidden"
            aria-expanded={open}
            aria-label={open ? "Close menu" : "Open menu"}
            onClick={() => setOpen((value) => !value)}
          >
            {open ? <X size={18} /> : <Menu size={18} />}
          </button>
        </div>
      </div>

      {open && (
        <nav className="border-t border-white/10 px-5 py-3 lg:hidden" aria-label="Mobile">
          <div className="flex flex-col">
            {navLinks.map((link) => (
              <Link
                key={link.label}
                to={link.href}
                onClick={(event) => {
                  onSectionClick(event, link.href);
                  setOpen(false);
                }}
                className="border-b border-white/5 py-3 text-sm text-neutral/90"
              >
                {link.label}
              </Link>
            ))}
            <Link to="/demo" className="mt-3 rounded-full bg-accent px-4 py-2.5 text-center text-sm font-medium text-ink">
              Explore Demo
            </Link>
          </div>
        </nav>
      )}
    </header>
  );
}
