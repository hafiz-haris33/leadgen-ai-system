"use client";

import clsx from "clsx";

const AGENTS = [
  { key: "Agent1-Scraper", label: "Scraper", role: "gathers leads" },
  { key: "Agent2-EmailFinder", label: "Finder", role: "enriches emails" },
  { key: "Agent3-DBIngestion", label: "Ingest", role: "batches of 20" },
  { key: "Agent4-WebsiteAnalyzer", label: "Auditor", role: "scans sites" },
  { key: "Agent5-Copywriter", label: "Copy", role: "drafts pitch" },
  { key: "Agent6-QACritic", label: "QA", role: "scores ≥ 90" },
  { key: "Agent7-EmailSender", label: "Sender", role: "sends mail" },
  { key: "Agent8-DataAnalyst", label: "Analyst", role: "weekly report" },
];

export default function AgentChain({ log, running }: { log: string[]; running: boolean }) {
  // find the highest-index agent tag mentioned in the log so far
  let activeIdx = -1;
  for (let i = log.length - 1; i >= 0; i--) {
    const idx = AGENTS.findIndex((a) => log[i].includes(a.key));
    if (idx !== -1) {
      activeIdx = idx;
      break;
    }
  }

  return (
    <div className="rounded-lg border border-border bg-surface p-6 overflow-x-auto">
      <div className="flex items-center gap-0 min-w-[720px]">
        {AGENTS.map((agent, i) => {
          const done = i < activeIdx || (!running && activeIdx === AGENTS.length - 1 && i <= activeIdx);
          const current = i === activeIdx && running;
          return (
            <div key={agent.key} className="flex items-center flex-1 last:flex-none">
              <div className="flex flex-col items-center gap-2 w-20">
                <div
                  className={clsx(
                    "h-9 w-9 rounded-full flex items-center justify-center font-mono text-xs font-medium border transition-colors",
                    current && "border-signal-amber text-signal-amber shadow-[0_0_0_4px_rgba(240,168,59,0.15)] animate-pulse",
                    done && !current && "border-signal-green text-signal-green bg-signal-green/10",
                    !current && !done && "border-border text-mute"
                  )}
                >
                  {String(i + 1).padStart(2, "0")}
                </div>
                <div className="text-center">
                  <div className="text-xs font-medium text-ink">{agent.label}</div>
                  <div className="text-[10px] text-mute font-mono">{agent.role}</div>
                </div>
              </div>
              {i < AGENTS.length - 1 && (
                <div
                  className={clsx(
                    "h-px flex-1 mx-1 mb-6",
                    i < activeIdx ? "bg-signal-green/40" : "bg-border"
                  )}
                />
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
