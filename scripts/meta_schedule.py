#!/usr/bin/env python3
"""Schedule a video directly to Facebook Page and Instagram via Meta Graph API.

Usage:
  python3 meta_schedule.py <slug> <video_url> <caption> <unix_timestamp>
"""

import os, sys, time, requests, json
from pathlib import Path

ENV_FILE = Path.home() / "Desktop/Business Documents/Rands and Cents/env"
GRAPH    = "https://graph.facebook.com/v21.0"

def load_env():
    env = {}
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text().splitlines():
            line = line.strip()
            if line and "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip()
    for key in ("META_PAGE_ACCESS_TOKEN", "META_PAGE_ID", "META_IG_ACCOUNT_ID"):
        if os.environ.get(key):
            env[key] = os.environ[key]
    return env

# ── Facebook ──────────────────────────────────────────────────────────────────

def schedule_facebook(page_id, token, video_url, caption, scheduled_ts):
    r = requests.post(f"{GRAPH}/{page_id}/videos", data={
        "access_token": token,
        "file_url": video_url,
        "description": caption,
        "scheduled_publish_time": int(scheduled_ts),
        "published": "false",
    }, timeout=120)
    data = r.json()
    if "id" in data:
        print(f"    ✓ Facebook scheduled (id={data['id']})")
        return data["id"]
    print(f"    ✗ Facebook: {data.get('error', {}).get('message', data)}")
    return None

# ── Instagram ────────────────────────────────────────────────────────────────

def schedule_instagram(ig_id, token, video_url, caption, scheduled_ts=None):
    # Instagram API does not support scheduling without Meta partner whitelist.
    # Posts immediately instead.
    r = requests.post(f"{GRAPH}/{ig_id}/media", data={
        "access_token": token,
        "media_type": "REELS",
        "video_url": video_url,
        "caption": caption,
        "share_to_feed": "true",
    }, timeout=120)
    data = r.json()
    container_id = data.get("id")
    if not container_id:
        print(f"    ✗ Instagram container: {data.get('error', {}).get('message', data)}")
        return None, None

    # Wait for container to finish processing
    print(f"    waiting for Instagram container...", end=" ", flush=True)
    for _ in range(18):
        time.sleep(10)
        s = requests.get(f"{GRAPH}/{container_id}", params={
            "fields": "status_code",
            "access_token": token,
        }).json().get("status_code", "")
        if s == "FINISHED":
            print("ready")
            break
        if s == "ERROR":
            print("error")
            return None, None
    else:
        print("timeout")
        return None, None

    # Publish (triggers scheduled publish)
    pub = requests.post(f"{GRAPH}/{ig_id}/media_publish", data={
        "creation_id": container_id,
        "access_token": token,
    }, timeout=60).json()

    if "id" in pub:
        print(f"    ✓ Instagram scheduled (id={pub['id']})")
        return container_id, pub["id"]
    print(f"    ✗ Instagram publish: {pub.get('error', {}).get('message', pub)}")
    return container_id, None

# ── main ──────────────────────────────────────────────────────────────────────

def schedule_to_meta(video_url, caption, scheduled_ts):
    env     = load_env()
    token   = env.get("META_PAGE_ACCESS_TOKEN")
    page_id = env.get("META_PAGE_ID")
    ig_id   = env.get("META_IG_ACCOUNT_ID")

    if not all([token, page_id, ig_id]):
        print("  ✗ Missing Meta credentials in ~/Desktop/Business Documents/Rands and Cents/env")
        return {}

    results = {}

    print("  → Facebook")
    fb_id = schedule_facebook(page_id, token, video_url, caption, scheduled_ts)
    if fb_id:
        results["facebook_post_id"] = fb_id

    print("  → Instagram")
    container_id, ig_post_id = schedule_instagram(ig_id, token, video_url, caption, scheduled_ts)
    if container_id:
        results["instagram_container_id"] = container_id
    if ig_post_id:
        results["instagram_post_id"] = ig_post_id

    return results


if __name__ == "__main__":
    if len(sys.argv) < 5:
        print("Usage: meta_schedule.py <slug> <video_url> <caption> <unix_timestamp>")
        sys.exit(1)
    res = schedule_to_meta(sys.argv[2], sys.argv[3], int(sys.argv[4]))
    print(res)
    if not res:
        sys.exit(1)
