import { api, WeeklyReport } from "@/lib/api";

export const dynamic = "force-dynamic";

function Bars({ data, tone }: { data: Record<string, number>; tone: string }) {
  const entries = Object.entries(data);
  const max = Math.max(1, ...entries.map(([, v]) => v));
  if (entries.length === 0) return <p className="text-xs text-mute">No data yet.</p>;
  return (
    <div className="space-y-2.5">
      {entries.map(([key, value]) => (
        <div key={key} className="flex items-center gap-3">
          <span className="text-xs font-mono text-mute w-28 shrink-0 truncate">{key}</span>
          <div className="flex-1 h-2 rounded-full bg-raised overflow-hidden">
            <div
              className="h-full rounded-full"
              style={{ width: `${(value / max) * 100}%`, backgroundColor: tone }}
            />
          </div>
          <span className="text-xs font-mono text-ink w-6 text-right">{value}</span>
        </div>
      ))}
    </div>
  );
}

export default async function ReportsPage() {
  let reports: WeeklyReport[];
  let loadError: string | null = null;
  try {
    reports = await api.getWeeklyReports();
  } catch {
    reports = [];
    loadError = "Could not reach the backend.";
  }

  return (
    <div>
      <div className="mb-6">
        <h1 className="font-display text-2xl font-bold text-ink">Weekly reports</h1>
        <p className="text-sm text-mute mt-1">Agent 8's niche performance breakdown and AI-generated insights.</p>
      </div>

      {loadError && (
        <div className="rounded-lg border border-signal-red/30 bg-signal-red/5 text-signal-red text-sm px-4 py-3 mb-6">
          {loadError}
        </div>
      )}

      <div className="space-y-6">
        {reports.length === 0 && !loadError && (
          <p className="text-sm text-mute">
            No reports yet. Agent 8 generates one at the end of every pipeline run.
          </p>
        )}
        {reports.map((r) => (
          <div key={r.id} className="rounded-lg border border-border bg-surface p-6">
            <div className="flex items-center justify-between mb-4 flex-wrap gap-2">
              <span className="text-xs font-mono text-mute">
                {new Date(r.week_start).toLocaleDateString()} — {new Date(r.week_end).toLocaleDateString()}
              </span>
              <span className="text-xs font-mono text-signal-green">{r.total_emails_sent} sent</span>
            </div>

            <p className="text-sm text-ink leading-relaxed mb-6 border-l-2 border-signal-amber pl-4">
              {r.ai_insight_summary}
            </p>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <h3 className="text-xs font-mono text-mute uppercase tracking-wide mb-3">By niche</h3>
                <Bars data={r.niche_breakdown} tone="#5BA3F0" />
              </div>
              <div>
                <h3 className="text-xs font-mono text-mute uppercase tracking-wide mb-3">By response</h3>
                <Bars data={r.response_breakdown} tone="#3ECF8E" />
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
