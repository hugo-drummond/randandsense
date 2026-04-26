#!/usr/bin/env python3
"""
Auto pipeline: generates scripts → builds videos → schedules via Buffer.
Run once to kick off; loops forever checking every 6 hours.
  python3 auto_pipeline.py
"""

import json, os, re, subprocess, sys, time, requests
from datetime import datetime, timedelta, timezone
from pathlib import Path

# ── paths & config ─────────────────────────────────────────────────────────────
SCRIPTS_DIR   = Path(__file__).parent / "video-scripts"
VIDEOS_DIR    = Path.home() / "Desktop/videos"
LOG_FILE      = Path(__file__).parent / "buffer_uploaded.json"
PIPELINE_LOG  = Path(__file__).parent / "pipeline_log.json"

API_KEY       = "${GEMINI_API_KEY}"
GEMINI_URL    = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-05-20:generateContent?key={API_KEY}"

GENERATE_SCRIPT = Path(__file__).parent / "generate_video.py"
SCHEDULE_SCRIPT = Path(__file__).parent / "buffer_schedule.py"
META_SCRIPT     = Path(__file__).parent / "meta_post.py"

MIN_UNBUILT   = 5    # generate new topics when fewer than this many unbuilt scripts remain
BUILD_PARALLEL = 4   # max simultaneous video builds
LOOP_SLEEP    = 6 * 3600  # check every 6 hours

SAST = timezone(timedelta(hours=2))

# ── helpers ─────────────────────────────────────────────────────────────────────

def load_json(path, default):
    return json.loads(path.read_text()) if path.exists() else default

def save_json(path, data):
    path.write_text(json.dumps(data, indent=2))

def log(msg):
    ts = datetime.now(SAST).strftime("%d %b %H:%M")
    print(f"[{ts}] {msg}", flush=True)

def existing_topics():
    return {f.stem for f in SCRIPTS_DIR.glob("*.json")}

def built_videos():
    return {f.stem for f in VIDEOS_DIR.glob("*.mp4")}

def scheduled_videos():
    return set(load_json(LOG_FILE, {}).keys())

# ── script generation ────────────────────────────────────────────────────────────

PROMPT_TEMPLATE = """You are a South African personal finance content creator.
Generate {n} NEW video scripts for TikTok on SA personal finance topics.
Topics must be DIFFERENT from these already used: {used}.

Each script must:
- Open with "Did you know, ..."
- Be 10-12 lines (sentences), punchy and specific to South Africa (rands, local brands, SASSA, load shedding costs, etc.)
- Have NO call-to-action, NO "link in bio", NO product plugs
- Use real numbers (rand amounts, percentages) where possible

Return ONLY a valid JSON object with this exact structure (no markdown, no explanation):
{{
  "slug-name": {{
    "title": "Short title",
    "script": [["s01","First line."],["s02","Second line."],...],
    "scenes": [["s01","Visual description for image gen. NO TEXT IN IMAGE.","CAPTION TEXT","zoom_in"],["s02","...","...","pan_up"],...],
    "description": "caption with hashtags #money #southafrica #finance #rands #moneytok"
  }},
  ...
}}

Slug names: lowercase, hyphens only, descriptive (e.g. "taxi-fare-trap", "srd-grant-facts").
Scene motion: alternate between zoom_in, pan_up, pan_down, zoom_out.
"""

def generate_new_scripts(n=10):
    used = existing_topics()
    log(f"Generating {n} new scripts (avoiding {len(used)} existing topics)...")

    prompt = PROMPT_TEMPLATE.format(n=n, used=", ".join(sorted(used)))
    r = requests.post(GEMINI_URL, json={
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.9, "maxOutputTokens": 8192},
    }, timeout=120)

    if r.status_code != 200:
        log(f"✗ Gemini error {r.status_code}: {r.text[:200]}")
        return 0

    text = r.json()["candidates"][0]["content"]["parts"][0]["text"]

    # strip markdown fences if present
    text = re.sub(r"^```(?:json)?\s*", "", text.strip())
    text = re.sub(r"\s*```$", "", text.strip())

    try:
        scripts = json.loads(text)
    except json.JSONDecodeError as e:
        log(f"✗ JSON parse error: {e}")
        log(f"  Raw: {text[:500]}")
        return 0

    saved = 0
    for slug, data in scripts.items():
        out = SCRIPTS_DIR / f"{slug}.json"
        if out.exists():
            log(f"  skip {slug} (already exists)")
            continue
        out.write_text(json.dumps(data, indent=2))
        log(f"  ✓ {slug}")
        saved += 1

    log(f"Generated {saved} new scripts")
    return saved

# ── video building ───────────────────────────────────────────────────────────────

def build_videos(slugs):
    """Build videos for given script slugs in parallel batches."""
    if not slugs:
        return
    log(f"Building {len(slugs)} videos in batches of {BUILD_PARALLEL}...")

    for i in range(0, len(slugs), BUILD_PARALLEL):
        batch = slugs[i:i + BUILD_PARALLEL]
        procs = []
        for slug in batch:
            script = SCRIPTS_DIR / f"{slug}.json"
            out    = VIDEOS_DIR / f"{slug}.mp4"
            log(f"  starting build: {slug}")
            p = subprocess.Popen(
                [sys.executable, str(GENERATE_SCRIPT), str(script), str(out)],
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            )
            procs.append((slug, p))

        for slug, p in procs:
            stdout, _ = p.communicate(timeout=600)
            if p.returncode == 0:
                log(f"  ✓ built {slug}")
            else:
                log(f"  ✗ failed {slug}")
                log(f"    {stdout.decode()[-300:]}")

        if i + BUILD_PARALLEL < len(slugs):
            log("  waiting 45s before next batch...")
            time.sleep(45)

# ── scheduling ───────────────────────────────────────────────────────────────────

def run_scheduler():
    log("Running Buffer scheduler...")
    r = subprocess.run([sys.executable, str(SCHEDULE_SCRIPT)],
                       capture_output=True, text=True, timeout=300)
    for line in r.stdout.splitlines():
        log(f"  {line}")
    if r.returncode != 0:
        log(f"  ✗ scheduler error: {r.stderr[:200]}")

def run_meta_poster():
    """Post any built+scheduled videos to Meta that haven't been posted yet."""
    meta_log_file = Path(__file__).parent / "meta_posted.json"
    meta_log = json.loads(meta_log_file.read_text()) if meta_log_file.exists() else {}

    buf_log_file = Path(__file__).parent / "buffer_uploaded.json"
    buf_log = json.loads(buf_log_file.read_text()) if buf_log_file.exists() else {}

    # post to Meta for any video that's in Buffer log but not yet in Meta log
    pending = [name for name, data in buf_log.items()
               if name not in meta_log and data.get("video_url")]

    if not pending:
        log("Meta: nothing new to post")
        return

    log(f"Meta: posting {len(pending)} video(s)...")
    for name in pending:
        video_url = buf_log[name]["video_url"]
        caption   = ""
        script_f  = SCRIPTS_DIR / f"{name}.json"
        if script_f.exists():
            caption = json.loads(script_f.read_text()).get("description", "")

        log(f"  [{name}]")
        r = subprocess.run(
            [sys.executable, str(META_SCRIPT), video_url, caption],
            capture_output=True, text=True, timeout=300,
        )
        for line in r.stdout.splitlines():
            log(f"    {line}")

        if r.returncode == 0:
            meta_log[name] = {"posted": True, "video_url": video_url}
            meta_log_file.write_text(json.dumps(meta_log, indent=2))
        else:
            log(f"    ✗ Meta post failed: {r.stderr[:200]}")

# ── main loop ────────────────────────────────────────────────────────────────────

def run_once():
    topics   = existing_topics()
    built    = built_videos()
    scheduled = scheduled_videos()

    unbuilt    = [t for t in topics if t not in built]
    unscheduled = [t for t in built  if t not in scheduled]

    log(f"Status: {len(topics)} scripts, {len(built)} videos, {len(scheduled)} scheduled")
    log(f"  → {len(unbuilt)} to build, {len(unscheduled)} to schedule")

    # generate more scripts if running low
    if len(unbuilt) < MIN_UNBUILT:
        generate_new_scripts(n=10)
        topics  = existing_topics()
        unbuilt = [t for t in topics if t not in built]

    # build pending videos
    if unbuilt:
        build_videos(unbuilt)

    # schedule via Buffer + post directly to Meta
    run_scheduler()
    run_meta_poster()

def main():
    VIDEOS_DIR.mkdir(parents=True, exist_ok=True)
    SCRIPTS_DIR.mkdir(parents=True, exist_ok=True)

    log("=== Auto pipeline started ===")
    while True:
        try:
            run_once()
        except Exception as e:
            log(f"✗ Error in run_once: {e}")
        log(f"Sleeping {LOOP_SLEEP//3600}h...")
        time.sleep(LOOP_SLEEP)

if __name__ == "__main__":
    main()
