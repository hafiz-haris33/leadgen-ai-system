import Link from "next/link";
import { api, Lead } from "@/lib/api";
import StatusPill from "@/components/StatusPill";

export const dynamic = "force-dynamic";

export default async function LeadsPage() {
  let leads: Lead[];
  let loadError: string | null = null;
  try {
    leads = await api.listLeads();
  } catch {
    leads = [];
    loadError = "Could not reach the backend. Is uvicorn running on port 8000?";
  }

  return (
    <div>
      <div className="mb-6">
        <h1 className="font-display text-2xl font-bold text-ink">Leads</h1>
        <p className="text-sm text-mute mt-1">Every business ingested by Agent 3, most recent first.</p>
      </div>

      {loadError && (
        <div className="rounded-lg border border-signal-red/30 bg-signal-red/5 text-signal-red text-sm px-4 py-3 mb-6">
          {loadError}
        </div>
      )}

      <div className="rounded-lg border border-border bg-surface overflow-hidden">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-border text-left text-xs font-mono text-mute uppercase tracking-wide">
              <th className="px-5 py-3 font-medium">Business</th>
              <th className="px-5 py-3 font-medium">Niche</th>
              <th className="px-5 py-3 font-medium">Location</th>
              <th className="px-5 py-3 font-medium">Email</th>
              <th className="px-5 py-3 font-medium">Website</th>
              <th className="px-5 py-3 font-medium">Status</th>
            </tr>
          </thead>
          <tbody>
            {leads.length === 0 && !loadError && (
              <tr>
                <td colSpan={6} className="px-5 py-8 text-center text-mute text-sm">
                  No leads yet — run the pipeline from the Console to populate this table.
                </td>
              </tr>
            )}
            {leads.map((lead) => (
              <tr key={lead.id} className="border-b border-border/60 last:border-0 hover:bg-raised/50 transition-colors">
                <td className="px-5 py-3">
                  <Link href={`/leads/${lead.id}`} className="text-ink font-medium hover:text-signal-amber transition-colors">
                    {lead.name}
                  </Link>
                </td>
                <td className="px-5 py-3 text-mute">{lead.niche}</td>
                <td className="px-5 py-3 text-mute">{lead.location}</td>
                <td className="px-5 py-3 font-mono text-xs text-mute">{lead.email}</td>
                <td className="px-5 py-3">
                  {lead.has_website ? (
                    <StatusPill label="has site" tone="blue" />
                  ) : (
                    <StatusPill label="no site" tone="neutral" />
                  )}
                </td>
                <td className="px-5 py-3">
                  {lead.is_email_sent ? (
                    <StatusPill label="sent" tone="green" />
                  ) : (
                    <StatusPill label="pending" tone="amber" />
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
