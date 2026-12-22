import { getProduct } from "@/data/products";

const INK = "#241a2b", W = "#ffffff", O = "#ffa62b", B = "#2b69ae", R = "#c43a4b", G = "#2f7d52", N = "#8b5e3c";

/** Each planner takes a note colour and one drawing of what you do inside it. */
const COVERS: Record<string, { bg: string; fg: string; title: string[]; art: React.ReactNode }> = {
  "30-day-budget-tracker": {
    bg: B, fg: W, title: ["30-day", "budget", "tracker"],
    art: <g>{Array.from({ length: 30 }, (_, i) => {
      const x = 27 + (i % 6) * 31, y = 150 + Math.floor(i / 6) * 27;
      return <rect key={i} x={x - 11} y={y - 9} width="23" height="19" rx="3" fill={i < 17 ? O : "none"} stroke={i < 17 ? INK : W} strokeWidth="2.4" />;
    })}</g>,
  },
  "debt-snowball-tracker": {
    bg: R, fg: W, title: ["Debt", "snowball", "tracker"],
    art: <g fill={W} stroke={INK} strokeWidth="3">
      <path d="M-5 285 215 190V300H-5Z" fill="#8f2433" stroke="none" />
      <circle cx="26" cy="257" r="12" /><circle cx="66" cy="232" r="19" /><circle cx="135" cy="183" r="37" />
      <path d="M115 175q12-18 32-12M55 226q5-8 14-6" fill="none" strokeWidth="2.4" strokeLinecap="round" />
    </g>,
  },
  "savings-goal-tracker": {
    bg: G, fg: W, title: ["Savings", "goal", "tracker"],
    art: <g stroke={INK} strokeWidth="3">
      {[26, 44, 66, 92, 118].map((h, i) => <rect key={i} x={20 + i * 35} y={282 - h} width="29" height={h} rx="3" fill={i === 4 ? O : W} />)}
      <path d="M174.5 164V136M174.5 137l21 7-21 8" fill={R} strokeLinejoin="round" />
    </g>,
  },
  "expense-log": {
    bg: N, fg: W, title: ["Monthly", "expense", "log"],
    art: <g>
      <path d="M52 146H158V300H52Z" fill={W} stroke={INK} strokeWidth="3" />
      {[170, 188, 206, 224, 242, 260].map((y, i) => <g key={y} stroke={INK} strokeWidth="4" strokeLinecap="round"><path d={`M66 ${y}h${[42, 30, 48, 36, 44, 28][i]}`} /><path d={`M${[128, 132, 124, 132, 128, 126][i]} ${y}H144`} stroke={R} /></g>)}
      <path d="M52 146l8.8 7 8.8-7 8.8 7 8.8-7 8.9 7 8.8-7 8.9 7 8.8-7 8.9 7 8.8-7 8.9 7 8.8-7" fill={N} stroke={INK} strokeWidth="3" strokeLinejoin="round" />
    </g>,
  },
  "50-30-20-planner": {
    bg: O, fg: INK, title: ["50/30/20", "budget", "planner"],
    art: <g stroke={INK} strokeWidth="3">
      <rect x="20" y="148" width="85" height="134" rx="4" fill={B} />
      <rect x="111" y="148" width="79" height="78" rx="4" fill={R} />
      <rect x="111" y="232" width="79" height="50" rx="4" fill={G} />
    </g>,
  },
  "no-spend-challenge": {
    bg: "#e9f2fa", fg: INK, title: ["30-day", "no-spend", "challenge"],
    art: <g stroke={INK} strokeWidth="3" strokeLinejoin="round">
      <rect x="34" y="176" width="142" height="86" rx="9" fill={N} />
      <path d="M34 200H176" /><rect x="136" y="207" width="50" height="28" rx="6" fill={O} /><circle cx="151" cy="221" r="4.5" fill={INK} />
      <path d="M58 158 152 280" stroke={INK} strokeWidth="15" strokeLinecap="round" /><path d="M58 158 152 280" stroke={R} strokeWidth="8.5" strokeLinecap="round" />
    </g>,
  },
  "couples-budget-planner": {
    bg: B, fg: W, title: ["Couples", "budget", "planner"],
    art: <g strokeWidth="3" stroke={INK}>
      <circle cx="78" cy="217" r="53" fill={O} /><circle cx="132" cy="217" r="53" fill={R} />
      <path d="M105 171.4a53 53 0 0 1 0 91.2 53 53 0 0 1 0-91.2Z" fill={W} />
    </g>,
  },
  "student-budget-tracker": {
    bg: O, fg: INK, title: ["Student", "budget", "tracker"],
    art: <g stroke={INK} strokeWidth="3" strokeLinejoin="round">
      <rect x="40" y="254" width="134" height="26" rx="4" fill={G} /><rect x="52" y="228" width="118" height="26" rx="4" fill={B} /><rect x="36" y="202" width="126" height="26" rx="4" fill={R} />
      <path d="M100 146 172 171 100 196 28 171Z" fill={INK} /><path d="M165 173v27" strokeWidth="4" /><circle cx="165" cy="204" r="6" fill={W} />
    </g>,
  },
};

const BUNDLES: Record<string, { title: string[]; fan: string[] }> = {
  "monthly-budget-bundle": { title: ["Monthly", "bundle"], fan: ["30-day-budget-tracker", "expense-log", "30-day-budget-tracker"] },
  "debt-free-bundle": { title: ["Debt-free", "bundle"], fan: ["expense-log", "savings-goal-tracker", "debt-snowball-tracker"] },
  "complete-finance-bundle": { title: ["Complete", "bundle"], fan: ["savings-goal-tracker", "debt-snowball-tracker", "30-day-budget-tracker"] },
  "ultimate-finance-bundle": { title: ["Ultimate", "bundle"], fan: ["50-30-20-planner", "couples-budget-planner", "student-budget-tracker"] },
};

function Single({ slug }: { slug: string }) {
  const c = COVERS[slug];
  return (
    <svg viewBox="0 0 210 297" className="block h-auto w-full rounded-[4%/3%] border-[2.5px] border-ink" style={{ background: c.bg }} aria-hidden="true">
      {c.art}
      <text fill={c.fg} fontSize={c.title[0].length > 7 ? 27 : 31} style={{ fontFamily: "var(--font-display)", letterSpacing: "-0.02em" }}>
        {c.title.map((t, i) => <tspan key={t} x="18" y={44 + i * 34}>{t}</tspan>)}
      </text>
    </svg>
  );
}

export default function PlannerCover({ slug, className = "" }: { slug: string; className?: string }) {
  const name = getProduct(slug)?.name ?? "Planner";
  const b = BUNDLES[slug];
  return (
    <div role="img" aria-label={`Cover of the ${name}`} className={className}>
      {b ? (
        <div className="relative overflow-hidden rounded-[4%/3%] border-[2.5px] border-ink bg-sky" style={{ aspectRatio: "210 / 297" }}>
          <svg viewBox="0 0 210 297" className="absolute inset-0 h-full w-full" aria-hidden="true">
            <text fill={INK} fontSize="29" style={{ fontFamily: "var(--font-display)", letterSpacing: "-0.02em" }}>
              {b.title.map((t, i) => <tspan key={t} x="18" y={42 + i * 32}>{t}</tspan>)}
            </text>
          </svg>
          {b.fan.map((s, i) => (
            <div key={i} className="absolute left-[25%] top-[41%] w-1/2 origin-bottom" style={{ transform: `translateX(${(i - 1) * 32}%) rotate(${(i - 1) * 12}deg)`, zIndex: i === 1 ? 2 : 1 }}>
              <Single slug={s} />
            </div>
          ))}
        </div>
      ) : (
        <Single slug={slug} />
      )}
    </div>
  );
}
