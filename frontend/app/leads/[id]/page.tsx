import Link from "next/link";
import { ArrowLeft } from "lucide-react";
import { api, Draft } from "@/lib/api";
import StatusPill from "@/components/StatusPill";
import ResponseLogger from "@/components/ResponseLogger";

export const dynamic = "force-dynamic";

export default async function LeadDetailPage({ params }: { params: { id: string } }) {
  const businessId = Number(params.id);
  let drafts: Draft[];
  let loadError: string | null = null;
  try {
    drafts = await api.getDrafts(businessId);
  } catch {
    drafts = [];
    loadError = "Could not reach the backend.";
  }

  return (
    <div>
      <Link href="/leads" className="inline-flex items-center gap-1.5 text-xs text-mute hover:text-ink mb-6 transition-colors">
        <ArrowLeft size={13} /> Back to leads
      </Link>

      <div className="mb-6">
        <h1 className="font-display text-2xl font-bold text-ink">Draft history</h1>
        <p className="text-sm text-mute mt-1 font-mono">business_id: {businessId}</p>
      </div>

      {loadError && (
        <div className="rounded-lg border border-signal-red/30 bg-signal-red/5 text-signal-red text-sm px-4 py-3 mb-6">
          {loadError}
        </div>
      )}

      <div className="space-y-4 mb-8">
        {drafts.length === 0 && !loadError && (
          <p className="text-sm text-mute">No drafts yet for this lead.</p>
        )}
        {drafts.map((d) => (
          <div key={d.id} className="rounded-lg border border-border bg-surface p-5">
            <div className="flex items-center justify-between mb-3 flex-wrap gap-2">
              <h3 className="font-medium text-ink text-sm">{d.subject}</h3>
              <div className="flex items-center gap-2">
                {d.qa_score !== null && (
                  <StatusPill
                    label={`QA ${d.qa_score}/100`}
                    tone={d.qa_score >= 90 ? "green" : "amber"}
                  />
                )}
                {d.sent ? <StatusPill label="sent" tone="green" /> : <StatusPill label="not sent" tone="neutral" />}
                {d.rewrite_count > 0 && (
                  <StatusPill label={`rewrite #${d.rewrite_count}`} tone="blue" />
                )}
              </div>
            </div>
            <p className="text-sm text-mute whitespace-pre-line leading-relaxed">{d.body}</p>
            {d.qa_feedback && (
              <div className="mt-3 pt-3 border-t border-border/70">
                <p className="text-xs font-mono text-mute">
                  <span className="text-ink">QA feedback: </span>
                  {d.qa_feedback}
                </p>
              </div>
            )}
          </div>
        ))}
      </div>

      <ResponseLogger businessId={businessId} />
    </div>
  );
}
