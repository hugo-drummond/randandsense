# Rand & Sense

**A financial-education video channel where the videos build and publish themselves.**

Rand & Sense teaches South Africans about money — bank fees, store accounts, payday loans, funeral policies, the real cost of a phone upgrade. The content is short-form vertical video for TikTok, Instagram Reels and Facebook.

The interesting part is that nobody edits the videos. A written script goes in one end, and a finished, captioned, voiced, music-scored 9:16 video comes out the other and schedules itself to post at 19:00.

There is also a small commerce site at randandcents.co.za selling budget-planner PDFs, which the channel feeds.

---

## What's actually automated

Being precise about this, because "fully automated" gets thrown around loosely:

| Stage | Status |
|---|---|
| Topic selection and script writing | **manual** — 69 hand-authored JSON scripts |
| Image generation | **built, currently paused** (`DAILY_IMAGE_LIMIT = 0`) — falls back to a reference image |
| Voice synthesis | automated |
| Caption generation and timing | automated |
| Video assembly | automated |
| Upload and scheduling | automated |
| Posting to Facebook + Instagram | automated |
| Posting to TikTok | automated via Buffer — **currently needs a fresh Buffer token** |

So: **production and distribution are automated; authorship is not.** Give it a script file and it does everything else, forever, on a six-hour loop.

Two caveats on the current state, both reversible and neither architectural:

- **The Buffer token needs replacing.** Buffer is what posts to TikTok on a schedule, and it ran that way end to end. The stored token is no longer valid, so that leg is idle until it's reissued. `tiktok_upload.py` is the fallback — it pushes drafts to the TikTok inbox for manual publishing, because direct API publishing requires an audited partner app.
- **Image generation is paused** (`DAILY_IMAGE_LIMIT = 0`) to control cost, not because it broke. Raising the limit resumes it.

---

## How a video gets made

`scripts/generate_video.py` takes a script JSON and produces an MP4.

**Voice** — Microsoft `edge-tts` with the `en-ZA-LukeNeural` South African voice. Free, no API quota. A subtle echo is applied, then a 16 kHz mono copy is rendered for the caption stage.

**Captions** — this is the part that makes the videos look professionally edited. `faster-whisper` transcribes the *generated* audio back to text with word-level timestamps. Rather than trusting the script's timing, the system listens to what was actually said and aligns to that. Words are grouped by pauses (a gap over 0.3s starts a new group), rendered 2–3 at a time as ASS subtitles, with the currently-spoken word highlighted in purple against white. It also patches known mistranscriptions — Whisper reliably hears "rands" as "rans".

**Images** — Gemini 2.5 Flash Image, prompted against a reference frame to hold one consistent character and art style across every video in the channel. Results are cached by MD5 of the prompt, so a repeated prompt costs nothing.

**Assembly** — ffmpeg. Each scene gets a Ken Burns pan-and-zoom, exported frame by frame at 25 fps, with a 2.5-second animated intro. Voice is mixed at 1.4× over background music at 0.1×, then the whole thing is sped up 1.1× because short-form audiences won't sit through natural pacing.

Output: 1080×1920 H.264, fast-start, ready to upload.

---

## How it publishes

A launchd daemon runs `auto_pipeline.py` continuously on a six-hour loop:

1. Scan `scripts/video-scripts/` for scripts with no built video
2. Build them four at a time, 10-minute timeout each
3. Upload to Supabase Storage, then schedule via Buffer's GraphQL API — one post per day at 19:00 SAST, which is what publishes to TikTok
4. Post the same videos directly to Facebook and Instagram via the Graph API

A second job, `daily_agent.py`, runs at 20:00 each night: marks the day's post published, deletes the local video file to reclaim disk, and queues a replacement.

Failed Buffer posts go to a retry queue rather than being dropped.

---

## Stack

**Pipeline** — Python 3.10, ffmpeg, `edge-tts`, `faster-whisper`, Gemini 2.5 Flash Image
**Orchestration** — macOS launchd (one daemon, one nightly job)
**Storage + state** — Supabase (Postgres + Storage)
**Distribution** — Buffer GraphQL, Meta Graph API, TikTok Content Posting API
**Site** — Next.js 16, React 19, TypeScript, Tailwind, Stripe, Resend

---

## Repository layout

```
scripts/
  auto_pipeline.py      6-hour orchestration loop
  generate_video.py     Script JSON → finished MP4
  daily_agent.py        Nightly cleanup and replacement scheduling
  buffer_schedule.py    Upload + schedule via Buffer
  meta_post.py          Direct Facebook + Instagram publishing
  meta_schedule.py      Scheduled Facebook publishing
  tiktok_upload.py      OAuth PKCE + chunked upload to TikTok inbox
  _env.py               Credential loading from outside the repo
  video-scripts/        69 hand-authored content scripts
src/app/                Next.js commerce site
```

~5,400 lines of Python across 118 commits.

See **[ARCHITECTURE.md](ARCHITECTURE.md)** for the full pipeline, the script schema, and the state files.

---

## Running it

Requires Python 3.10+, ffmpeg, and Node 20+ for the site.

```bash
git clone https://github.com/hugo-drummond/randandsense.git
cd randandsense
pip install -r requirements.txt
```

Credentials are **not** read from a file inside the repo. `scripts/_env.py` loads them from a path outside the working tree, and real environment variables take precedence. See `.env.example` for the names required.

Build a single video without touching any scheduling:

```bash
python3 scripts/generate_video.py scripts/video-scripts/bank-fees.json ~/Desktop/out.mp4
```

The site runs separately:

```bash
npm install && npm run dev
```

---

## A note on the content

These videos give opinions about money to a South African audience. Several name specific financial products and providers.

That is commentary and consumer education, not regulated financial advice, and it is not presented by a licensed adviser. If you fork this for similar content, be aware that South Africa's FAIS Act draws a line around product-specific recommendations, and that line is worth understanding before you publish at volume. The scripts in this repo currently carry no disclaimer; adding one is on the list.
