#!/usr/bin/env python3
"""Schedule unposted TikTok videos from ~/Desktop/videos/ at 7PM SAST daily."""

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout

VIDEOS_DIR  = Path.home() / "Desktop/videos"
SCRIPTS_DIR = Path.home() / "randandsense/scripts/video-scripts"
PROFILE_DIR = Path.home() / ".playwright-profiles/tiktok"
LOG_FILE    = Path.home() / "randandsense/scripts/scheduled.json"

SAST = timezone(timedelta(hours=2))
POST_HOUR   = 19  # 7 PM SAST
MAX_DAYS    = 10  # TikTok scheduling window

# ── helpers ──────────────────────────────────────────────────────────────────

def load_log():
    return json.loads(LOG_FILE.read_text()) if LOG_FILE.exists() else {}

def save_log(data):
    LOG_FILE.write_text(json.dumps(data, indent=2))

def get_caption(name):
    f = SCRIPTS_DIR / f"{name}.json"
    if f.exists():
        return json.loads(f.read_text()).get("description", "")
    return ""

def build_schedule(unscheduled, existing_dates):
    """Assign one slot per day at 7PM SAST, skipping already-used dates."""
    used = set(existing_dates)
    today = datetime.now(SAST).date()
    result = {}
    day = 1  # start tomorrow
    for name in unscheduled:
        while True:
            candidate = today + timedelta(days=day)
            day += 1
            if str(candidate) not in used:
                used.add(str(candidate))
                result[name] = datetime(
                    candidate.year, candidate.month, candidate.day,
                    POST_HOUR, 0, tzinfo=SAST
                )
                break
    return result

# ── TikTok upload ─────────────────────────────────────────────────────────────

def get_frame(page):
    """Return upload iframe content frame, or the page itself if no iframe."""
    try:
        iframe = page.wait_for_selector("iframe", timeout=8000)
        return iframe.content_frame() or page
    except PWTimeout:
        return page

def upload_and_schedule(page, video_path, caption, sched_dt):
    page.goto("https://www.tiktok.com/tiktok-studio/upload", wait_until="domcontentloaded", timeout=30000)
    page.wait_for_timeout(3000)

    frame = get_frame(page)

    # ── upload file ──
    try:
        inp = frame.wait_for_selector('input[type="file"]', timeout=12000)
        inp.set_input_files(str(video_path))
        print("    uploading...", end=" ", flush=True)
    except Exception as e:
        print(f"    ✗ file input not found: {e}")
        return False

    # wait for processing (progress bar gone or upload container changes)
    try:
        frame.wait_for_selector('[class*="progress"]', state="hidden", timeout=120000)
    except PWTimeout:
        pass
    page.wait_for_timeout(4000)
    print("done")

    # ── caption + hashtags ──
    try:
        cap = frame.wait_for_selector('[contenteditable="true"]', timeout=10000)
        cap.click()
        cap.press("Control+a")

        # split into plain text and hashtags
        parts = caption.split()
        text_parts  = [w for w in parts if not w.startswith("#")]
        hashtags    = [w for w in parts if w.startswith("#")]

        # type the plain text body first
        if text_parts:
            cap.type(" ".join(text_parts) + " ")
            page.wait_for_timeout(500)

        # type each hashtag one by one and select from dropdown
        for tag in hashtags:
            cap.type(tag)               # e.g. "#money"
            page.wait_for_timeout(1500) # wait for dropdown
            cap.press("Enter")          # select first suggestion
            cap.type(" ")              # space after
            page.wait_for_timeout(500)

        print(f"    caption + {len(hashtags)} hashtags set")
    except Exception as e:
        print(f"    ⚠ caption: {e}")

    # ── schedule toggle ──
    try:
        frame.locator('text=Schedule').first.click()
        page.wait_for_timeout(1500)
        print("    schedule toggle clicked")
    except Exception as e:
        print(f"    ✗ schedule toggle: {e}")
        return False

    # ── date/time ──
    # TikTok date picker varies; try both approaches
    sched_local = sched_dt.astimezone(SAST)
    date_str  = sched_local.strftime("%Y-%m-%d")    # fallback ISO
    month_day = sched_local.strftime("%m/%d/%Y")    # US format

    for sel in ['input[placeholder*="date" i]', 'input[type="date"]']:
        try:
            el = frame.locator(sel).first
            el.click()
            el.fill(month_day)
            el.press("Tab")
            break
        except:
            pass

    for sel in ['input[placeholder*="time" i]', 'input[type="time"]']:
        try:
            el = frame.locator(sel).first
            el.click()
            el.fill(sched_local.strftime("%H:%M"))
            el.press("Tab")
            break
        except:
            pass

    page.wait_for_timeout(1000)
    print(f"    date/time: {sched_local.strftime('%d %b %Y %H:%M')} SAST")

    # ── post button ──
    try:
        btn = frame.locator('button:has-text("Schedule"), button:has-text("Post to TikTok")').last
        btn.click()
        page.wait_for_timeout(4000)
        print("    ✓ submitted")
        return True
    except Exception as e:
        print(f"    ✗ post button: {e}")
        return False

# ── main ──────────────────────────────────────────────────────────────────────

def main():
    log = load_log()
    all_videos  = sorted(f.stem for f in VIDEOS_DIR.glob("*.mp4"))
    unscheduled = [v for v in all_videos if v not in log]

    if not unscheduled:
        print("✓ All videos already scheduled.")
        return

    print(f"{len(unscheduled)} unscheduled videos found:")
    for v in unscheduled:
        print(f"  {v}")

    existing_dates = {v.split("T")[0] for v in log.values()}
    schedule = build_schedule(unscheduled, existing_dates)

    today = datetime.now(SAST)
    cutoff = today + timedelta(days=MAX_DAYS)

    can_now = {v: d for v, d in schedule.items() if d <= cutoff}
    later   = {v: d for v, d in schedule.items() if d > cutoff}

    print(f"\n▶  Scheduling {len(can_now)} now (within {MAX_DAYS} days):")
    for v, d in can_now.items():
        print(f"  {d.strftime('%d %b')}  {v}")

    if later:
        print(f"\n⏸  {len(later)} beyond {MAX_DAYS}-day window — run script again later:")
        for v, d in later.items():
            print(f"  {d.strftime('%d %b')}  {v}")

    if not can_now:
        print("\nNothing to schedule right now.")
        return

    input("\nPress Enter to open browser (log in to TikTok if prompted)…")

    PROFILE_DIR.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(
            str(PROFILE_DIR),
            headless=False,
            viewport={"width": 1280, "height": 900},
            args=["--disable-blink-features=AutomationControlled"],
        )
        page = ctx.pages[0] if ctx.pages else ctx.new_page()

        # ensure logged in
        page.goto("https://www.tiktok.com/tiktok-studio", wait_until="domcontentloaded", timeout=30000)
        page.wait_for_timeout(3000)
        if "login" in page.url or page.locator("text=Log in").count():
            input("→ Log in to TikTok in the browser, then press Enter here…")

        for video_name, sched_dt in can_now.items():
            video_path = VIDEOS_DIR / f"{video_name}.mp4"
            caption    = get_caption(video_name)
            print(f"\n[{video_name}]")

            try:
                ok = upload_and_schedule(page, video_path, caption, sched_dt)
                if ok:
                    log[video_name] = sched_dt.isoformat()
                    save_log(log)
                else:
                    input("  Manual fix needed — press Enter to continue…")
            except Exception as e:
                print(f"  ✗ Unhandled error: {e}")
                input("  Manual fix needed — press Enter to continue…")

        ctx.close()
    print("\n✓ Done!")


if __name__ == "__main__":
    main()
