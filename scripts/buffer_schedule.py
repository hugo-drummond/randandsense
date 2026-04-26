#!/usr/bin/env python3
"""Schedule Rands and Sense videos via Buffer GraphQL API.
Uploads each video to Supabase Storage (clips/rands/), then creates a
scheduled post on the TikTok channel at 7PM SAST, one per day.
"""

import json, sys, time, requests
from datetime import datetime, timedelta, timezone
from pathlib import Path

# ── config ─────────────────────────────────────────────────────────────────────

BUFFER_TOKEN  = "${BUFFER_TOKEN}"
TIKTOK_CH     = "69eb7422031bfa423c3b762e"
GQL           = "https://api.buffer.com/graphql"
BUF_HEADERS   = {"Authorization": f"Bearer {BUFFER_TOKEN}", "Content-Type": "application/json"}

SUPABASE_URL  = "https://smjyhevejwsprlzqhnvn.supabase.co"
ANON_KEY      = "${SUPABASE_ANON_KEY}"
BUCKET        = "clips"
FOLDER        = "rands"

VIDEOS_DIR    = Path.home() / "Desktop/videos"
SCRIPTS_DIR   = Path.home() / "randandsense/scripts/video-scripts"
LOG_FILE      = Path.home() / "randandsense/scripts/buffer_uploaded.json"

SAST          = timezone(timedelta(hours=2))
POST_HOUR     = 19

# ── helpers ─────────────────────────────────────────────────────────────────────

def load_log():
    return json.loads(LOG_FILE.read_text()) if LOG_FILE.exists() else {}

def save_log(data):
    LOG_FILE.write_text(json.dumps(data, indent=2))

def get_caption(name):
    f = SCRIPTS_DIR / f"{name}.json"
    if f.exists():
        return json.loads(f.read_text()).get("description", "")
    return ""

def upload_to_supabase(video_path):
    """Upload video to Supabase Storage, return public URL."""
    dest = f"{FOLDER}/{video_path.name}"
    url  = f"{SUPABASE_URL}/storage/v1/object/{BUCKET}/{dest}"
    print(f"    uploading {video_path.stat().st_size // 1024 // 1024}MB to Supabase...", end=" ", flush=True)
    with open(video_path, "rb") as f:
        r = requests.post(
            url,
            headers={"Authorization": f"Bearer {ANON_KEY}", "Content-Type": "video/mp4"},
            data=f,
            timeout=300,
        )
    if r.status_code in (200, 201):
        print("uploaded")
        return f"{SUPABASE_URL}/storage/v1/object/public/{BUCKET}/{dest}"
    # already exists — just return the URL
    if r.status_code == 400 and "already exists" in r.text:
        print("already uploaded")
        return f"{SUPABASE_URL}/storage/v1/object/public/{BUCKET}/{dest}"
    print(f"✗ {r.status_code} {r.text[:200]}")
    return None

BUFFER_LIMIT = 10
BUFFER_ORG   = "69eb732798da3108b8960d11"

def get_buffer_queue_count():
    """Return number of posts currently in Buffer scheduled queue, or None on error."""
    query = """
    query {
      posts(input: {
        organizationId: "%s",
        filter: { channelIds: ["%s"], status: [scheduled] }
      }) { edges { node { id } } }
    }
    """ % (BUFFER_ORG, TIKTOK_CH)
    r = requests.post(GQL, headers=BUF_HEADERS, json={"query": query})
    if r.status_code != 200:
        return None
    edges = r.json().get("data", {}).get("posts", {}).get("edges", [])
    return len(edges)

CREATE_POST = """
mutation CreatePost($input: CreatePostInput!) {
  createPost(input: $input) {
    ... on PostActionSuccess { post { id dueAt } }
    ... on InvalidInputError  { message }
    ... on UnauthorizedError  { message }
    ... on LimitReachedError  { message }
    ... on RestProxyError     { message }
    ... on UnexpectedError    { message }
  }
}
"""

def schedule_buffer_post(video_url, caption, scheduled_at):
    variables = {
        "input": {
            "channelId": TIKTOK_CH,
            "text": caption,
            "schedulingType": "automatic",
            "dueAt": scheduled_at.isoformat(),
            "mode": "customScheduled",
            "assets": {"videos": [{"url": video_url}]},
        }
    }
    r = requests.post(GQL, headers=BUF_HEADERS, json={"query": CREATE_POST, "variables": variables})
    if r.status_code != 200:
        print(f"    ✗ GQL error {r.status_code}: {r.text[:300]}")
        return None
    result = r.json().get("data", {}).get("createPost", {})
    post = result.get("post")
    if post:
        return post.get("id")
    print(f"    ✗ {result.get('message', result)}")
    return None

def build_schedule(videos, existing):
    used   = {v["date"] for v in existing.values()}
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

# ── main ────────────────────────────────────────────────────────────────────────

def main():
    log         = load_log()
    all_videos  = sorted(f.stem for f in VIDEOS_DIR.glob("*.mp4"))
    unscheduled = [v for v in all_videos if v not in log]

    if not unscheduled:
        print("✓ All videos already scheduled.")
        return

    queue_count = get_buffer_queue_count()
    if queue_count is None:
        print("⚠ Could not fetch Buffer queue count, proceeding anyway...")
        slots_free = BUFFER_LIMIT
    else:
        slots_free = BUFFER_LIMIT - queue_count
        print(f"Buffer queue: {queue_count}/{BUFFER_LIMIT} ({slots_free} slot{'s' if slots_free != 1 else ''} free)")

    if slots_free <= 0:
        print("✗ Buffer queue full — will retry next run.")
        return

    to_schedule = unscheduled[:slots_free]
    print(f"{len(unscheduled)} unscheduled, scheduling {len(to_schedule)} now:")
    for v in to_schedule:
        print(f"  {v}")
    print()

    schedule = build_schedule(to_schedule, log)

    for name, sched_dt in schedule.items():
        video_path = VIDEOS_DIR / f"{name}.mp4"
        caption    = get_caption(name)
        print(f"[{name}] → {sched_dt.strftime('%d %b %Y %H:%M')} SAST")

        video_url = upload_to_supabase(video_path)
        if not video_url:
            print("    ✗ upload failed, skipping")
            continue

        post_id = schedule_buffer_post(video_url, caption, sched_dt)
        if post_id:
            log[name] = {
                "post_id": post_id,
                "date": str(sched_dt.date()),
                "scheduled_at": sched_dt.isoformat(),
                "video_url": video_url,
            }
            save_log(log)
            print(f"    ✓ scheduled (id={post_id})")
        else:
            print(f"    ✗ Buffer post failed")
        time.sleep(2)

    print("\n✓ Done!")

if __name__ == "__main__":
    main()
