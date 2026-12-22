/** The mark is a banknote with the R punched out of it, tilted the way a cashier hands it over. */
export default function Logo({ onInk = false }: { onInk?: boolean }) {
  const line = onInk ? "#ffffff" : "#241a2b";
  return (
    <span className="inline-flex items-center gap-2.5">
      <svg viewBox="0 0 56 40" className="h-9 w-auto" aria-hidden="true">
        <g transform="rotate(-7 28 20)">
          <rect x="4" y="6" width="48" height="28" rx="3.5" fill="#ffa62b" stroke="#241a2b" strokeWidth="3" />
          <circle cx="28" cy="20" r="10.5" fill="#fff" stroke="#241a2b" strokeWidth="2.5" />
          <path d="M24.5 26V14.2h4.2a3.5 3.5 0 0 1 0 7h-4.2m4.4 0L32.4 26" fill="none" stroke="#241a2b" strokeWidth="2.8" strokeLinejoin="round" strokeLinecap="round" />
        </g>
      </svg>
      <span className="font-display text-[1.15rem] leading-none tracking-tight" style={{ color: line }}>
        Rands and Sense
      </span>
    </span>
  );
}
