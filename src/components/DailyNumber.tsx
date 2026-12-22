"use client";

import { useState } from "react";
import { Note, toNotes } from "@/components/Note";

const FIELDS = [
  { key: "pay", label: "Pay after tax", hint: "What lands in your account" },
  { key: "bills", label: "Rent and debit orders", hint: "Everything that comes off by itself" },
  { key: "save", label: "Savings", hint: "Even R100 counts" },
] as const;

const rand = (n: number) => "R" + Math.round(n).toLocaleString("en-ZA").replace(/[\u00a0\u202f,]/g, " ");
const num = (s: string) => Number(s.replace(/\D/g, "").slice(0, 7)) || 0;

export default function DailyNumber() {
  const [v, setV] = useState({ pay: "15000", bills: "9500", save: "1000" });
  const [days, setDays] = useState(30);
  const left = num(v.pay) - num(v.bills) - num(v.save);
  const daily = Math.floor(left / days);
  const notes = toNotes(daily);
  const shown = notes.slice(0, 4);

  return (
    <div className="grid overflow-hidden rounded-2xl border-[2.5px] border-ink lg:grid-cols-[1fr_1.15fr]">
      <div className="grid content-start gap-5 bg-white p-6 sm:p-8">
        {FIELDS.map((f) => (
          <div key={f.key}>
            <label htmlFor={`dn-${f.key}`} className="font-bold">{f.label}</label>
            <p id={`dn-${f.key}-h`} className="text-[0.95rem] leading-snug text-ink-soft">{f.hint}</p>
            <div className="relative mt-2">
              <span className="pointer-events-none absolute left-4 top-1/2 -translate-y-1/2 font-bold" aria-hidden="true">R</span>
              <input id={`dn-${f.key}`} aria-describedby={`dn-${f.key}-h`} inputMode="numeric" value={v[f.key]} onChange={(e) => setV({ ...v, [f.key]: e.target.value.replace(/\D/g, "").slice(0, 7) })} className="field !pl-9 font-bold tabular-nums" />
            </div>
          </div>
        ))}
        <div>
          <label htmlFor="dn-days" className="flex justify-between font-bold"><span>Days until you&apos;re paid again</span><span className="tabular-nums">{days}</span></label>
          <input id="dn-days" type="range" min={1} max={31} value={days} onChange={(e) => setDays(Number(e.target.value))} className="mt-3 h-6 w-full cursor-pointer accent-ink" />
        </div>
      </div>

      <div className="flex flex-col gap-8 border-t-[2.5px] border-ink bg-sky p-6 sm:p-8 lg:border-l-[2.5px] lg:border-t-0" aria-live="polite">
        {left > 0 ? (
          <>
            <div>
              <p className="font-bold">You can spend</p>
              <p className="font-display text-[clamp(3rem,2rem+5vw,5.5rem)] leading-none tracking-tight">{rand(daily)}<span className="ml-3 font-sans text-xl font-bold tracking-normal">a day</span></p>
              <p className="mt-3 max-w-[44ch] text-ink-soft">That is {rand(left)} for food, transport and everything else, spread over {days} {days === 1 ? "day" : "days"}.</p>
            </div>
            <div className="flex min-h-[8.5rem] flex-wrap content-start items-center gap-3 lg:min-h-[16rem]" aria-hidden="true">
              {shown.map((n, i) => <Note key={`${i}-${n}`} value={n} className="lg:!h-[7.4rem] lg:!w-[15rem] lg:!px-5" />)}
              {notes.length > shown.length && <span className="font-bold">and more</span>}
            </div>
          </>
        ) : (
          <div>
            <p className="font-display text-3xl leading-tight">{left === 0 ? "Every rand is already spoken for" : `You're ${rand(-left)} short before you buy bread`}</p>
            <p className="mt-3 max-w-[44ch] text-ink-soft">Start with the debit orders. Go through your last bank statement and cancel one thing you forgot you were paying for, then try the numbers again.</p>
          </div>
        )}
      </div>
    </div>
  );
}
