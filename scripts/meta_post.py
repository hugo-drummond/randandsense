#!/usr/bin/env python3
"""Post videos directly to Facebook Page and Instagram via Meta Graph API.
Called from auto_pipeline.py alongside Buffer as a redundant posting layer.

Usage:
  python3 meta_post.py <video_url> <caption> <scheduled_unix_timestamp>
  python3 meta_post.py <video_url> <caption>   # posts immediately
"""

import os, sys, time, requests
from pathlib import Path

ENV_FILE = Path.home() / "Desktop/Business Documents/Rands and Cents/env"
GRAPH    = "https://graph.facebook.com/v21.0"

# ── load env ──────────────────────────────────────────────────────────────────

def load_env():
    env = {}
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text().splitlines():
            line = line.strip()
            if line and "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip()
    # env vars override file
    for key in ("META_PAGE_ACCESS_TOKEN", "META_PAGE_ID", "META_IG_ACCOUNT_ID"):
        if os.environ.get(key):
            env[key] = os.environ[key]
    return env

# ── Facebook ──────────────────────────────────────────────────────────────────

def post_facebook(page_id, token, video_url, caption, scheduled_at=None):
    """Post video to Facebook Page. Returns post ID or None."""
    params = {
        "access_token": token,
        "file_url": video_url,
        "description": caption,
    }
    if scheduled_at:
        params["scheduled_publish_time"] = int(scheduled_at)
        params["published"] = "false"
    else:
        params["published"] = "true"

    r = requests.post(f"{GRAPH}/{page_id}/videos", data=params, timeout=120)
    data = r.json()
    if "id" in data:
        print(f"  ✓ Facebook posted (id={data['id']})")
        return data["id"]
    print(f"  ✗ Facebook failed: {data.get('error', {}).get('message', data)}")
    return None

# ── Instagram ────────────────────────────────────────────────────────────────

def post_instagram(ig_id, token, video_url, caption, scheduled_at=None):
    """Post Reel to Instagram. Returns media ID or None."""
    # Step 1: create container
    params = {
        "access_token": token,
        "media_type": "REELS",
        "video_url": video_url,
        "caption": caption,
        "share_to_feed": "true",
    }
    r = requests.post(f"{GRAPH}/{ig_id}/media", data=params, timeout=120)
    data = r.json()
    container_id = data.get("id")
    if not container_id:
        print(f"  ✗ Instagram container failed: {data.get('error', {}).get('message', data)}")
        return None

    # Step 2: wait for container to be ready
    print(f"  waiting for Instagram container {container_id}...", end=" ", flush=True)
    for _ in range(12):
        time.sleep(10)
        status_r = requests.get(
            f"{GRAPH}/{container_id}",
            params={"fields": "status_code", "access_token": token},
        )
        status = status_r.json().get("status_code", "")
        if status == "FINISHED":
            print("ready")
            break
        if status == "ERROR":
            print(f"error")
            print(f"  ✗ Instagram container error")
            return None
    else:
        print("timeout")
        return None

    # Step 3: publish
    pub_r = requests.post(
        f"{GRAPH}/{ig_id}/media_publish",
        data={"creation_id": container_id, "access_token": token},
        timeout=60,
    )
    pub_data = pub_r.json()
    if "id" in pub_data:
        print(f"  ✓ Instagram posted (id={pub_data['id']})")
        return pub_data["id"]
    print(f"  ✗ Instagram publish failed: {pub_data.get('error', {}).get('message', pub_data)}")
    return None

# ── main ──────────────────────────────────────────────────────────────────────

def post_to_meta(video_url, caption, scheduled_at=None):
    """Post to both Facebook and Instagram. Returns dict of results."""
    env = load_env()
    token   = env.get("META_PAGE_ACCESS_TOKEN")
    page_id = env.get("META_PAGE_ID")
    ig_id   = env.get("META_IG_ACCOUNT_ID")

    if not all([token, page_id, ig_id]):
        print("  ✗ Missing Meta credentials in ~/Desktop/Business Documents/Rands and Cents/env")
        return {}

    results = {}
    print("  → Facebook", end=" ", flush=True)
    fb_id = post_facebook(page_id, token, video_url, caption, scheduled_at)
    if fb_id:
        results["facebook"] = fb_id

    print("  → Instagram")
    ig_id_result = post_instagram(ig_id, token, video_url, caption, scheduled_at)
    if ig_id_result:
        results["instagram"] = ig_id_result

    return results


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: meta_post.py <video_url> <caption> [scheduled_unix_ts]")
        sys.exit(1)
    url     = sys.argv[1]
    caption = sys.argv[2]
    sched   = int(sys.argv[3]) if len(sys.argv) > 3 else None
    results = post_to_meta(url, caption, sched)
    if not results:
        sys.exit(1)
