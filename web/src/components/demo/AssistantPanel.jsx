import { useState } from "react";
import { scriptedReply } from "../../data/demo.js";

const prompts = ["What are the sample goals?", "Is a device connected?", "What is in memory?"];

export default function AssistantPanel({ onAsk }) {
  const [draft, setDraft] = useState("");
  const [messages, setMessages] = useState([
    {
      id: "hello",
      role: "assistant",
      text: "Scripted preview. Ask about the sample goals, tasks, memory, habits, or devices. I will not call a model.",
    },
  ]);

  function send(text) {
    const trimmed = text.trim();
    if (!trimmed) return;
    const reply = scriptedReply(trimmed);
    setMessages((current) => [
      ...current,
      { id: crypto.randomUUID(), role: "you", text: trimmed },
      { id: crypto.randomUUID(), role: "assistant", text: reply },
    ]);
    setDraft("");
    onAsk(trimmed);
  }

  function submit(event) {
    event.preventDefault();
    send(draft);
  }

  return (
    <div className="flex min-h-[32rem] flex-col">
      <header>
        <p className="font-mono text-[11px] uppercase tracking-[0.18em] text-secondary">Assistant</p>
        <h1 className="mt-1 font-display text-3xl">Scripted console</h1>
        <p className="mt-2 max-w-2xl text-sm leading-6 text-mist">
          Phase 6 is a real assistant over your model. This box is a fixed script so the interface can be tried. It cannot see your files or change permissions.
        </p>
      </header>

      <div className="chat-scroll mt-5 flex-1 space-y-3 overflow-y-auto rounded-2xl border border-white/10 bg-ink/40 p-4">
        {messages.map((message) => (
          <div key={message.id} className={`max-w-[40rem] ${message.role === "you" ? "ml-auto" : ""}`}>
            <p className="font-mono text-[10px] uppercase tracking-[0.14em] text-mist">
              {message.role === "you" ? "You" : "Script"}
            </p>
            <p
              className={`mt-1 rounded-2xl px-3 py-2 text-sm leading-6 ${
                message.role === "you" ? "bg-primary text-neutral" : "bg-white/5 text-mist"
              }`}
            >
              {message.text}
            </p>
          </div>
        ))}
      </div>

      <div className="mt-3 flex flex-wrap gap-2">
        {prompts.map((prompt) => (
          <button
            key={prompt}
            type="button"
            onClick={() => send(prompt)}
            className="rounded-full border border-white/15 px-3 py-1.5 text-xs text-neutral"
          >
            {prompt}
          </button>
        ))}
      </div>

      <form onSubmit={submit} className="mt-3 flex flex-col gap-2 sm:flex-row">
        <label className="sr-only" htmlFor="assistant-draft">
          Message the scripted assistant
        </label>
        <input
          id="assistant-draft"
          value={draft}
          onChange={(event) => setDraft(event.target.value)}
          placeholder="Ask about the sample model"
          className="flex-1 rounded-xl border border-white/15 bg-ink/60 px-3 py-2.5 text-sm outline-none placeholder:text-mist/70"
        />
        <button type="submit" className="rounded-xl bg-accent px-4 py-2.5 text-sm font-medium text-ink">
          Send
        </button>
      </form>
    </div>
  );
}
