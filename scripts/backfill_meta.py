#!/usr/bin/env python3
"""One-shot: schedule the existing 10 Buffer posts on Facebook and Instagram directly.
Also seeds the Supabase posts table.
"""

import json, sys, time, requests
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from meta_schedule import schedule_to_meta, load_env
from _env import get

SCRIPTS_DIR  = Path(__file__).parent
BUF_LOG      = SCRIPTS_DIR / "buffer_uploaded.json"
SCRIPTS_DATA = SCRIPTS_DIR / "video-scripts"
SUPABASE_URL = "https://smjyhevejwsprlzqhnvn.supabase.co"
ANON_KEY     = get("SUPABASE_ANON_KEY")
SAST         = timezone(timedelta(hours=2))

def get_caption(slug):
    f = SCRIPTS_DATA / f"{slug}.json"
    return json.loads(f.read_text()).get("description", "") if f.exists() else ""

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

def main():
    buf_log  = json.loads(BUF_LOG.read_text())
    today    = datetime.now(SAST).date()

    # Only process future/today posts (skip already-passed dates)
    pending = {
        slug: v for slug, v in buf_log.items()
        if v.get("date") and v.get("date") >= str(today)
    }

    print(f"Scheduling {len(pending)} posts on Meta...")
    for slug, v in sorted(pending.items(), key=lambda x: x[1]["date"]):
        sched_dt = datetime.fromisoformat(v["scheduled_at"])
        sched_ts = int(sched_dt.timestamp())
        caption  = get_caption(slug)
        video_url = v["video_url"]

        print(f"\n[{slug}] {v['date']} 19:00 SAST")
        meta_ids = schedule_to_meta(video_url, caption, sched_ts)

        row = {
            "slug":            slug,
            "scheduled_date":  v["date"],
            "scheduled_at":    sched_dt.isoformat(),
            "video_url":       video_url,
            "tiktok_post_id":  v.get("post_ids", {}).get("tiktok") or v.get("post_id"),
            "facebook_post_id":    meta_ids.get("facebook_post_id"),
            "instagram_container_id": meta_ids.get("instagram_container_id"),
            "instagram_post_id":   meta_ids.get("instagram_post_id"),
            "status": "scheduled",
        }
        ok = sb_upsert(row)
        print(f"  Supabase: {'✓' if ok else '✗'}")
        time.sleep(3)

    print("\nDone.")

if __name__ == "__main__":
    main()
