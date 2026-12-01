import ArchitectureMap from "../components/ArchitectureMap.jsx";
import SectionHeading from "../components/SectionHeading.jsx";

export default function Architecture() {
  return (
    <section id="architecture" className="mx-auto max-w-6xl px-5 py-20">
      <SectionHeading
        kicker="03  /  Architecture"
        title="From the records you give it to the surfaces you use."
        text="A map of the target system. Lines show intended flow. Agents and engines marked planned are not running in this showcase."
      />
      <div className="mt-12">
        <ArchitectureMap />
      </div>
    </section>
  );
}
