const NOTES: Record<number, string> = { 200: "#ffa62b", 100: "#2b69ae", 50: "#c43a4b", 20: "#8b5e3c", 10: "#2f7d52" };

/** A plain drawn note or coin. Deliberately nothing like the real artwork: only the colour is borrowed. */
export function Note({ value, className = "" }: { value: number; className?: string }) {
  const bg = NOTES[value];
  if (!bg)
    return (
      <span className={`inline-flex h-14 w-14 items-center justify-center rounded-full border-[2.5px] border-ink bg-[#d9dde2] text-sm font-bold ${className}`}>
        R{value}
      </span>
    );
  return (
    <span
      className={`inline-flex h-16 w-[8.6rem] items-center justify-between rounded-[5px] border-[2.5px] border-ink px-2.5 sm:h-[5.2rem] sm:w-[11rem] sm:px-3.5 ${className}`}
      style={{ background: bg }}
    >
      <span className="h-7 w-7 rounded-full bg-white/85 sm:h-10 sm:w-10" />
      <span className="font-display text-xl leading-none sm:text-[1.7rem]" style={{ color: value === 200 ? "#241a2b" : "#fff" }}>R{value}</span>
    </span>
  );
}

/** Splits an amount into the notes and coins you would draw for it, biggest first. */
export function toNotes(amount: number): number[] {
  const out: number[] = [];
  let left = Math.max(0, Math.floor(amount));
  for (const v of [200, 100, 50, 20, 10, 5, 2, 1]) while (left >= v) { out.push(v); left -= v; }
  return out;
}
