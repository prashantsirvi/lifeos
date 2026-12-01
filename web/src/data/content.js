export const navLinks = [
  { href: "/", label: "Home" },
  { href: "/#about", label: "About" },
  { href: "/#systems", label: "Systems" },
  { href: "/#architecture", label: "Architecture" },
  { href: "/demo", label: "Demo" },
  { href: "/#roadmap", label: "Roadmap" },
  { href: "/#team", label: "Team" },
];

export const heroStatus = [
  { label: "Showcase UI", value: "Ready", tone: "live" },
  { label: "Sample model", value: "Loaded", tone: "live" },
  { label: "Device agents", value: "Not connected", tone: "idle" },
  { label: "Assistant", value: "Script only", tone: "idle" },
];

export const principles = [
  {
    index: "01",
    title: "Model, don’t just list",
    text: "A task list, a notes app, and a calendar each keep their own pile. LifeOS is designed to keep one personal model those records can belong to.",
  },
  {
    index: "02",
    title: "Permission before observation",
    text: "Watching a screen or a phone is a later, explicit choice. The default is off. This website does not observe your machine.",
  },
  {
    index: "03",
    title: "Numbers you can derive",
    text: "Progress and streaks are formulas over records you can point at. If the records are missing, the result is undefined — not a decorative zero.",
  },
];

export const aboutBlocks = [
  {
    title: "What LifeOS is",
    text: "LifeOS is a personal digital operating system: a local core for memory, goals, tasks, habits, and a timeline, with a clear place for context, analysis, and action as those layers are built. It is meant to be a second brain you can inspect, not a feed that decides for you.",
  },
  {
    title: "Why typical productivity apps stall",
    text: "They organize fragments. A goal lives in one product, the work in another, the reason you cared in a third. Nothing shares a model of you, so nothing compounds. You get more lists, not a picture of how your weeks actually move.",
  },
  {
    title: "How a personal model gets built",
    text: "You put in what LifeOS should remember. The core stores it as linked records — a goal and its milestones, a task, a habit log, a note, a point on the timeline. Later phases can add observation only where you allow it, then read that same model. The showcase demo uses sample records so you can see the shape without pretending they are yours.",
  },
  {
    title: "Core philosophy",
    text: "LifeOS doesn’t just organize your life. It models your life. The model stays understandable: what was stored, what was calculated, and what is still a plan. Personality and automation never get to rewrite the record.",
  },
];

export const systems = [
  {
    id: "memory",
    name: "Personal Memory",
    phase: "Phase 1",
    summary:
      "Notes, decisions, and moments you choose to keep, held as entries that can sit beside goals and the timeline.",
    detail:
      "Memory is a deliberate record, not a silent copy of every file on a computer. An entry can be a decision, a reflection, or a reference. Later, those entries are meant to link to goals and events. This site only shows sample entries. It does not read your documents.",
    keeps: ["Decisions", "Reflections", "References"],
  },
  {
    id: "goals",
    name: "Goals & Growth",
    phase: "Phase 1",
    summary:
      "Goals with milestones and linked work, so progress is a ratio you can explain.",
    detail:
      "A goal advances when its own plan advances. If it has milestones, progress is completed milestones divided by total milestones. Linked tasks are the fallback. With neither, progress is undefined. The demo uses that shape with sample milestones.",
    keeps: ["Goals", "Milestones", "Linked tasks"],
  },
  {
    id: "observation",
    name: "Observation",
    phase: "Phase 3",
    summary:
      "Context you explicitly allow — time, focus, and, later, application awareness. Not running here.",
    detail:
      "Observation is a planned input to the model, gated by permissions that default to off. Phase 3 is where a PC agent would be allowed to notice the active application and files you approve. This website has no agent and does not watch the screen.",
    keeps: ["Permission gate", "Focus context", "No silent watch"],
  },
  {
    id: "analysis",
    name: "Analysis & Insights",
    phase: "Phase 2",
    summary:
      "Readings of the model: completion, streaks, and insights labeled by how they were produced.",
    detail:
      "Analysis should say whether a line is a stored fact, a calculation, a correlation, or a recommendation. The charts in the demo are illustrative layouts. They are not computed from a real account or a behavior model.",
    keeps: ["Formulas", "Labeled insights", "Weekly review"],
  },
  {
    id: "automation",
    name: "Automation",
    phase: "Phase 3",
    summary:
      "Named routines that act only after permission and, when the step is risky, a confirmation.",
    detail:
      "Automation is an action layer on top of the model, not a hidden macro runner. Every action is meant to land in the event record. This showcase does not open applications, edit files, or send commands.",
    keeps: ["Routines", "Confirmation", "Audit event"],
  },
  {
    id: "devices",
    name: "Device Network",
    phase: "Phase 4",
    summary:
      "One personal core, with a PC agent and an Android agent that can reach it when you pair them.",
    detail:
      "The target is secure device communication into the same core, not a separate app for every screen. Pairing and the Android agent are Phase 4. Nothing in this website pairs a phone or opens a network listener.",
    keeps: ["PC agent", "Android agent", "Same core"],
  },
  {
    id: "assistant",
    name: "AI Assistant",
    phase: "Phase 6",
    summary:
      "A text and voice surface over the model. It can ask. It cannot invent your record.",
    detail:
      "The assistant is planned as commands with context: goals, tasks, memory, and the timeline you already stored. Language can help phrase a reply. It does not grant permissions or replace a formula. The demo chat is a short script so the layout is usable. No model is called.",
    keeps: ["Text commands", "Voice later", "Facts stay fixed"],
  },
];

export const roadmap = [
  {
    phase: "01",
    title: "Personal core",
    state: "Current",
    text: "Core, database, personal memory, goals, tasks, habits, and timeline.",
  },
  {
    phase: "02",
    title: "Insight engine",
    state: "Planned",
    text: "Analytics, a behavior model, and an insight engine over the records you already keep.",
  },
  {
    phase: "03",
    title: "PC agent",
    state: "Planned",
    text: "PC agent, application and file observation, automation, and permissions.",
  },
  {
    phase: "04",
    title: "Android agent",
    state: "Planned",
    text: "Android agent and secure communication between the phone and the personal core.",
  },
  {
    phase: "05",
    title: "Second brain",
    state: "Planned",
    text: "Second brain, knowledge graph, and semantic search across memory.",
  },
  {
    phase: "06",
    title: "Assistant",
    state: "Planned",
    text: "Text and voice assistant with contextual commands over the real model.",
  },
  {
    phase: "07",
    title: "Presence",
    state: "Planned",
    text: "Animations, personality, and a real-time event stream.",
  },
];

export const team = [
  "Adityaraj Pandey",
  "Prashant Sirvi",
  "Disha Navale",
  "Hrishikesh Waghmare",
  "Ajinkya Devkate",
];

export function initials(name) {
  return name
    .split(" ")
    .map((part) => part[0])
    .join("")
    .slice(0, 2)
    .toUpperCase();
}
