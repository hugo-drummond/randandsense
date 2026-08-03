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
from _env import get

# ── paths ──────────────────────────────────────────────────────────────────────
SCRIPTS_DIR   = Path(__file__).parent
VIDEOS_DIR    = Path.home() / "Desktop/videos"
SCRIPTS_DATA  = SCRIPTS_DIR / "video-scripts"
BUF_LOG       = SCRIPTS_DIR / "buffer_uploaded.json"
RETRY_QUEUE   = SCRIPTS_DIR / "buffer_retry_queue.json"
ENV_FILE      = Path.home() / "Desktop/Business Documents/Rands and Cents/env"

SAST          = timezone(timedelta(hours=2))
POST_HOUR     = 19
BUFFER_LIMIT  = 10

# ── Buffer API ─────────────────────────────────────────────────────────────────
BUFFER_TOKEN  = get("BUFFER_TOKEN")
BUFFER_ORG    = "69eb732798da3108b8960d11"
GQL           = "https://api.buffer.com/graphql"
BUF_HEADERS   = {"Authorization": f"Bearer {BUFFER_TOKEN}", "Content-Type": "application/json"}

# ── Supabase ──────────────────────────────────────────────────────────────────
SUPABASE_URL  = "https://smjyhevejwsprlzqhnvn.supabase.co"
ANON_KEY      = get("SUPABASE_ANON_KEY")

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

# ── step 0: detect and retry failed Buffer posts ──────────────────────────────

CREATE_POST_MUTATION = """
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

DELETE_POST_MUTATION = """
mutation DeletePost($input: DeletePostInput!) {
  deletePost(input: $input) {
    ... on PostActionSuccess { post { id } }
    ... on InvalidInputError  { message }
    ... on UnauthorizedError  { message }
    ... on UnexpectedError    { message }
  }
}
"""

def get_failed_buffer_posts():
    query = """
    query {
      posts(input: {
        organizationId: "%s",
        filter: { status: [error] }
      }) { edges { node { id channelId dueAt text } } }
    }
    """ % BUFFER_ORG
    r = requests.post(GQL, headers=BUF_HEADERS, json={"query": query}, timeout=30)
    if r.status_code != 200:
        log(f"✗ Buffer status query failed: {r.status_code}")
        return []
    edges = r.json().get("data", {}).get("posts", {}).get("edges", [])
    return [e["node"] for e in edges]

def get_buffer_queue_slots():
    """Return free slots across all channels (min across all channels)."""
    query = """
    query {
      posts(input: {
        organizationId: "%s",
        filter: { status: [scheduled] }
      }) { edges { node { channelId } } }
    }
    """ % BUFFER_ORG
    r = requests.post(GQL, headers=BUF_HEADERS, json={"query": query}, timeout=30)
    if r.status_code != 200:
        return 0
    edges = r.json().get("data", {}).get("posts", {}).get("edges", [])
    counts = {}
    for e in edges:
        cid = e["node"]["channelId"]
        counts[cid] = counts.get(cid, 0) + 1
    if not counts:
        return BUFFER_LIMIT
    return BUFFER_LIMIT - max(counts.values())

def delete_buffer_post(post_id):
    r = requests.post(GQL, headers=BUF_HEADERS, json={
        "query": DELETE_POST_MUTATION,
        "variables": {"input": {"postId": post_id}},
    }, timeout=30)
    if r.status_code != 200:
        return False
    result = r.json().get("data", {}).get("deletePost", {})
    return "post" in result

def create_buffer_post(channel_id, video_url, caption, sched_dt):
    variables = {
        "input": {
            "channelId": channel_id,
            "text": caption,
            "schedulingType": "automatic",
            "dueAt": sched_dt.isoformat(),
            "mode": "customScheduled",
            "assets": {"videos": [{"url": video_url}]},
        }
    }
    r = requests.post(GQL, headers=BUF_HEADERS, json={
        "query": CREATE_POST_MUTATION, "variables": variables,
    }, timeout=30)
    if r.status_code != 200:
        return None, f"HTTP {r.status_code}"
    result = r.json().get("data", {}).get("createPost", {})
    post = result.get("post")
    if post:
        return post.get("id"), None
    return None, result.get("message", str(result))

def next_free_date():
    """First date not already in buf_log."""
    buf_log = load_json(BUF_LOG, {})
    used = {v["date"] for v in buf_log.values() if "date" in v}
    today = datetime.now(SAST).date()
    day = 1
    while True:
        candidate = today + timedelta(days=day)
        if str(candidate) not in used:
            return candidate
        day += 1

def save_to_retry_queue(slug, channel_id, video_url, caption):
    queue = load_json(RETRY_QUEUE, [])
    if not any(e["slug"] == slug for e in queue):
        queue.append({"slug": slug, "channel_id": channel_id,
                      "video_url": video_url, "caption": caption})
        save_json(RETRY_QUEUE, queue)
        log(f"  → Saved {slug} to retry queue")

def process_retry_queue():
    """Try to schedule anything in the retry queue when slots are available."""
    queue = load_json(RETRY_QUEUE, [])
    if not queue:
        return

    slots = get_buffer_queue_slots()
    log(f"  Retry queue: {len(queue)} pending, {slots} Buffer slots free")
    if slots <= 0:
        log("  Buffer full — retry queue will drain tomorrow")
        return

    buf_log  = load_json(BUF_LOG, {})
    remaining = []
    for entry in queue:
        slug       = entry["slug"]
        channel_id = entry["channel_id"]
        video_url  = entry["video_url"]
        caption    = entry["caption"]

        sched_date = next_free_date()
        sched_dt   = datetime(sched_date.year, sched_date.month, sched_date.day,
                              POST_HOUR, 0, tzinfo=SAST)

        new_id, err = create_buffer_post(channel_id, video_url, caption, sched_dt)
        if new_id:
            log(f"  ✓ Retry queue: scheduled {slug} → {sched_dt.strftime('%d %b')} (id={new_id})")
            buf_log[slug] = {
                "post_id": new_id,
                "date": str(sched_date),
                "scheduled_at": sched_dt.isoformat(),
                "video_url": video_url,
            }
            save_json(BUF_LOG, buf_log)
            slots -= 1
            if slots <= 0:
                remaining.extend(queue[queue.index(entry) + 1:])
                break
        else:
            log(f"  ✗ Retry queue: {slug} still failing ({err}) — keeping for next run")
            remaining.append(entry)

    save_json(RETRY_QUEUE, remaining)

def check_and_retry_failed():
    failed = get_failed_buffer_posts()
    if not failed:
        log("✓ No failed Buffer posts")
        return

    buf_log = load_json(BUF_LOG, {})
    id_to_slug = {}
    for slug, v in buf_log.items():
        pid = v.get("post_id") or (v.get("post_ids") or {}).get("tiktok")
        if pid:
            id_to_slug[pid] = (slug, v)

    slots = get_buffer_queue_slots()

    for post in failed:
        pid        = post["id"]
        slug, entry = id_to_slug.get(pid, (pid, {}))
        channel_id = post.get("channelId")
        caption    = post.get("text") or get_caption(slug)
        video_url  = entry.get("video_url", "")

        log(f"✗ Failed Buffer post: {slug} (id={pid})")

        # delete the stale error post from Buffer
        if delete_buffer_post(pid):
            log(f"  ✓ Deleted failed post from Buffer")
        else:
            log(f"  ✗ Could not delete failed post (continuing anyway)")

        if not channel_id or not video_url:
            log(f"  ✗ Missing channel_id or video_url for {slug} — cannot reschedule")
            continue

        if slots <= 0:
            log(f"  Buffer queue full — adding {slug} to retry queue")
            save_to_retry_queue(slug, channel_id, video_url, caption)
            continue

        sched_date = next_free_date()
        sched_dt   = datetime(sched_date.year, sched_date.month, sched_date.day,
                              POST_HOUR, 0, tzinfo=SAST)
        new_id, err = create_buffer_post(channel_id, video_url, caption, sched_dt)
        if new_id:
            log(f"  ✓ Rescheduled {slug} → {sched_dt.strftime('%d %b %Y')} (id={new_id})")
            entry["post_id"] = new_id
            entry["date"]    = str(sched_date)
            entry.pop("post_ids", None)
            save_json(BUF_LOG, buf_log)
            slots -= 1
        else:
            log(f"  ✗ Reschedule failed ({err}) — adding {slug} to retry queue")
            save_to_retry_queue(slug, channel_id, video_url, caption)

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

    log("Step 0: Checking for failed Buffer posts...")
    process_retry_queue()
    check_and_retry_failed()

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
