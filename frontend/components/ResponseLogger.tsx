"use client";

import { useState } from "react";
import { api } from "@/lib/api";

const STATUSES = ["Positive", "Negative", "Interested", "Closed"];

export default function ResponseLogger({ businessId }: { businessId: number }) {
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState<string | null>(null);

  const handleLog = async (status: string) => {
    setSaving(true);
    setSaved(null);
    try {
      await api.logResponse(businessId, status);
      setSaved(status);
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="rounded-lg border border-border bg-surface p-5">
      <h2 className="text-sm font-medium text-ink mb-1">Log a reply</h2>
      <p className="text-xs text-mute mb-4">Feeds Agent 8's weekly niche-performance report.</p>
      <div className="flex gap-2 flex-wrap">
        {STATUSES.map((s) => (
          <button
            key={s}
            disabled={saving}
            onClick={() => handleLog(s)}
            className="text-xs font-mono border border-border rounded-md px-3 py-1.5 text-mute hover:text-ink hover:border-signal-amber transition-colors disabled:opacity-50"
          >
            {s}
          </button>
        ))}
      </div>
      {saved && <p className="text-xs text-signal-green mt-3 font-mono">Logged: {saved}</p>}
    </div>
  );
}
