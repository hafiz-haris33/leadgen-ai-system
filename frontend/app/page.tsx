import PipelineConsole from "@/components/PipelineConsole";

export default function Home() {
  return (
    <div className="space-y-1">
      <div className="mb-6">
        <h1 className="font-display text-2xl font-bold text-ink">Pipeline Console</h1>
        <p className="text-sm text-mute mt-1">
          Trigger a scrape-to-send run and watch it move through all 8 agents.
        </p>
      </div>
      <PipelineConsole />
    </div>
  );
}
