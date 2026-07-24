import clsx from "clsx";

export default function StatusPill({
  label,
  tone = "neutral",
}: {
  label: string;
  tone?: "neutral" | "green" | "amber" | "red" | "blue";
}) {
  return (
    <span
      className={clsx(
        "inline-flex items-center rounded-full px-2.5 py-0.5 text-[11px] font-mono font-medium border",
        tone === "green" && "border-signal-green/40 text-signal-green bg-signal-green/10",
        tone === "amber" && "border-signal-amber/40 text-signal-amber bg-signal-amber/10",
        tone === "red" && "border-signal-red/40 text-signal-red bg-signal-red/10",
        tone === "blue" && "border-signal-blue/40 text-signal-blue bg-signal-blue/10",
        tone === "neutral" && "border-border text-mute"
      )}
    >
      {label}
    </span>
  );
}
