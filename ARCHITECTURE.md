# Architecture

How a JSON file becomes a published video.

- [System overview](#system-overview)
- [The script format](#the-script-format)
- [The build pipeline](#the-build-pipeline)
- [Distribution](#distribution)
- [Orchestration](#orchestration)
- [State](#state)
- [The commerce site](#the-commerce-site)
- [Design decisions](#design-decisions)
- [Known limitations](#known-limitations)

---

## System overview

```mermaid
flowchart TB
    SCRIPTS["scripts/video-scripts/*.json
    69 hand-authored scripts"]

    subgraph build[generate_video.py]
        TTS["edge-tts
        en-ZA-LukeNeural"]
        WHISPER["faster-whisper
        word-level timing"]
        IMG["Gemini 2.5 Flash Image
        (paused — reference fallback)"]
        FF["ffmpeg
        Ken Burns + mix"]
    end

    MP4["~/Desktop/videos/{slug}.mp4"]
    STORE[("Supabase
    Storage + Postgres")]

    BUF["Buffer GraphQL
    19:00 SAST daily"]
    META["Meta Graph API
    FB Page + IG Reels"]
    TT["TikTok inbox
    manual publish"]

    SCRIPTS --> TTS --> WHISPER
    SCRIPTS --> IMG
    WHISPER --> FF
    IMG --> FF
    FF --> MP4
    MP4 --> STORE
    STORE --> BUF
    STORE --> META
    MP4 --> TT
```

Two launchd jobs drive everything. There is no server, no queue broker, and no CI — the whole system runs on one Mac, coordinated through JSON state files and a Postgres table.

That is a deliberate ceiling. For a channel posting once a day, a scheduler daemon plus flat-file state is the right amount of machinery, and adding infrastructure would be cost without benefit.

---

## The script format

Each file in `scripts/video-scripts/` is one video. The schema separates what is *said* from what is *shown*:

```jsonc
{
  "title": "Payday Loans",
  "script": [
    ["s01", "Cash loan companies are not your friend."],
    ["s02", "A 5,000 rand loan at 28% interest..."]
  ],
  "scenes": [
    ["s01", "cash loan storefronts on a busy street", "CASH LOAN COMPANIES", "zoom_in"],
    ["s02", "a worried man reading a statement",      "28% INTEREST",        "pan_up"]
  ],
  "description": "caption + hashtags for the post"
}
```

- `script[i]` — scene ID and the narration read aloud
- `scenes[i]` — scene ID, the **image prompt**, hard-coded on-screen text, and the Ken Burns move (`zoom_in`, `pan_up`, `pan_down`)
- `description` — the social caption

Scene IDs join the two arrays, so narration and visuals can be edited independently.

`create_new_scripts.py` exists as a bulk template for authoring new scripts. There is no AI script writer in the pipeline — topic choice and copy are human decisions, which is the deliberate boundary of the automation.

---

## The build pipeline

`scripts/generate_video.py`. Runs as: script JSON in, MP4 out.

### 1. Voice

All narration lines are joined with `" ... "` separators and synthesised through Microsoft `edge-tts` using `en-ZA-LukeNeural` — a South African English voice, which matters for a channel about South African money.

Free and unmetered, unlike commercial TTS. Output is AAC at 192k, plus a 16 kHz mono copy rendered specifically for the caption stage.

### 2. Captions

The most important stage for perceived production quality, and the one worth understanding.

Rather than timing captions from the script, the system **transcribes its own generated audio** with `faster-whisper` (base model, int8 on CPU) to recover word-level timestamps. Captions are aligned to what was actually spoken, so they never drift — even though the audio is later sped up.

From those timestamps it builds an ASS subtitle file:

- words grouped by pauses — a gap over 0.3s starts a new group
- 2–3 words on screen at a time
- the currently-spoken word highlighted purple (`#4560E9`), the rest white
- Arial Bold Italic, positioned low-centre for vertical video
- known mistranscriptions patched — Whisper consistently hears "rands" as "rans"

### 3. Images

Gemini 2.5 Flash Image, prompted with a style reference frame plus a fixed character description, so every video in the channel features a recognisably consistent person and art style rather than drifting between generations.

Results cache to `scripts/image-library/` keyed by MD5 of the prompt, making repeats free. Output is corrected to a strict 9:16 crop.

**Currently paused.** `DAILY_IMAGE_LIMIT = 0` — the pipeline falls back to the reference image rather than generating. This is a cost control, not a fault; setting the limit above zero resumes generation.

`VEO_ENABLED = False` likewise disables generative *video*. The current pipeline is stills plus motion, not generated footage.

### 4. Assembly

ffmpeg, driven frame by frame:

- 2.5-second intro — animated zoom on the first image, fading up from black
- per scene — the image scaled to 1.3× then panned and cropped, zooming ~5% per frame, exported as PNG frames at 25 fps
- scene duration is total audio length divided by scene count, so visuals always fit the narration
- audio mix — voice at 1.4×, background music at 0.1× with fades
- the finished video is sped to 1.1×, since natural pacing loses short-form audiences

Final output is 1080×1920 H.264 with fast-start flags for streaming.

---

## Distribution

Three paths, each with a different auth model and a different degree of automation.

| Path | Platform | Mechanism | Automated? |
|---|---|---|---|
| `buffer_schedule.py` | TikTok via Buffer | GraphQL, one post/day at 19:00 SAST | fully — **primary path** |
| `meta_post.py` | Facebook Page + Instagram Reels | Graph API, immediate | fully |
| `meta_schedule.py` | Facebook | Graph API, scheduled | fully |
| `tiktok_upload.py` | TikTok direct | OAuth PKCE + chunked upload to **inbox** | fallback — drafts only |

**Buffer** is the primary scheduler. Videos upload to Supabase Storage first so Buffer receives a public URL rather than a file, then the script queries connected channels for free slots (max 10 queued per channel) and books the next available 19:00.

**Meta** runs alongside as a redundant path. Instagram requires creating a media container and polling it — up to 18 attempts at 10-second intervals — until it reports `FINISHED` before publishing can proceed.

**TikTok** is published by Buffer, not by direct API call — that is the automated path and it has run the channel end to end. `tiktok_upload.py` exists as a fallback: it uses `post/publish/inbox/video/init/` with chunked upload and a 15-second gap between videos to avoid throttling, landing drafts in the account inbox for manual publishing. Direct API publishing requires an audited partner app, which is why the scheduler route is preferred rather than merely convenient.

Failed Buffer posts land in `buffer_retry_queue.json` and are retried by the nightly agent once slots free up.

Note that Buffer's **legacy REST** API is deprecated with a sunset of 1 February 2027. `buffer_schedule.py` already targets the GraphQL API, so it is unaffected.

---

## Orchestration

Two launchd jobs, both running Python 3.10 via pyenv.

**`com.randandsense.pipeline`** → `auto_pipeline.py`
`KeepAlive = true`, so it restarts on exit and starts at login. Internally it loops forever: scan for unbuilt scripts, build up to four in parallel with a 10-minute timeout each and a 45-second gap between batches, schedule via Buffer, post to Meta, then sleep six hours. Logs to `scripts/pipeline.log`.

**`com.randandsense.dailyagent`** → `daily_agent.py`
Fires at 20:00 SAST daily, an hour after the day's post goes live. It marks the post published in Postgres, deletes the local MP4 to reclaim disk, and schedules a replacement to keep the queue topped up. Logs to `scripts/daily_agent.log`.

---

## State

Coordination is flat files plus one Postgres table. No queue, no lock service.

| File | Tracks | Written by |
|---|---|---|
| `buffer_uploaded.json` | scheduled posts — post ID, date, video URL per slug | `buffer_schedule.py` |
| `meta_posted.json` | which slugs have gone to Facebook/Instagram | `meta_post.py` |
| `uploaded.json` | slugs pushed to the TikTok inbox | `tiktok_upload.py` |
| `buffer_retry_queue.json` | failed posts awaiting a free slot | `daily_agent.py` |
| `.daily_image_count.json` | images generated today, against the daily cap | `generate_video.py` |
| `social-config.json` | channel identifiers and render settings | manual |
| `scheduled.json` | legacy pre-Buffer scheduling — no longer read | — |

In Postgres, `randandsense_posts` is the durable record: one row per post, carrying status, publish timestamp, video URL, the Facebook and Instagram post IDs, and whether the local file has been cleaned up. Videos themselves live in a public Supabase Storage bucket, which is what lets Buffer and Meta fetch them by URL.

---

## The commerce site

A separate Next.js 16 application in `src/app/`, deployed to randandcents.co.za. It sells budget-planner PDFs in ZAR — print-at-home, iPad, and OneNote formats.

| Route | Purpose |
|---|---|
| `/` | Homepage — featured planners, quiz CTA |
| `/products`, `/products/[slug]` | Catalogue and product detail |
| `/basket` | Cart and checkout |
| `/quiz` | Two-minute quiz recommending a planner |
| `/free` | Free 7-day planner in exchange for an email |
| `/api/checkout` | Stripe checkout session |
| `/api/download` | Signed, expiring download links |
| `/api/free-planner`, `/api/send-download` | Transactional email via Resend |

The channel is the top of this funnel: videos build the audience, the free planner captures emails, the paid planners convert.

---

## Design decisions

**Transcribe the generated audio rather than trusting the script.** Captions align to what was really said, and survive the 1.1× speed-up unchanged. Timing from the script would drift on every video.

**A style reference frame, not just a prompt.** Feeding a reference image plus a fixed character description keeps the channel visually coherent across dozens of videos, which prompt text alone does not achieve.

**Cache images by prompt hash.** Image generation is the only metered cost in the pipeline; identical prompts should never be paid for twice.

**Free TTS over commercial.** `edge-tts` costs nothing and provides a South African voice. At one video a day, paid TTS would be a recurring cost for a marginal quality gain.

**Flat files over a queue.** One machine, one video a day. A broker would be more moving parts to maintain than the problem justifies.

**Redundant distribution paths.** Buffer and the Meta API post the same content independently, so one platform's API breaking doesn't stop the channel.

**Scripts stay human.** Automating topic choice and copy is possible, but this content makes claims about people's money. Authorship is where the automation deliberately stops.

---

## Known limitations

- **Image generation is off** (`DAILY_IMAGE_LIMIT = 0`), so current builds reuse the reference image rather than generating per-scene visuals. Cost control, reversible by raising the limit.
- **Generative video is disabled** (`VEO_ENABLED = False`) — stills plus Ken Burns, not generated footage.
- **The Buffer token needs reissuing.** Buffer is what publishes to TikTok on schedule; with the stored token invalid, that leg is idle and the inbox fallback requires a human until it's replaced.
- **Single point of failure.** Everything runs on one Mac via launchd. If it sleeps, the channel stops.
- **No tests, no CI.** The pipeline is verified by watching the output video.
- **No content disclaimers.** Scripts name specific financial products and providers with no "not financial advice" notice attached. Given the FAIS Act, that's the most important gap here.
- **A stale `scheduled.json`** remains from the pre-Buffer scheduler and is no longer read by anything.
- **The TikTok OAuth redirect points at an unrelated domain** (`originstudio.co.za/callback`), left over from initial setup — it works, but it is confusing and should be moved.
