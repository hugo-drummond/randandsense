#!/usr/bin/env python3
"""
Rands and Cents — TikTok/Reels Video Generator

Generates a complete short-form video from a script:
1. Gemini TTS voice (Charon, natural SA accent)
2. AI images (Gemini, 3D Pixar style via veo-style-ref.png)
3. Veo 3.0 opening video (4s hook)
4. Ken Burns pan/zoom animation
5. Word-level caption sync (faster-whisper)
6. Background music mix

Usage:
    python3 scripts/generate_video.py --script scripts/video-scripts/subscription-trap.json --output ~/Desktop/output.mp4

Requirements:
    pip install pillow faster-whisper requests
    brew install ffmpeg
    GEMINI_API_KEY environment variable (or in .env.local)

Output: 9:16 portrait MP4, ~30-40 seconds, ready for TikTok/Instagram/Facebook Reels
"""

import argparse
import base64
import json
import os
import shutil
import struct
import subprocess
import sys
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# ═══════════════════════════════════════════════════════════════
#  CONFIG — matches RESUME-PROMPT.md exactly
# ═══════════════════════════════════════════════════════════════

VOICE_REVERB = "aecho=0.97:0.97:10:0.05"

# Caption settings
CAPTION_Y = 1280
CAPTION_LEAD = 0.15       # For Charon voice sync
WORDS_PER_GROUP = 3
FPS = 25

# Ken Burns settings
PAN_ZOOM_INTENSITY = 0.07
PAN_RANGE = 0.33

# Image generation
IMAGE_SCALE = 1.3
OUTPUT_W = 1080
OUTPUT_H = 1920

# Audio mix
VOICE_VOLUME_MIX = 1.4
MUSIC_VOLUME_MIX = 0.10

# 3D Pixar style (from veo-style-ref.png)
IMAGE_STYLE = (
    "Match the EXACT 3D animated Pixar-like art style from the reference image. "
    "Dark background for problem/confrontation scenes, warm golden for solution scenes. "
    "NO white space, full bleed edge to edge. 9:16 portrait, "
    "highly detailed rich background. NO text, NO words, NO letters, NO numbers in the image."
)

CHARACTER = (
    "EXACT SAME CHARACTER from the reference image: Young Black South African man, "
    "light blue button-up shirt, short curly hair, slim build"
)

# Style reference image (3D Pixar-like)
STYLE_REF_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "veo-style-ref.png")

# Default background music
DEFAULT_MUSIC = os.path.expanduser(
    "~/Desktop/Business Documents/Rands and Cents/paulyudin-cinematic-cinematic-music-513007.mp3"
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
        if not key:
            key = "${GEMINI_API_KEY}"
    return key


def generate_image(prompt, output_path, api_key):
    """Generate image using Gemini with veo-style-ref.png as style reference."""
    import requests
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-image:generateContent?key={api_key}"

    parts = []
    if os.path.exists(STYLE_REF_PATH):
        with open(STYLE_REF_PATH, "rb") as f:
            ref_b64 = base64.b64encode(f.read()).decode()
        parts.append({"inline_data": {"mime_type": "image/png", "data": ref_b64}})
        parts.append({"text": f"Using the EXACT art style and character from this reference image, generate a new scene: {prompt}"})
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
                # Crop to 9:16 if needed
                crop_to_portrait(output_path)
                return True
    return False


def crop_to_portrait(img_path):
    """Crop image to 9:16 portrait if it comes out square."""
    img = Image.open(img_path)
    w, h = img.size
    target_ratio = 9 / 16
    current_ratio = w / h

    if abs(current_ratio - target_ratio) < 0.05:
        return  # Already portrait

    if current_ratio > target_ratio:
        # Too wide — crop sides
        new_w = int(h * target_ratio)
        left = (w - new_w) // 2
        img = img.crop((left, 0, left + new_w, h))
    else:
        # Too tall — crop top/bottom
        new_h = int(w / target_ratio)
        top = (h - new_h) // 2
        img = img.crop((0, top, w, top + new_h))

    img.save(img_path)


# ═══════════════════════════════════════════════════════════════
#  VEO 3.0 VIDEO OPENING
# ═══════════════════════════════════════════════════════════════

def generate_veo_opening(scene_prompt, scene1_img_path, api_key, work_dir):
    """Generate 4-second Veo 3.0 video for the opening hook.

    Uses scene 1 image as starting frame to maintain Pixar style consistency.
    """
    import requests

    # Read scene 1 image as base64
    with open(scene1_img_path, "rb") as f:
        img_b64 = base64.b64encode(f.read()).decode()

    url = f"https://generativelanguage.googleapis.com/v1beta/models/veo-3.0-fast-generate-001:predictLongRunning?key={api_key}"

    payload = {
        "instances": [{
            "prompt": scene_prompt,
            "image": {
                "bytesBase64Encoded": img_b64,
                "mimeType": "image/png"
            }
        }],
        "parameters": {
            "aspectRatio": "9:16",
            "durationSeconds": 4
        }
    }

    print("  Submitting Veo request...", end=" ", flush=True)
    resp = requests.post(url, json=payload, timeout=120)
    if resp.status_code != 200:
        print(f"FAILED ({resp.status_code}): {resp.text[:200]}")
        return None

    op = resp.json()
    op_name = op.get("name")
    if not op_name:
        print(f"FAILED: no operation name in response")
        return None

    # Poll for completion
    poll_url = f"https://generativelanguage.googleapis.com/v1beta/{op_name}?key={api_key}"
    print("polling", end="", flush=True)
    for _ in range(60):
        time.sleep(5)
        print(".", end="", flush=True)
        poll_resp = requests.get(poll_url, timeout=30)
        if poll_resp.status_code != 200:
            continue
        poll_data = poll_resp.json()
        if poll_data.get("done"):
            # Extract video
            try:
                gen_resp = poll_data["response"].get("generateVideoResponse", poll_data["response"])
                video_uri = gen_resp["generatedSamples"][0]["video"]["uri"]
                video_resp = requests.get(f"{video_uri}&key={api_key}", timeout=120)
                output_path = f"{work_dir}/opening.mp4"
                with open(output_path, "wb") as f:
                    f.write(video_resp.content)
                print(" OK")
                return output_path
            except (KeyError, IndexError) as e:
                print(f" FAILED: {e}")
                return None

    print(" TIMEOUT")
    return None


# ═══════════════════════════════════════════════════════════════
#  VOICE GENERATION — Gemini TTS Charon
# ═══════════════════════════════════════════════════════════════

def generate_voice_clips(script, work_dir, api_key):
    """Generate voice clips using Gemini TTS with Charon voice.

    Returns raw PCM (s16le, 24kHz, mono) — converts to mp3 with ffmpeg.
    Includes retry logic with proper break on success.
    """
    import requests

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent?key={api_key}"
    durations = {}

    for s_id, text in script:
        output = f"{work_dir}/{s_id}.mp3"
        success = False

        for attempt in range(5):
            try:
                resp = requests.post(url, json={
                    "contents": [{"parts": [{"text": text}]}],
                    "generationConfig": {
                        "responseModalities": ["AUDIO"],
                        "speechConfig": {
                            "voiceConfig": {
                                "prebuiltVoiceConfig": {
                                    "voiceName": "Charon"
                                }
                            }
                        }
                    }
                }, timeout=60)

                if resp.status_code == 200 and "candidates" in resp.json():
                    audio_data = resp.json()["candidates"][0]["content"]["parts"][0]["inlineData"]["data"]
                    pcm_data = base64.b64decode(audio_data)

                    # Save raw PCM
                    pcm_path = f"{work_dir}/{s_id}.pcm"
                    with open(pcm_path, "wb") as f:
                        f.write(pcm_data)

                    # Convert PCM to mp3: s16le, 24kHz, mono
                    subprocess.run([
                        "ffmpeg", "-y",
                        "-f", "s16le", "-ar", "24000", "-ac", "1",
                        "-i", pcm_path,
                        "-c:a", "libmp3lame", "-b:a", "192k", output
                    ], capture_output=True, timeout=15)
                    os.remove(pcm_path)

                    # Apply subtle reverb
                    if VOICE_REVERB:
                        tmp = f"{output}.tmp.mp3"
                        subprocess.run([
                            "ffmpeg", "-y", "-i", output,
                            "-af", VOICE_REVERB,
                            "-c:a", "libmp3lame", "-b:a", "192k", tmp
                        ], capture_output=True, timeout=15)
                        os.replace(tmp, output)

                    success = True
                    break  # CRITICAL: break on success to avoid wasting quota

            except Exception as e:
                print(f"    Attempt {attempt + 1} failed: {e}")
                time.sleep(2)

        if not success:
            print(f"  WARNING: {s_id} voice generation failed after 5 attempts")
            continue

        # Get duration
        r = subprocess.run(
            ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", output],
            capture_output=True, text=True
        )
        durations[s_id] = float(json.loads(r.stdout)["format"]["duration"])

    return durations


# ═══════════════════════════════════════════════════════════════
#  WORD-LEVEL SYNC — faster-whisper
# ═══════════════════════════════════════════════════════════════

def get_word_timings(voice_wav_path):
    """Use faster-whisper to get word-level timestamps."""
    from faster_whisper import WhisperModel

    model = WhisperModel("base", device="cpu", compute_type="int8")
    segments, _ = model.transcribe(voice_wav_path, word_timestamps=True)

    words = []
    for segment in segments:
        for word in segment.words:
            words.append({
                "word": word.word.strip().upper(),
                "start": word.start,
                "end": word.end
            })
    return words


def build_caption_groups(word_timings, max_per_group=WORDS_PER_GROUP):
    """Group words into caption groups of max N words with timing info."""
    groups = []
    for i in range(0, len(word_timings), max_per_group):
        chunk = word_timings[i:i + max_per_group]
        groups.append({
            "words": [w["word"] for w in chunk],
            "timings": chunk,
            "start": chunk[0]["start"],
            "end": chunk[-1]["end"]
        })
    return groups


# ═══════════════════════════════════════════════════════════════
#  CAPTION RENDERING
# ═══════════════════════════════════════════════════════════════

def load_fonts():
    try:
        font_large = ImageFont.truetype(FONT_PATH, FONT_SIZE_LARGE)
        font_small = ImageFont.truetype(FONT_PATH, FONT_SIZE_SMALL)
    except OSError:
        font_large = ImageFont.truetype("/System/Library/Fonts/Supplemental/Impact.ttf", FONT_SIZE_LARGE)
        font_small = ImageFont.truetype("/System/Library/Fonts/Supplemental/Impact.ttf", FONT_SIZE_SMALL)
    return font_large, font_small


def draw_caption(img, words_in_group, active_idx, font_large, font_small):
    """Draw centred caption with active word highlighted in red (#e94560)."""
    draw = ImageDraw.Draw(img)
    full = " ".join(words_in_group)
    tw = draw.textlength(full, font=font_large)
    fnt = font_small if tw > 950 else font_large
    tw = draw.textlength(full, font=fnt)

    x = (OUTPUT_W - tw) / 2
    y = CAPTION_Y

    for i, word in enumerate(words_in_group):
        wt = word + (" " if i < len(words_in_group) - 1 else "")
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
#  SCENE RENDERING — with whisper-synced captions
# ═══════════════════════════════════════════════════════════════

def render_scene_synced(scene_idx, img_path, motion, duration, caption_groups,
                        scene_voice_offset, work_dir, font_large, font_small):
    """Render one scene with whisper-synced captions."""
    total_frames = int(duration * FPS)

    # Load and scale image for pan room
    big_w = int(OUTPUT_W * IMAGE_SCALE)
    big_h = int(OUTPUT_H * IMAGE_SCALE)
    src = Image.open(img_path).resize((big_w, big_h), Image.LANCZOS)

    frame_dir = f"{work_dir}/scene-{scene_idx:02d}"
    os.makedirs(frame_dir, exist_ok=True)

    for fn in range(total_frames):
        progress = fn / max(total_frames - 1, 1)
        t = scene_voice_offset + fn / FPS + CAPTION_LEAD

        # Find which caption group is active at this time
        active_group = None
        active_word_idx = 0
        for grp in caption_groups:
            if grp["start"] <= t <= grp["end"] + 0.3:
                active_group = grp
                # Find active word within group
                for wi, wt in enumerate(grp["timings"]):
                    if t >= wt["start"]:
                        active_word_idx = wi
                break

        # Apply Ken Burns
        frame = apply_ken_burns(src, progress, motion)

        # Draw caption if we have an active group
        if active_group:
            frame = draw_caption(frame, active_group["words"], active_word_idx, font_large, font_small)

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


# ═══════════════════════════════════════════════════════════════
#  VIDEO ASSEMBLY
# ═══════════════════════════════════════════════════════════════

def concat_and_mix(clip_files, voice_m4a, music_path, total_dur, work_dir, output_path):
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
    ], capture_output=True, timeout=120)

    # Merge voice + visual
    subprocess.run([
        "ffmpeg", "-y",
        "-i", f"{work_dir}/visual.mp4", "-i", voice_m4a,
        "-map", "0:v", "-map", "1:a",
        "-c:v", "copy", "-c:a", "copy", "-shortest",
        "-movflags", "+faststart", f"{work_dir}/wv.mp4"
    ], capture_output=True, timeout=60)

    # Add background music if available
    if music_path and os.path.exists(music_path):
        fade_out_start = max(total_dur - 3, 0)
        result = subprocess.run([
            "ffmpeg", "-y",
            "-i", f"{work_dir}/wv.mp4", "-i", music_path,
            "-filter_complex",
            f"[0:a]volume={VOICE_VOLUME_MIX}[voice];"
            f"[1:a]volume={MUSIC_VOLUME_MIX},afade=t=in:d=0.5,afade=t=out:st={fade_out_start}:d=2[music];"
            f"[voice][music]amix=inputs=2:duration=first[aout]",
            "-map", "0:v", "-map", "[aout]",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
            "-movflags", "+faststart", output_path
        ], capture_output=True, timeout=120)
        if result.returncode != 0:
            print(f"  Music mix failed, using video without music")
            shutil.copy(f"{work_dir}/wv.mp4", output_path)
    else:
        print(f"  No music file found at {music_path}, outputting without music")
        shutil.copy(f"{work_dir}/wv.mp4", output_path)


# ═══════════════════════════════════════════════════════════════
#  FACEBOOK PUBLISHING
# ═══════════════════════════════════════════════════════════════

def publish_to_facebook(video_path, description, page_id="1038969719305462", user_token=None):
    """Upload and publish a video as a Facebook Reel."""
    import requests

    if not user_token:
        print("No Facebook token provided — skipping publish")
        return None

    resp = requests.get(f"https://graph.facebook.com/v25.0/{page_id}",
                        params={"fields": "access_token", "access_token": user_token})
    page_token = resp.json().get("access_token")
    if not page_token:
        print(f"Failed to get page token: {resp.json()}")
        return None

    init = requests.post(f"https://graph.facebook.com/v25.0/{page_id}/video_reels",
                         data={"access_token": page_token, "upload_phase": "start"}).json()
    video_id = init.get("video_id")
    if not video_id:
        print(f"Init failed: {init}")
        return None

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
    with open(script_path) as f:
        return json.load(f)


def main():
    parser = argparse.ArgumentParser(description="Generate TikTok/Reels video from script")
    parser.add_argument("--script", help="Path to script JSON file")
    parser.add_argument("--output", default=os.path.expanduser("~/Desktop/video-output.mp4"), help="Output MP4 path")
    parser.add_argument("--music", default=DEFAULT_MUSIC, help="Background music MP3 path")
    parser.add_argument("--no-veo", action="store_true", help="Skip Veo opening generation")
    parser.add_argument("--publish-fb", action="store_true", help="Publish to Facebook after generating")
    parser.add_argument("--fb-token", help="Facebook user access token")
    parser.add_argument("--fb-description", default="", help="Facebook post description")
    parser.add_argument("--work-dir", default=None, help="Working directory (default: temp)")
    args = parser.parse_args()

    if not args.script:
        print("Usage: python3 generate_video.py --script scripts/video-scripts/example.json")
        sys.exit(1)

    data = load_script(args.script)
    script = [tuple(s) for s in data["script"]]
    scenes_data = data["scenes"]

    # Work directory
    work_dir = args.work_dir or f"/tmp/randandcents-video-{int(time.time())}"
    os.makedirs(work_dir, exist_ok=True)
    print(f"Work dir: {work_dir}")

    api_key = get_gemini_key()
    font_large, font_small = load_fonts()

    # Step 1: Generate voice (Gemini TTS Charon)
    print("═══ Generating voice clips (Gemini Charon) ═══")
    durations = generate_voice_clips(script, work_dir, api_key)
    total_dur = sum(durations.values())
    for s_id, dur in durations.items():
        print(f"  {s_id}: {dur:.1f}s")
    print(f"  Total: {total_dur:.1f}s")

    # Concat all voice clips into one file for whisper
    voice_files = [f"{work_dir}/{s_id}.mp3" for s_id, _ in script]
    with open(f"{work_dir}/vc.txt", "w") as f:
        for v in voice_files:
            f.write(f"file '{v}'\n")
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", f"{work_dir}/vc.txt",
        "-c:a", "aac", "-b:a", "192k", f"{work_dir}/voice.m4a"
    ], capture_output=True, timeout=30)

    # Convert to wav for whisper
    subprocess.run([
        "ffmpeg", "-y", "-i", f"{work_dir}/voice.m4a",
        "-ar", "16000", "-ac", "1", f"{work_dir}/voice-full.wav"
    ], capture_output=True, timeout=15)

    # Step 2: Get word-level timings with faster-whisper
    print("\n═══ Getting word timings (faster-whisper) ═══")
    word_timings = get_word_timings(f"{work_dir}/voice-full.wav")
    caption_groups = build_caption_groups(word_timings)
    print(f"  {len(word_timings)} words, {len(caption_groups)} caption groups")

    # Save for debugging
    with open(f"{work_dir}/word-timings.json", "w") as f:
        json.dump(word_timings, f, indent=2)
    with open(f"{work_dir}/caption-groups.json", "w") as f:
        json.dump(caption_groups, f, indent=2)

    # Step 3: Generate images (Gemini, 3D Pixar style)
    print("\n═══ Generating images (3D Pixar style) ═══")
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

    # Step 4: Generate Veo opening (4s video from scene 1 image)
    opening_clip = None
    if not args.no_veo:
        print("\n═══ Generating Veo 3.0 opening ═══")
        s1_prompt = scenes_data[0][1]
        opening_clip = generate_veo_opening(
            s1_prompt,
            f"{work_dir}/img-01.png",
            api_key,
            work_dir
        )

    # Step 5: Render scenes with synced captions
    print("\n═══ Rendering scenes ═══")
    clip_files = []

    # Add Veo opening as first clip if available
    if opening_clip:
        clip_files.append(opening_clip)

    # Calculate voice offset for each scene (cumulative duration)
    voice_offset = 0.0
    for i, scene in enumerate(scenes_data):
        s_id, img_prompt, caption, motion = scene
        dur = durations[s_id] + 0.15
        img_path = f"{work_dir}/img-{i+1:02d}.png"

        # For scene 1, skip if we have Veo opening (voice still plays over Veo clip)
        # Actually render all scenes — Veo is visual only for first 4s
        clip = render_scene_synced(
            i, img_path, motion, dur, caption_groups,
            voice_offset, work_dir, font_large, font_small
        )
        clip_files.append(clip)
        voice_offset += dur
        print(f"  Scene {i+1}/{len(scenes_data)}")

    # Step 6: Assemble final video
    print("\n═══ Assembling final video ═══")
    concat_and_mix(clip_files, f"{work_dir}/voice.m4a", args.music, total_dur, work_dir, args.output)

    # Verify
    r = subprocess.run(
        ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", args.output],
        capture_output=True, text=True
    )
    try:
        info = json.loads(r.stdout)
        dur = float(info["format"]["duration"])
        size = int(info["format"]["size"]) // 1024
        print(f"\n  Done! {dur:.1f}s, {size}KB")
        print(f"  Output: {args.output}")
    except (json.JSONDecodeError, KeyError):
        # Check if wv.mp4 exists as fallback
        if os.path.exists(args.output):
            size = os.path.getsize(args.output) // 1024
            print(f"\n  Done! {size}KB (could not probe duration)")
            print(f"  Output: {args.output}")
        else:
            print("\n  ERROR: Final video not created. Check work dir for intermediate files.")
            print(f"  Work dir: {work_dir}")
            return

    # Publish (optional)
    if args.publish_fb and args.fb_token:
        print("\n═══ Publishing to Facebook ═══")
        desc = args.fb_description or data.get("description", "")
        post_id = publish_to_facebook(args.output, desc, user_token=args.fb_token)
        if post_id:
            print(f"  Published! Post ID: {post_id}")

    # Keep work dir if specified, clean up temp
    if not args.work_dir:
        print(f"\n  Work dir preserved: {work_dir}")
        # Don't auto-delete — useful for debugging


if __name__ == "__main__":
    main()
