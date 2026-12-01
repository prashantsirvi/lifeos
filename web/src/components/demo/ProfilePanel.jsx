import { useState } from "react";
import { sampleProfile } from "../../data/demo.js";

export default function ProfilePanel() {
  const [copied, setCopied] = useState(false);
  const [copyNote, setCopyNote] = useState("");

  async function copyHandle() {
    try {
      await navigator.clipboard.writeText(sampleProfile.handle);
      setCopied(true);
      setCopyNote("Copied the sample handle.");
    } catch {
      setCopied(false);
      setCopyNote("Clipboard is unavailable in this browser. The handle is sample.user.");
    }
  }

  return (
    <div className="space-y-5">
      <header>
        <p className="font-mono text-[11px] uppercase tracking-[0.18em] text-secondary">Profile</p>
        <h1 className="mt-1 font-display text-3xl">{sampleProfile.name}</h1>
      </header>

      <article className="rounded-2xl border border-accent/30 bg-accent/10 p-5">
        <p className="text-sm leading-6 text-neutral">{sampleProfile.note}</p>
      </article>

      <dl className="grid gap-3 sm:grid-cols-2">
        {[
          ["Name", sampleProfile.name],
          ["Handle", sampleProfile.handle],
          ["Focus", sampleProfile.focus],
          ["Timezone", sampleProfile.timezone],
          ["Principle", sampleProfile.principle],
        ].map(([label, value]) => (
          <div key={label} className="rounded-2xl border border-white/10 bg-[#102226]/80 p-4">
            <dt className="font-mono text-[10px] uppercase tracking-[0.16em] text-mist">{label}</dt>
            <dd className="mt-2 text-sm">{value}</dd>
          </div>
        ))}
      </dl>

      <button type="button" onClick={copyHandle} className="rounded-full bg-accent px-4 py-2 text-sm font-medium text-ink">
        {copied ? "Handle copied" : "Copy sample handle"}
      </button>
      {copyNote && <p className="text-sm text-mist">{copyNote}</p>}
    </div>
  );
}
