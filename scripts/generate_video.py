#!/usr/bin/env python3
"""
Rands and Cents — TikTok/Reels Video Generator

Generates a complete short-form video from a script:
1. Text-to-speech voice (edge-tts, en-ZA-LukeNeural, free)
2. AI images (Gemini API, dark cinematic style)
3. Ken Burns pan/zoom animation
4. Word-level caption highlighting (Arial Bold Italic, LEAD=0.60s)
5. Background music mix

Usage:
    python3 scripts/generate_video.py --script scripts/video-scripts/funeral-policies.json --output ~/Desktop/output.mp4
    python3 scripts/generate_video.py --topic "funeral policies are a scam" --output ~/Desktop/output.mp4

Requirements:
    pip install edge-tts pillow faster-whisper
    brew install ffmpeg
    GEMINI_API_KEY environment variable (or in .env.local)

Output: 9:16 portrait MP4, ~40 seconds, ready for TikTok/Instagram/Facebook Reels
"""

import argparse
import asyncio
import base64
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# ═══════════════════════════════════════════════════════════════
#  CONFIG
# ═══════════════════════════════════════════════════════════════

BRAND = "Rands and Cents"
BRAND_URL = "randandcents.co.za"
VOICE = "en-ZA-LukeNeural"
VOICE_RATE = "+0%"  # Gemini TTS handles pacing naturally
VOICE_VOLUME = "+20%"
VOICE_REVERB = "aecho=0.97:0.97:10:0.05"  # Subtle room warmth

# Caption settings
CAPTION_Y = 1280          # Vertical position (lower third)
CAPTION_LEAD = 0.60       # Seconds ahead of audio (sync compensation)
WORDS_PER_GROUP = 3       # Max words shown at once
FPS = 25

# Ken Burns settings
PAN_ZOOM_INTENSITY = 0.07  # How much zoom (0.07 = subtle)
PAN_RANGE = 0.33           # How much of available space to pan

# Image generation
IMAGE_SCALE = 1.3          # Generate larger for pan room
OUTPUT_W = 1080
OUTPUT_H = 1920

# Audio mix
VOICE_VOLUME_MIX = 1.4
MUSIC_VOLUME_MIX = 0.15

# Image style prompt
IMAGE_STYLE = (
    "Semi-realistic graphic novel illustration, dark moody cinematic lighting, "
    "warm amber highlights with teal shadows, detailed ink textures, cross-hatching. "
    "Dark background, NO white space, full bleed edge to edge. 9:16 portrait, "
    "highly detailed rich background. NO text, NO words, NO letters, NO numbers in the image."
)

CHARACTER = (
    "EXACT SAME CHARACTER from the reference image: dark skin, short afro (not a perfect fade), "
    "round face, slight stubble, normal build (not athletic), plain dark t-shirt and jeans, "
    "no jewelry, relatable everyday South African guy age 24"
)

# Hero character reference image (used for consistency across scenes)
HERO_REF_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hero-character.png")

# Default background music
DEFAULT_MUSIC = os.path.expanduser(
    "~/Downloads/nastelbom-motivational-355698.mp3"
)

# Font paths (macOS)
FONT_PATH = "/System/Library/Fonts/Supplemental/Arial Bold Italic.ttf"
FONT_SIZE_LARGE = 85
FONT_SIZE_SMALL = 68


# ═══════════════════════════════════════════════════════════════
#  GEMINI API
# ═══════════════════════════════════════════════════════════════

def get_gemini_key():
    """Get Gemini API key from env or .env.local."""
    key = os.environ.get("GEMINI_API_KEY", "")
    if not key:
        env_file = Path(__file__).parent.parent / ".env.local"
        if env_file.exists():
            for line in env_file.read_text().splitlines():
                if line.startswith("GEMINI_API_KEY="):
                    key = line.split("=", 1)[1].strip()
        # Fallback to known key
        if not key:
            key = "${GEMINI_API_KEY}"
    return key


def generate_image(prompt, output_path, api_key):
    """Generate a single image using Gemini API with character reference."""
    import requests
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-image:generateContent?key={api_key}"

    # Build parts — include hero reference if available
    parts = []
    if os.path.exists(HERO_REF_PATH):
        with open(HERO_REF_PATH, "rb") as f:
            hero_b64 = base64.b64encode(f.read()).decode()
        parts.append({"inline_data": {"mime_type": "image/png", "data": hero_b64}})
        parts.append({"text": f"Using the character from this reference image, generate a new scene: {prompt}"})
    else:
        parts.append({"text": f"Generate an image: {prompt}"})

    resp = requests.post(url, json={
        "contents": [{"parts": parts}],
        "generationConfig": {"responseModalities": ["TEXT", "IMAGE"]}
    }, timeout=120)

    if resp.status_code == 200 and "candidates" in resp.json():
        for part in resp.json()["candidates"][0]["content"]["parts"]:
            if "inlineData" in part:
                img_data = base64.b64decode(part["inlineData"]["data"])
                with open(output_path, "wb") as f:
                    f.write(img_data)
                return True
    return False


# ═══════════════════════════════════════════════════════════════
#  VOICE GENERATION
# ═══════════════════════════════════════════════════════════════

async def generate_voice_clips(script, work_dir):
    """Generate voice clips for each line using edge-tts."""
    import edge_tts

    durations = {}
    for s_id, text in script:
        output = f"{work_dir}/{s_id}.mp3"
        communicate = edge_tts.Communicate(text, VOICE, rate=VOICE_RATE, volume=VOICE_VOLUME)
        await communicate.save(output)

        # Apply subtle reverb for room warmth
        if VOICE_REVERB:
            tmp = f"{output}.tmp.mp3"
            subprocess.run([
                "ffmpeg", "-y", "-i", output,
                "-af", VOICE_REVERB,
                "-c:a", "libmp3lame", "-b:a", "192k", tmp
            ], capture_output=True, timeout=15)
            os.replace(tmp, output)

        r = subprocess.run(
            ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", output],
            capture_output=True, text=True
        )
        durations[s_id] = float(json.loads(r.stdout)["format"]["duration"])

    return durations


# ═══════════════════════════════════════════════════════════════
#  CAPTION RENDERING
# ═══════════════════════════════════════════════════════════════

def load_fonts():
    """Load caption fonts."""
    try:
        font_large = ImageFont.truetype(FONT_PATH, FONT_SIZE_LARGE)
        font_small = ImageFont.truetype(FONT_PATH, FONT_SIZE_SMALL)
    except OSError:
        font_large = ImageFont.truetype("/System/Library/Fonts/Supplemental/Impact.ttf", FONT_SIZE_LARGE)
        font_small = ImageFont.truetype("/System/Library/Fonts/Supplemental/Impact.ttf", FONT_SIZE_SMALL)
    return font_large, font_small


def group_words(words, max_per_group=WORDS_PER_GROUP):
    """Split words into groups of max N."""
    groups = []
    for i in range(0, len(words), max_per_group):
        groups.append(words[i:i + max_per_group])
    return groups


def draw_caption(img, group_words, active_idx, font_large, font_small):
    """Draw centred caption with active word highlighted in red."""
    draw = ImageDraw.Draw(img)
    full = " ".join(group_words)
    tw = draw.textlength(full, font=font_large)
    fnt = font_small if tw > 950 else font_large
    tw = draw.textlength(full, font=fnt)

    x = (OUTPUT_W - tw) / 2
    y = CAPTION_Y

    for i, word in enumerate(group_words):
        wt = word + (" " if i < len(group_words) - 1 else "")
        color = "#e94560" if i == active_idx else "white"

        # Black outline
        for ox in range(-5, 6):
            for oy in range(-5, 6):
                if abs(ox) + abs(oy) > 7:
                    continue
                draw.text((x + ox, y + oy), wt, font=fnt, fill="black")
        draw.text((x, y), wt, font=fnt, fill=color)
        x += draw.textlength(wt, font=fnt)

    return img


# ═══════════════════════════════════════════════════════════════
#  KEN BURNS EFFECT
# ═══════════════════════════════════════════════════════════════

def apply_ken_burns(src_img, progress, motion):
    """Crop a frame from the oversized image with pan/zoom effect."""
    bw, bh = src_img.size

    if motion == "zoom_in":
        scale = 1.0 - progress * PAN_ZOOM_INTENSITY
        cw = int(OUTPUT_W * scale)
        ch = int(OUTPUT_H * scale)
        cx = (bw - cw) // 2
        cy = (bh - ch) // 2
    elif motion == "pan_up":
        cw, ch = OUTPUT_W, OUTPUT_H
        cx = (bw - cw) // 2
        max_pan = (bh - ch) * PAN_RANGE
        start_y = (bh - ch) // 2 + int(max_pan / 2)
        cy = int(start_y - max_pan * progress)
    elif motion == "pan_down":
        cw, ch = OUTPUT_W, OUTPUT_H
        cx = (bw - cw) // 2
        max_pan = (bh - ch) * PAN_RANGE
        start_y = (bh - ch) // 2 - int(max_pan / 2)
        cy = int(start_y + max_pan * progress)
    else:
        cw, ch = OUTPUT_W, OUTPUT_H
        cx = (bw - cw) // 2
        cy = (bh - ch) // 2

    cx = max(0, min(cx, bw - cw))
    cy = max(0, min(cy, bh - ch))

    return src_img.crop((cx, cy, cx + cw, cy + ch)).resize((OUTPUT_W, OUTPUT_H), Image.LANCZOS)


# ═══════════════════════════════════════════════════════════════
#  VIDEO ASSEMBLY
# ═══════════════════════════════════════════════════════════════

def render_scene(scene_idx, s_id, img_path, text, motion, duration, work_dir, font_large, font_small):
    """Render one scene: image + Ken Burns + captions → MP4 clip."""
    total_frames = int(duration * FPS)
    words = text.split()
    groups = group_words(words)
    word_dur = duration / len(words)

    # Load and scale image for pan room
    big_w = int(OUTPUT_W * IMAGE_SCALE)
    big_h = int(OUTPUT_H * IMAGE_SCALE)
    src = Image.open(img_path).resize((big_w, big_h), Image.LANCZOS)

    frame_dir = f"{work_dir}/scene-{scene_idx:02d}"
    os.makedirs(frame_dir, exist_ok=True)

    for fn in range(total_frames):
        progress = fn / max(total_frames - 1, 1)
        t = fn / FPS + CAPTION_LEAD

        # Which word is active?
        global_idx = min(int(t / word_dur), len(words) - 1)

        # Find which group and position
        cumulative = 0
        active_group = groups[0]
        active_in_group = 0
        for g in groups:
            if global_idx < cumulative + len(g):
                active_group = g
                active_in_group = global_idx - cumulative
                break
            cumulative += len(g)

        # Apply Ken Burns
        frame = apply_ken_burns(src, progress, motion)

        # Draw caption
        frame = draw_caption(frame, active_group, active_in_group, font_large, font_small)
        frame.save(f"{frame_dir}/f-{fn:04d}.png")

    # Encode to MP4
    out = f"{work_dir}/clip-{scene_idx:02d}.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-framerate", str(FPS),
        "-i", f"{frame_dir}/f-%04d.png",
        "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
        "-r", str(FPS), "-an", out
    ], capture_output=True, timeout=120)

    shutil.rmtree(frame_dir)
    return out


def concat_and_mix(clip_files, voice_files, music_path, total_dur, work_dir, output_path):
    """Concatenate clips, add voice and music, export final video."""
    # Concat video clips
    with open(f"{work_dir}/concat.txt", "w") as f:
        for c in clip_files:
            f.write(f"file '{c}'\n")
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", f"{work_dir}/concat.txt",
        "-c:v", "libx264", "-crf", "18", "-r", str(FPS),
        "-movflags", "+faststart", f"{work_dir}/visual.mp4"
    ], capture_output=True, timeout=60)

    # Concat voice clips
    with open(f"{work_dir}/voice-concat.txt", "w") as f:
        for v in voice_files:
            f.write(f"file '{v}'\n")
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", f"{work_dir}/voice-concat.txt",
        "-c:a", "aac", "-b:a", "192k", f"{work_dir}/voice.m4a"
    ], capture_output=True, timeout=30)

    # Merge voice + visual
    subprocess.run([
        "ffmpeg", "-y",
        "-i", f"{work_dir}/visual.mp4", "-i", f"{work_dir}/voice.m4a",
        "-map", "0:v", "-map", "1:a",
        "-c:v", "copy", "-c:a", "copy", "-shortest",
        "-movflags", "+faststart", f"{work_dir}/with-voice.mp4"
    ], capture_output=True, timeout=60)

    # Add background music
    fade_out_start = max(total_dur - 3, 0)
    subprocess.run([
        "ffmpeg", "-y",
        "-i", f"{work_dir}/with-voice.mp4", "-i", music_path,
        "-filter_complex",
        f"[0:a]volume={VOICE_VOLUME_MIX}[voice];"
        f"[1:a]volume={MUSIC_VOLUME_MIX},afade=t=in:d=0.5,afade=t=out:st={fade_out_start}:d=2[music];"
        f"[voice][music]amix=inputs=2:duration=first[aout]",
        "-map", "0:v", "-map", "[aout]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart", output_path
    ], capture_output=True, timeout=60)


# ═══════════════════════════════════════════════════════════════
#  FACEBOOK PUBLISHING
# ═══════════════════════════════════════════════════════════════

def publish_to_facebook(video_path, description, page_id="1038969719305462", user_token=None):
    """Upload and publish a video as a Facebook Reel."""
    import requests

    if not user_token:
        print("No Facebook token provided — skipping publish")
        return None

    # Get page token
    resp = requests.get(f"https://graph.facebook.com/v25.0/{page_id}",
                        params={"fields": "access_token", "access_token": user_token})
    page_token = resp.json().get("access_token")
    if not page_token:
        print(f"Failed to get page token: {resp.json()}")
        return None

    # Step 1: Initialize
    init = requests.post(f"https://graph.facebook.com/v25.0/{page_id}/video_reels",
                         data={"access_token": page_token, "upload_phase": "start"}).json()
    video_id = init.get("video_id")
    if not video_id:
        print(f"Init failed: {init}")
        return None

    # Step 2: Upload binary
    file_size = os.path.getsize(video_path)
    with open(video_path, "rb") as f:
        upload = requests.post(
            f"https://rupload.facebook.com/video-upload/v25.0/{video_id}",
            headers={
                "Authorization": f"OAuth {page_token}",
                "offset": "0",
                "file_size": str(file_size),
            },
            data=f
        ).json()

    if not upload.get("success"):
        print(f"Upload failed: {upload}")
        return None

    # Step 3: Publish
    publish = requests.post(f"https://graph.facebook.com/v25.0/{page_id}/video_reels",
                            data={
                                "access_token": page_token,
                                "upload_phase": "finish",
                                "video_id": video_id,
                                "description": description,
                            }).json()

    print(f"Published: {publish}")
    return publish.get("post_id")


# ═══════════════════════════════════════════════════════════════
#  MAIN
# ═══════════════════════════════════════════════════════════════

def load_script(script_path):
    """Load script from JSON file."""
    with open(script_path) as f:
        return json.load(f)


def main():
    parser = argparse.ArgumentParser(description="Generate TikTok/Reels video from script")
    parser.add_argument("--script", help="Path to script JSON file")
    parser.add_argument("--output", default=os.path.expanduser("~/Desktop/video-output.mp4"), help="Output MP4 path")
    parser.add_argument("--music", default=DEFAULT_MUSIC, help="Background music MP3 path")
    parser.add_argument("--publish-fb", action="store_true", help="Publish to Facebook after generating")
    parser.add_argument("--fb-token", help="Facebook user access token")
    parser.add_argument("--fb-description", default="", help="Facebook post description")
    parser.add_argument("--work-dir", default=None, help="Working directory (default: temp)")
    args = parser.parse_args()

    if not args.script:
        print("Usage: python3 generate_video.py --script scripts/video-scripts/example.json")
        print("\nScript JSON format:")
        print(json.dumps({
            "title": "Video Title",
            "script": [
                ["s01", "First line of narration."],
                ["s02", "Second line."],
            ],
            "scenes": [
                ["s01", "Image prompt description", "CAPTION TEXT", "zoom_in"],
                ["s02", "Image prompt description", "CAPTION TEXT", "pan_up"],
            ],
            "description": "Social media caption",
        }, indent=2))
        sys.exit(1)

    data = load_script(args.script)
    script = [tuple(s) for s in data["script"]]
    scenes_data = data["scenes"]

    # Work directory
    work_dir = args.work_dir or f"/tmp/randandcents-video-{int(time.time())}"
    os.makedirs(work_dir, exist_ok=True)

    api_key = get_gemini_key()
    font_large, font_small = load_fonts()

    # Step 1: Generate voice
    print("═══ Generating voice clips ═══")
    durations = asyncio.run(generate_voice_clips(script, work_dir))
    total_dur = sum(durations.values())
    for s_id, dur in durations.items():
        print(f"  {s_id}: {dur:.1f}s")
    print(f"  Total: {total_dur:.1f}s")

    # Step 2: Generate images
    print("\n═══ Generating images ═══")
    for i, scene in enumerate(scenes_data):
        s_id, img_prompt, caption, motion = scene
        img_path = f"{work_dir}/img-{i+1:02d}.png"
        full_prompt = f"{IMAGE_STYLE} {CHARACTER} {img_prompt}"
        print(f"  {i+1}/{len(scenes_data)}...", end=" ", flush=True)

        if generate_image(full_prompt, img_path, api_key):
            print("OK")
        else:
            print("FAILED — using fallback")
            if i > 0:
                shutil.copy(f"{work_dir}/img-{i:02d}.png", img_path)
        time.sleep(0.5)

    # Step 3: Render scenes
    print("\n═══ Rendering scenes ═══")
    clip_files = []
    voice_files = []

    for i, scene in enumerate(scenes_data):
        s_id, img_prompt, caption, motion = scene
        dur = durations[s_id] + 0.15
        img_path = f"{work_dir}/img-{i+1:02d}.png"

        clip = render_scene(i, s_id, img_path, caption, motion, dur, work_dir, font_large, font_small)
        clip_files.append(clip)
        voice_files.append(f"{work_dir}/{s_id}.mp3")
        print(f"  Scene {i+1}/{len(scenes_data)}")

    # Step 4: Assemble
    print("\n═══ Assembling final video ═══")
    concat_and_mix(clip_files, voice_files, args.music, total_dur, work_dir, args.output)

    # Verify
    r = subprocess.run(
        ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", args.output],
        capture_output=True, text=True
    )
    info = json.loads(r.stdout)
    dur = float(info["format"]["duration"])
    size = int(info["format"]["size"]) // 1024
    print(f"\n  Done! {dur:.1f}s, {size}KB")
    print(f"  Output: {args.output}")

    # Step 5: Publish (optional)
    if args.publish_fb and args.fb_token:
        print("\n═══ Publishing to Facebook ═══")
        desc = args.fb_description or data.get("description", "")
        post_id = publish_to_facebook(args.output, desc, user_token=args.fb_token)
        if post_id:
            print(f"  Published! Post ID: {post_id}")

    # Cleanup
    if not args.work_dir:
        shutil.rmtree(work_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
