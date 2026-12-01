export const sampleProfile = {
  name: "Sample User",
  handle: "sample.user",
  focus: "Personal systems",
  timezone: "Local preview",
  principle: "Permissions default off",
  note: "Fictional profile for this showcase. It is not a member of the team and it is not loaded from a database.",
};

export const sampleGoals = [
  {
    id: "architecture",
    title: "Document the architecture",
    area: "LifeOS",
    milestones: [
      { title: "Write the layer map", done: true },
      { title: "Name permission boundaries", done: true },
      { title: "Review the map with the team", done: false },
    ],
  },
  {
    id: "review",
    title: "Keep a weekly review",
    area: "Growth",
    milestones: [
      { title: "Block Friday afternoon", done: true },
      { title: "Write the review checklist", done: true },
      { title: "Run four reviews", done: false },
      { title: "Compare the month", done: false },
      { title: "Keep the slot next month", done: false },
    ],
  },
  {
    id: "core",
    title: "Shape the personal core",
    area: "Build",
    milestones: [
      { title: "Profile record", done: true },
      { title: "Goals and tasks", done: true },
      { title: "Habit logs", done: true },
      { title: "Timeline", done: true },
      { title: "Memory entries linked in", done: false },
    ],
  },
];

export const initialTasks = [
  { id: "t1", title: "Sketch the context engine boundary", area: "Architecture", due: "Today", done: false },
  { id: "t2", title: "List Phase 1 records on one page", area: "Core", due: "Today", done: false },
  { id: "t3", title: "Write the milestone formula in plain language", area: "Metrics", due: "Tomorrow", done: true },
  { id: "t4", title: "Review sample habit labels", area: "Habits", due: "This week", done: false },
  { id: "t5", title: "Note what the assistant must not change", area: "Assistant", due: "This week", done: false },
];

export const sampleMemories = [
  {
    id: "m1",
    title: "Local-first is the default",
    body: "The personal model is designed to stay on the machine. This website does not ship a cloud account.",
    tag: "Decision",
  },
  {
    id: "m2",
    title: "Lists do not share a person",
    body: "A task app and a notes app can both be full and still know nothing about each other. The model is the point of joining them.",
    tag: "Philosophy",
  },
  {
    id: "m3",
    title: "Observation stays off",
    body: "Screen, file, and phone awareness are later phases, and only after an explicit permission. The showcase does not turn them on.",
    tag: "Boundary",
  },
  {
    id: "m4",
    title: "Phase 1 record set",
    body: "Memory, goals, tasks, habits, and a timeline are the records the core is built to hold first.",
    tag: "Plan",
  },
];

export const analyticsSets = {
  week: {
    label: "Illustrative week",
    completion: "4 / 7 sample days",
    focus: "11.5 h drawn",
    days: ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
    bars: [42, 76, 58, 90, 36, 64, 48],
  },
  month: {
    label: "Illustrative month",
    completion: "3 / 4 sample weeks",
    focus: "42 h drawn",
    days: ["W1", "W2", "W3", "W4"],
    bars: [52, 64, 48, 80],
  },
};

export const initialActivity = [
  { id: "a1", text: "Showcase session opened on this page.", time: "This preview" },
  { id: "a2", text: "Sample profile, goals, and memories loaded for layout.", time: "This preview" },
  { id: "a3", text: "Device link left unconfigured. No agent is running.", time: "This preview" },
];

export function milestoneProgress(goal) {
  const total = goal.milestones.length;
  const done = goal.milestones.filter((item) => item.done).length;
  return { done, total, ratio: total === 0 ? null : done / total };
}

export function scriptedReply(input) {
  const q = input.toLowerCase();
  const note =
    "This reply is scripted. No language model is connected, and nothing was read from a LifeOS database.";

  if (q.includes("device") || q.includes("phone") || q.includes("monitor") || q.includes("agent")) {
    return `No device is connected. The PC agent and Android agent are later phases, and this page does not pretend to watch a screen. ${note}`;
  }
  if (q.includes("goal")) {
    return `The sample profile has 3 goals. “Shape the personal core” is 4 of 5 sample milestones. Progress on this page is completed milestones divided by total milestones. ${note}`;
  }
  if (q.includes("task")) {
    return `Open the Tasks panel to check or add a sample task. That change stays in this browser tab and is labeled as preview activity. ${note}`;
  }
  if (q.includes("memory") || q.includes("remember")) {
    return `Four sample memories are loaded, including the boundary that observation stays off. Search filters them in the page. ${note}`;
  }
  if (q.includes("habit") || q.includes("streak")) {
    return `The overview shows a sample habit counter. Logging it only changes that counter in this tab. A real streak would use consecutive local days, and a gap would reset it. ${note}`;
  }
  if (q.includes("phase") || q.includes("roadmap")) {
    return `This website is the Phase 1 showcase: core records and a sample dashboard. Analytics, agents, search, and a live assistant are later phases. ${note}`;
  }
  return `Ask about the sample goals, tasks, memory, habits, or devices. ${note}`;
}
