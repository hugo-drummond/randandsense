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

def find_file_input(page):
    """Search all frames for the file input. Returns (frame, element) or (None, None)."""
    # main page
    try:
        el = page.locator('input[type="file"]').first
        if el.count() > 0:
            return page, el
    except:
        pass
    # all child frames
    for frame in page.frames:
        try:
            el = frame.locator('input[type="file"]').first
            if el.count() > 0:
                return frame, el
        except:
            pass
    return None, None

def find_in_frames(page, selector):
    """Return first matching locator across all frames."""
    try:
        el = page.locator(selector).first
        if el.count() > 0:
            return el
    except:
        pass
    for frame in page.frames:
        try:
            el = frame.locator(selector).first
            if el.count() > 0:
                return el
        except:
            pass
    return None

def upload_and_schedule(page, video_path, caption, sched_dt):
    page.goto("https://www.tiktok.com/tiktok-studio/upload", wait_until="domcontentloaded", timeout=30000)
    page.wait_for_timeout(6000)  # let iframes settle

    # ── upload file ──
    frame, inp = find_file_input(page)
    if inp is None:
        # try clicking visible upload zone to reveal hidden input
        try:
            page.locator('[class*="upload"], [class*="drag"]').first.click()
            page.wait_for_timeout(2000)
            frame, inp = find_file_input(page)
        except:
            pass
    if inp is None:
        print(f"    ✗ file input not found across all frames")
        return False

    try:
        inp.set_input_files(str(video_path))
        print("    uploading...", end=" ", flush=True)
    except Exception as e:
        print(f"    ✗ set_input_files: {e}")
        return False

    # wait for processing
    page.wait_for_timeout(8000)
    print("done")

    # ── caption + hashtags ──
    try:
        cap = find_in_frames(page, '[contenteditable="true"]')
        if cap is None:
            raise Exception("caption field not found")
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
        sched_toggle = find_in_frames(page, 'text=Schedule')
        if sched_toggle is None:
            raise Exception("Schedule toggle not found")
        sched_toggle.click()
        page.wait_for_timeout(1500)
        print("    schedule toggle clicked")
    except Exception as e:
        print(f"    ✗ schedule toggle: {e}")
        return False

    # ── date/time ──
    sched_local = sched_dt.astimezone(SAST)
    month_day = sched_local.strftime("%m/%d/%Y")

    for sel in ['input[placeholder*="date" i]', 'input[type="date"]']:
        el = find_in_frames(page, sel)
        if el:
            try:
                el.click(); el.fill(month_day); el.press("Tab")
                break
            except:
                pass

    for sel in ['input[placeholder*="time" i]', 'input[type="time"]']:
        el = find_in_frames(page, sel)
        if el:
            try:
                el.click(); el.fill(sched_local.strftime("%H:%M")); el.press("Tab")
                break
            except:
                pass

    page.wait_for_timeout(1000)
    print(f"    date/time: {sched_local.strftime('%d %b %Y %H:%M')} SAST")

    # ── post button ──
    try:
        btn = find_in_frames(page, 'button:has-text("Schedule"), button:has-text("Post to TikTok")')
        if btn is None:
            raise Exception("post button not found")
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

    print("\nOpening browser…")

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
            print("→ Log in to TikTok in the browser…")
            page.wait_for_url("**/tiktok-studio**", timeout=120000)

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
                    print("  ⚠ Skipping — manual fix needed later")
            except Exception as e:
                print(f"  ✗ Unhandled error: {e}")
                print("  ⚠ Skipping — manual fix needed later")

        ctx.close()
    print("\n✓ Done!")


if __name__ == "__main__":
    main()
