"use client";

import { useEffect, useState } from "react";
import { api, PipelineStatus } from "@/lib/api";
import AgentChain from "./AgentChain";
import { Play, Loader2 } from "lucide-react";

export default function PipelineConsole() {
  const [niche, setNiche] = useState("Dentist");
  const [location, setLocation] = useState("Austin, TX");
  const [status, setStatus] = useState<PipelineStatus>({ running: false, last_log: [] });
  const [error, setError] = useState<string | null>(null);
  const [starting, setStarting] = useState(false);

  useEffect(() => {
    const poll = async () => {
      try {
        const s = await api.pipelineStatus();
        setStatus(s);
      } catch {
        // backend not reachable yet - stay quiet, table below will show the same
      }
    };
    poll();
    const interval = setInterval(poll, 3000);
    return () => clearInterval(interval);
  }, []);

  const handleRun = async () => {
    setError(null);
    setStarting(true);
    try {
      await api.runPipeline(niche, location);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Could not start the run.");
    } finally {
      setStarting(false);
    }
  };

  return (
    <div className="space-y-6">
      <AgentChain log={status.last_log} running={status.running} />

      <div className="rounded-lg border border-border bg-surface p-6">
        <div className="flex items-end gap-3 flex-wrap">
          <div className="flex flex-col gap-1.5">
            <label className="text-xs font-mono text-mute">Niche</label>
            <input
              value={niche}
              onChange={(e) => setNiche(e.target.value)}
              placeholder="e.g. Dentist"
              className="bg-raised border border-border rounded-md px-3 py-2 text-sm text-ink w-48 focus:border-signal-amber outline-none"
            />
          </div>
          <div className="flex flex-col gap-1.5">
            <label className="text-xs font-mono text-mute">Location</label>
            <input
              value={location}
              onChange={(e) => setLocation(e.target.value)}
              placeholder="e.g. Austin, TX"
              className="bg-raised border border-border rounded-md px-3 py-2 text-sm text-ink w-56 focus:border-signal-amber outline-none"
            />
          </div>
          <button
            onClick={handleRun}
            disabled={status.running || starting}
            className="flex items-center gap-2 rounded-md bg-signal-amber text-base font-medium text-sm px-4 py-2.5 disabled:opacity-50 disabled:cursor-not-allowed hover:brightness-110 transition"
          >
            {status.running || starting ? (
              <Loader2 size={15} className="animate-spin" />
            ) : (
              <Play size={15} />
            )}
            {status.running ? "Run in progress…" : "Run pipeline"}
          </button>
        </div>
        {error && <p className="text-signal-red text-xs mt-3 font-mono">{error}</p>}
      </div>

      <div className="rounded-lg border border-border bg-surface p-6">
        <h2 className="text-sm font-medium text-ink mb-3">Run log</h2>
        <div className="font-mono text-xs text-mute space-y-1.5 max-h-72 overflow-y-auto">
          {status.last_log.length === 0 && <p>No runs yet. Set a niche and location above, then run the pipeline.</p>}
          {status.last_log.map((line, i) => (
            <p key={i} className="border-l-2 border-border pl-3">{line}</p>
          ))}
        </div>
      </div>
    </div>
  );
}
