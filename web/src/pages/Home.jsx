import { useEffect } from "react";
import Navbar from "../components/Navbar.jsx";
import Footer from "../components/Footer.jsx";
import Hero from "../sections/Hero.jsx";
import About from "../sections/About.jsx";
import Systems from "../sections/Systems.jsx";
import Architecture from "../sections/Architecture.jsx";
import DemoPreview from "../sections/DemoPreview.jsx";
import Roadmap from "../sections/Roadmap.jsx";
import Team from "../sections/Team.jsx";

export default function Home() {
  useEffect(() => {
    document.title = "LifeOS — Your Life. Your Intelligence. Your Operating System.";
  }, []);

  return (
    <>
      <Navbar />
      <main>
        <Hero />
        <About />
        <Systems />
        <Architecture />
        <DemoPreview />
        <Roadmap />
        <Team />
      </main>
      <Footer />
    </>
  );
}
