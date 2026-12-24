"use client";

import Link from "next/link";
import Script from "next/script";
import { useId, useState } from "react";
import { EMAIL } from "@/lib";

// Trimmed because a line break saved with the key makes Google reject it.
const SITE_KEY = (process.env.NEXT_PUBLIC_RECAPTCHA_SITE_KEY || "").trim();

type Captcha = { ready: (cb: () => void) => void; execute: (key: string, o: { action: string }) => Promise<string> };

async function captchaToken(): Promise<string> {
  const g = (window as unknown as { grecaptcha?: Captcha }).grecaptcha;
  if (!SITE_KEY || !g) return "";
  return new Promise((resolve, reject) => {
    // ready() never calls back if Google's script stalls, and execute() can throw instead of rejecting.
    // Either way, reject so the form shows its error rather than staying on "Sending your planner".
    const timer = setTimeout(() => reject(new Error("reCAPTCHA timed out")), 10_000);
    g.ready(async () => {
      try {
        resolve(await g.execute(SITE_KEY, { action: "free_planner" }));
      } catch (err) {
        reject(err);
      } finally {
        clearTimeout(timer);
      }
    });
  });
}

export default function FreePlannerForm() {
  const id = useId();
  const [email, setEmail] = useState("");
  const [marketing, setMarketing] = useState(false);
  const [state, setState] = useState<"idle" | "sending" | "sent">("idle");
  const [error, setError] = useState("");
  const [subscribed, setSubscribed] = useState(false);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setState("sending");
    setError("");
    try {
      const resp = await fetch("/api/free-planner", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, marketing, recaptchaToken: await captchaToken() }),
      });
      if (!resp.ok) throw new Error();
      setSubscribed((await resp.json()).subscribed === true);
      setState("sent");
    } catch {
      setError(`The planner didn't send. Check your email address and try again, or write to ${EMAIL}.`);
      setState("idle");
    }
  }

  if (state === "sent")
    return (
      <div role="status">
        <h3 className="!text-2xl">Your planner is ready</h3>
        <a href="/downloads/free-7-day-planner.pdf" download="7-day-budget-planner.pdf" className="btn btn-ink mt-4">Download the planner</a>
        <p className="mt-4">We also sent a copy to <strong className="break-all">{email}</strong>. If you can&apos;t see it, look in your Promotions or spam folder.</p>
        {marketing && (
          <p className="mt-2">
            {subscribed ? "You're also on the list for budget tips and new planners." : `We couldn't add you to the list for new planners. Write to ${EMAIL} and we'll add you.`}
          </p>
        )}
        <Link href="/start" className="link mt-4 inline-block">See what to do first</Link>
      </div>
    );

  return (
    <form onSubmit={submit}>
      {SITE_KEY && <Script src={`https://www.google.com/recaptcha/api.js?render=${SITE_KEY}`} strategy="lazyOnload" />}
      <label htmlFor={`${id}-email`} className="block font-bold">Your email address</label>
      <div className="mt-2 flex flex-col gap-3 sm:flex-row">
        <input id={`${id}-email`} type="email" required autoComplete="email" value={email} onChange={(e) => setEmail(e.target.value)} placeholder="you@example.com" className="field sm:flex-1" />
        <button type="submit" disabled={state === "sending"} className="btn btn-ink shrink-0">{state === "sending" ? "Sending your planner" : "Send me the planner"}</button>
      </div>
      <label className="mt-4 flex cursor-pointer items-start gap-3 leading-snug">
        <input type="checkbox" checked={marketing} onChange={(e) => setMarketing(e.target.checked)} className="mt-0.5 h-5 w-5 shrink-0 accent-ink" />
        <span>Also email me budget tips, and tell me when new planners are ready</span>
      </label>
      {error && <p role="alert" className="mt-4 rounded-md border-2 border-r50 bg-white p-3 font-semibold text-r50">{error}</p>}
    </form>
  );
}
