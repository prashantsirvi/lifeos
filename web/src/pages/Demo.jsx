import { useEffect, useState } from "react";
import {
  Activity,
  Brain,
  ChartColumn,
  LayoutDashboard,
  ListChecks,
  MessageSquare,
  Target,
  UserRound,
} from "lucide-react";
import Navbar from "../components/Navbar.jsx";
import Footer from "../components/Footer.jsx";
import OverviewPanel from "../components/demo/OverviewPanel.jsx";
import ProfilePanel from "../components/demo/ProfilePanel.jsx";
import GoalsPanel from "../components/demo/GoalsPanel.jsx";
import TasksPanel from "../components/demo/TasksPanel.jsx";
import MemoryPanel from "../components/demo/MemoryPanel.jsx";
import AnalyticsPanel from "../components/demo/AnalyticsPanel.jsx";
import ActivityPanel from "../components/demo/ActivityPanel.jsx";
import AssistantPanel from "../components/demo/AssistantPanel.jsx";
import { initialActivity, initialTasks } from "../data/demo.js";

const panels = [
  { id: "overview", label: "Overview", icon: LayoutDashboard },
  { id: "profile", label: "Profile", icon: UserRound },
  { id: "goals", label: "Goals", icon: Target },
  { id: "tasks", label: "Tasks", icon: ListChecks },
  { id: "memory", label: "Memory", icon: Brain },
  { id: "analytics", label: "Analytics", icon: ChartColumn },
  { id: "activity", label: "Activity", icon: Activity },
  { id: "assistant", label: "Assistant", icon: MessageSquare },
];

export default function Demo() {
  const [panel, setPanel] = useState("overview");
  const [tasks, setTasks] = useState(initialTasks);
  const [activity, setActivity] = useState(initialActivity);
  const [habitLogged, setHabitLogged] = useState(false);

  useEffect(() => {
    document.title = "LifeOS Demo — Simulated preview";
  }, []);

  function pushActivity(text) {
    setActivity((current) => [
      { id: crypto.randomUUID(), text, time: "Just now · this tab" },
      ...current,
    ]);
  }

  function toggleTask(id) {
    const task = tasks.find((item) => item.id === id);
    if (!task) return;
    const done = !task.done;
    setTasks((current) => current.map((item) => (item.id === id ? { ...item, done } : item)));
    pushActivity(done ? `Marked “${task.title}” done in this preview.` : `Reopened “${task.title}” in this preview.`);
  }

  function addTask(title) {
    setTasks((current) => [
      { id: crypto.randomUUID(), title, area: "Inbox", due: "Today", done: false },
      ...current,
    ]);
    pushActivity(`Added “${title}” to the sample task list.`);
  }

  function logHabit() {
    if (habitLogged) return;
    setHabitLogged(true);
    pushActivity("Logged the sample deep-work habit in this tab.");
  }

  return (
    <div className="flex min-h-screen flex-col">
      <Navbar />
      <div className="mx-auto flex w-full max-w-6xl flex-1 flex-col px-5 py-6 lg:flex-row lg:gap-6 lg:py-8">
        <nav className="tab-scroll mb-4 flex gap-2 overflow-x-auto pb-1 lg:mb-0 lg:w-52 lg:flex-col lg:overflow-visible" aria-label="Demo">
          {panels.map((item) => {
            const Icon = item.icon;
            const selected = panel === item.id;
            return (
              <button
                key={item.id}
                type="button"
                onClick={() => setPanel(item.id)}
                className={`flex shrink-0 items-center gap-2 rounded-xl px-3 py-2.5 text-left text-sm ${
                  selected ? "bg-accent text-ink" : "border border-white/10 text-neutral hover:border-white/25"
                }`}
              >
                <Icon size={16} />
                {item.label}
              </button>
            );
          })}
        </nav>

        <section className="min-w-0 flex-1">
          <div className="mb-5 rounded-2xl border border-accent/40 bg-accent/10 px-4 py-3 text-sm leading-6">
            <strong className="font-medium">Simulated preview.</strong> Sample records live in this browser tab only.
            This page does not monitor a device, call a model, or save to a database.
          </div>
          {panel === "overview" && (
            <OverviewPanel tasks={tasks} habitLogged={habitLogged} onLogHabit={logHabit} onOpen={setPanel} />
          )}
          {panel === "profile" && <ProfilePanel />}
          {panel === "goals" && <GoalsPanel />}
          {panel === "tasks" && <TasksPanel tasks={tasks} onToggle={toggleTask} onAdd={addTask} />}
          {panel === "memory" && <MemoryPanel />}
          {panel === "analytics" && <AnalyticsPanel />}
          {panel === "activity" && <ActivityPanel activity={activity} />}
          {panel === "assistant" && (
            <AssistantPanel onAsk={(text) => pushActivity(`Asked the scripted assistant: “${text}”.`)} />
          )}
        </section>
      </div>
      <Footer />
    </div>
  );
}
