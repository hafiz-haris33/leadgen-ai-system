"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { LayoutGrid, Users, FileBarChart } from "lucide-react";
import clsx from "clsx";

const NAV_ITEMS = [
  { href: "/", label: "Console", icon: LayoutGrid },
  { href: "/leads", label: "Leads", icon: Users },
  { href: "/reports", label: "Reports", icon: FileBarChart },
];

export default function SideNav() {
  const pathname = usePathname();

  return (
    <aside className="w-60 shrink-0 border-r border-border bg-surface/60 px-5 py-8 hidden md:flex md:flex-col">
      <div className="mb-10 px-1">
        <div className="font-display text-lg font-bold tracking-tight text-ink">Outreach Ops</div>
        <div className="text-xs text-mute font-mono mt-0.5">v1.0 · 8-agent pipeline</div>
      </div>
      <nav className="flex flex-col gap-1">
        {NAV_ITEMS.map(({ href, label, icon: Icon }) => {
          const active = pathname === href;
          return (
            <Link
              key={href}
              href={href}
              className={clsx(
                "flex items-center gap-2.5 rounded-md px-3 py-2 text-sm transition-colors",
                active ? "bg-raised text-ink" : "text-mute hover:text-ink hover:bg-raised/60"
              )}
            >
              <Icon size={16} strokeWidth={2} className={active ? "text-signal-amber" : ""} />
              {label}
            </Link>
          );
        })}
      </nav>
      <div className="mt-auto px-1 pt-8 text-xs text-mute leading-relaxed border-t border-border/70">
        <p className="pt-4">Scraper → Finder → Ingest → Audit → Copy → QA → Send → Analyst</p>
      </div>
    </aside>
  );
}
