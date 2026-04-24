#!/usr/bin/env python3
"""Schedule videos via Buffer API. Uploads to TikTok (and optionally IG/FB) as drafts or scheduled posts."""

import json, sys, time, requests
from datetime import datetime, timedelta, timezone
from pathlib import Path

BUFFER_TOKEN = "${BUFFER_TOKEN}"
HEADERS      = {"Authorization": f"Bearer {BUFFER_TOKEN}"}
BASE         = "https://api.buffer.com/v2"

VIDEOS_DIR   = Path.home() / "Desktop/videos"
SCRIPTS_DIR  = Path.home() / "randandsense/scripts/video-scripts"
LOG_FILE     = Path.home() / "randandsense/scripts/buffer_uploaded.json"

SAST         = timezone(timedelta(hours=2))
POST_HOUR    = 19  # 7PM SAST

# ── helpers ───────────────────────────────────────────────────────────────────

def load_log():
    return json.loads(LOG_FILE.read_text()) if LOG_FILE.exists() else {}

def save_log(data):
    LOG_FILE.write_text(json.dumps(data, indent=2))

def get_caption(name):
    f = SCRIPTS_DIR / f"{name}.json"
    if f.exists():
        return json.loads(f.read_text()).get("description", "")
    return ""

def get_profiles():
    r = requests.get(f"{BASE}/profiles", headers=HEADERS)
    r.raise_for_status()
    return r.json().get("data", [])

def upload_media(video_path):
    """Upload video to Buffer CDN, return media_id."""
    size = video_path.stat().st_size

    # 1. request upload URL
    r = requests.post(f"{BASE}/media/upload-url", headers=HEADERS, json={
        "name": video_path.name,
        "size": size,
        "mime_type": "video/mp4",
    })
    if r.status_code not in (200, 201):
        print(f"    ✗ upload URL failed: {r.status_code} {r.text[:200]}")
        return None

    data      = r.json().get("data", {})
    upload_url = data.get("upload_url")
    media_id   = data.get("id") or data.get("media_id")

    if not upload_url:
        print(f"    ✗ no upload_url in response: {r.text[:200]}")
        return None

    # 2. PUT video to CDN
    print(f"    uploading {size//1024//1024}MB...", end=" ", flush=True)
    with open(video_path, "rb") as f:
        r2 = requests.put(upload_url, data=f, headers={"Content-Type": "video/mp4"}, timeout=300)
    if r2.status_code not in (200, 201, 204):
        print(f"✗ PUT failed: {r2.status_code}")
        return None
    print("uploaded")
    return media_id

def schedule_post(profile_id, caption, media_id, scheduled_at):
    """Create a scheduled post on Buffer."""
    body = {
        "profile_id": profile_id,
        "text": caption,
        "scheduled_at": scheduled_at.isoformat(),
    }
    if media_id:
        body["media"] = {"id": media_id}

    r = requests.post(f"{BASE}/posts", headers=HEADERS, json=body)
    if r.status_code in (200, 201):
        post_id = r.json().get("data", {}).get("id", "?")
        return post_id
    print(f"    ✗ post failed: {r.status_code} {r.text[:300]}")
    return None

def build_schedule(videos, existing):
    """Assign 7PM SAST slots starting tomorrow, skipping used dates."""
    used   = set(v["date"] for v in existing.values())
    today  = datetime.now(SAST).date()
    result = {}
    day    = 1
    for name in videos:
        while True:
            candidate = today + timedelta(days=day)
            day += 1
            if str(candidate) not in used:
                used.add(str(candidate))
                result[name] = datetime(candidate.year, candidate.month, candidate.day, POST_HOUR, 0, tzinfo=SAST)
                break
    return result

# ── main ──────────────────────────────────────────────────────────────────────

def main():
    log = load_log()

    # get profiles
    print("Fetching Buffer profiles...")
    profiles = get_profiles()
    if not profiles:
        print("✗ No profiles found. Make sure TikTok is connected in Buffer.")
        sys.exit(1)

    print("Connected profiles:")
    for p in profiles:
        print(f"  [{p['id']}] {p.get('service','?')} — {p.get('username') or p.get('name','?')}")

    # find TikTok profile
    tiktok = [p for p in profiles if p.get("service","").lower() == "tiktok"]
    if not tiktok:
        print("\n✗ No TikTok profile connected in Buffer.")
        print("Connect your TikTok account at buffer.com then re-run.")
        sys.exit(1)

    profile_id = tiktok[0]["id"]
    print(f"\nUsing TikTok profile: {tiktok[0].get('username','?')} ({profile_id})\n")

    # determine which videos to schedule
    all_videos  = sorted(f.stem for f in VIDEOS_DIR.glob("*.mp4"))
    unscheduled = [v for v in all_videos if v not in log]

    if not unscheduled:
        print("✓ All videos already scheduled.")
        return

    print(f"{len(unscheduled)} videos to schedule:")
    for v in unscheduled:
        print(f"  {v}")

    schedule = build_schedule(unscheduled, log)
    print()

    for name, sched_dt in schedule.items():
        video_path = VIDEOS_DIR / f"{name}.mp4"
        caption    = get_caption(name)
        print(f"[{name}] → {sched_dt.strftime('%d %b %Y %H:%M')} SAST")

        media_id = upload_media(video_path)

        post_id = schedule_post(profile_id, caption, media_id, sched_dt)
        if post_id:
            log[name] = {"post_id": post_id, "date": str(sched_dt.date()), "scheduled_at": sched_dt.isoformat()}
            save_log(log)
            print(f"    ✓ scheduled (post_id={post_id})")
        else:
            print(f"    ✗ failed — skipping")
        time.sleep(1)

    print(f"\n✓ Done!")

if __name__ == "__main__":
    main()
