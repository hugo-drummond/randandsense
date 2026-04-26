#!/usr/bin/env python3
"""Daily 8PM agent for Rands and Sense.

Runs after the 7PM post goes live. Each run:
  1. Marks yesterday/today's published post in Supabase
  2. Deletes its local video file
  3. Schedules a new replacement post on Buffer (TikTok) + Meta (FB/IG)
"""

import json, os, sys, subprocess, time, requests
from datetime import datetime, timedelta, timezone, date
from pathlib import Path

# ── paths ──────────────────────────────────────────────────────────────────────
SCRIPTS_DIR   = Path(__file__).parent
VIDEOS_DIR    = Path.home() / "Desktop/videos"
SCRIPTS_DATA  = SCRIPTS_DIR / "video-scripts"
BUF_LOG       = SCRIPTS_DIR / "buffer_uploaded.json"
ENV_FILE      = Path.home() / "Desktop/Business Documents/Rands and Cents/env"

SAST          = timezone(timedelta(hours=2))
POST_HOUR     = 19
BUFFER_LIMIT  = 10

# ── Supabase ──────────────────────────────────────────────────────────────────
SUPABASE_URL  = "https://smjyhevejwsprlzqhnvn.supabase.co"
ANON_KEY      = "${SUPABASE_ANON_KEY}"

def sb_upsert(row):
    r = requests.post(
        f"{SUPABASE_URL}/rest/v1/randandsense_posts",
        headers={
            "Authorization": f"Bearer {ANON_KEY}",
            "apikey": ANON_KEY,
                
            "Content-Type": "application/json",
            "Prefer": "resolution=merge-duplicates",
        },
        json=row,
        timeout=30,
    )
    return r.status_code in (200, 201)

def sb_mark_published(slug, published_at):
    r = requests.patch(
        f"{SUPABASE_URL}/rest/v1/randandsense_posts",
        params={"slug": f"eq.{slug}"},
        headers={
            "Authorization": f"Bearer {ANON_KEY}",
            "apikey": ANON_KEY,
                
            "Content-Type": "application/json",
        },
        json={"status": "published", "published_at": published_at.isoformat()},
        timeout=30,
    )
    return r.status_code in (200, 204)

# ── helpers ───────────────────────────────────────────────────────────────────

def load_json(path, default):
    return json.loads(path.read_text()) if path.exists() else default

def save_json(path, data):
    path.write_text(json.dumps(data, indent=2))

def load_env():
    env = {}
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text().splitlines():
            line = line.strip()
            if line and "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip()
    return env

def get_caption(slug):
    f = SCRIPTS_DATA / f"{slug}.json"
    return json.loads(f.read_text()).get("description", "") if f.exists() else ""

def log(msg):
    ts = datetime.now(SAST).strftime("%d %b %H:%M")
    print(f"[{ts}] {msg}", flush=True)

# ── step 1: mark published post ───────────────────────────────────────────────

def mark_published():
    buf_log = load_json(BUF_LOG, {})
    today   = datetime.now(SAST).date()
    # The 7PM post is for today's date
    published = [slug for slug, v in buf_log.items()
                 if v.get("date") == str(today)]

    if not published:
        log("No post scheduled for today — nothing to mark published")
        return []

    marked = []
    for slug in published:
        published_at = datetime.now(SAST).replace(hour=19, minute=0, second=0, microsecond=0)
        ok = sb_mark_published(slug, published_at)
        if ok:
            log(f"✓ Marked {slug} as published in Supabase")
            marked.append(slug)
        else:
            log(f"✗ Failed to mark {slug} in Supabase")

    return marked

# ── step 2: delete local files ────────────────────────────────────────────────

def delete_local_files(slugs):
    for slug in slugs:
        mp4 = VIDEOS_DIR / f"{slug}.mp4"
        if mp4.exists():
            mp4.unlink()
            log(f"✓ Deleted {mp4.name}")
        else:
            log(f"  {slug}.mp4 not found locally (already gone)")

        # Update Supabase local_file_deleted flag
        requests.patch(
            f"{SUPABASE_URL}/rest/v1/randandsense_posts",
            params={"slug": f"eq.{slug}"},
            headers={
                "Authorization": f"Bearer {ANON_KEY}",
                "apikey": ANON_KEY,
                
                "Content-Type": "application/json",
            },
            json={"local_file_deleted": True},
            timeout=10,
        )

# ── step 3: schedule replacement post ────────────────────────────────────────

def get_buffer_queue_count():
    from buffer_schedule import get_queue_count, BUFFER_ORG, TIKTOK_CH
    return get_queue_count(TIKTOK_CH) or 0

def next_available_date(buf_log):
    used  = {v["date"] for v in buf_log.values()}
    today = datetime.now(SAST).date()
    day   = 1
    while True:
        candidate = today + timedelta(days=day)
        if str(candidate) not in used:
            return candidate
        day += 1

def upload_to_supabase(video_path):
    dest = f"rands/{video_path.name}"
    url  = f"{SUPABASE_URL}/storage/v1/object/clips/{dest}"
    with open(video_path, "rb") as f:
        r = requests.post(url, headers={
            "Authorization": f"Bearer {ANON_KEY}",
            "Content-Type": "video/mp4",
        }, data=f, timeout=300)
    if r.status_code in (200, 201):
        return f"{SUPABASE_URL}/storage/v1/object/public/clips/{dest}"
    if r.status_code == 400 and "already exists" in r.text:
        return f"{SUPABASE_URL}/storage/v1/object/public/clips/{dest}"
    log(f"✗ Supabase upload failed: {r.status_code}")
    return None

def schedule_replacement():
    buf_log     = load_json(BUF_LOG, {})
    scheduled   = set(buf_log.keys())
    all_built   = {f.stem for f in VIDEOS_DIR.glob("*.mp4")}
    unscheduled = [s for s in all_built if s not in scheduled]

    if not unscheduled:
        log("No unscheduled videos available for replacement")
        return

    slug       = sorted(unscheduled)[0]
    video_path = VIDEOS_DIR / f"{slug}.mp4"
    caption    = get_caption(slug)
    sched_date = next_available_date(buf_log)
    sched_dt   = datetime(sched_date.year, sched_date.month, sched_date.day,
                          POST_HOUR, 0, tzinfo=SAST)
    sched_ts   = int(sched_dt.timestamp())

    log(f"Scheduling replacement: {slug} → {sched_dt.strftime('%d %b %Y %H:%M')} SAST")

    # upload video
    video_url = upload_to_supabase(video_path)
    if not video_url:
        log("✗ Upload failed, aborting replacement scheduling")
        return

    results = {"slug": slug, "scheduled_date": str(sched_date),
               "scheduled_at": sched_dt.isoformat(), "video_url": video_url,
               "status": "scheduled"}

    # Buffer (TikTok)
    log("  Scheduling on Buffer (TikTok)...")
    r = subprocess.run([sys.executable, str(SCRIPTS_DIR / "buffer_schedule.py")],
                       capture_output=True, text=True, timeout=300)
    for line in r.stdout.splitlines():
        log(f"    {line}")

    # Update buf_log with tiktok post id if buffer_schedule wrote it
    buf_log2 = load_json(BUF_LOG, {})
    if slug in buf_log2:
        results["tiktok_post_id"] = buf_log2[slug].get("post_ids", {}).get("tiktok")

    # Meta (Facebook + Instagram)
    log("  Scheduling on Meta (Facebook + Instagram)...")
    meta_result = subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / "meta_schedule.py"),
         slug, video_url, caption, str(sched_ts)],
        capture_output=True, text=True, timeout=300,
    )
    for line in meta_result.stdout.splitlines():
        log(f"    {line}")

    # Parse meta results from last line (the dict print)
    try:
        meta_ids = json.loads(meta_result.stdout.strip().splitlines()[-1].replace("'", '"'))
        results.update(meta_ids)
    except Exception:
        pass

    # Save to Supabase
    ok = sb_upsert(results)
    log(f"{'✓' if ok else '✗'} Supabase record {'saved' if ok else 'failed'} for {slug}")

# ── main ──────────────────────────────────────────────────────────────────────

def main():
    log("=== Daily agent running ===")

    log("Step 1: Marking today's post as published...")
    published = mark_published()

    if published:
        log("Step 2: Deleting local files...")
        delete_local_files(published)

    log("Step 3: Scheduling replacement post...")
    schedule_replacement()

    log("=== Done ===")

if __name__ == "__main__":
    main()
