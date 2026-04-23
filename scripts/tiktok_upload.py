#!/usr/bin/env python3
"""
Upload videos to TikTok inbox (MEDIA_UPLOAD mode).
Videos appear as drafts — user just clicks Post on each one.

Usage:
  python3 tiktok_upload.py          # upload all in ~/Desktop/videos/
  python3 tiktok_upload.py foo.mp4  # upload specific file
"""

import base64, hashlib, http.server, json, os, sys, threading, time, webbrowser, secrets, requests
from pathlib import Path
from urllib.parse import urlparse, parse_qs

CLIENT_KEY    = "${TIKTOK_CLIENT_KEY}"
CLIENT_SECRET = "${TIKTOK_CLIENT_SECRET}"
REDIRECT_URI  = "http://localhost:8080/callback"
SCOPES        = "video.upload,video.publish"

VIDEOS_DIR    = Path.home() / "Desktop/videos"
SCRIPTS_DIR   = Path.home() / "randandsense/scripts/video-scripts"
TOKEN_FILE    = Path.home() / "randandsense/scripts/.tiktok_token.json"
UPLOAD_LOG    = Path.home() / "randandsense/scripts/uploaded.json"

API = "https://open.tiktokapis.com/v2"

# ── token helpers ─────────────────────────────────────────────────────────────

def load_token():
    if TOKEN_FILE.exists():
        t = json.loads(TOKEN_FILE.read_text())
        if t.get("expires_at", 0) > time.time() + 60:
            return t["access_token"]
    return None

def save_token(data):
    data["expires_at"] = time.time() + data.get("expires_in", 86400)
    TOKEN_FILE.write_text(json.dumps(data, indent=2))
    return data["access_token"]

def refresh_token_if_needed():
    if TOKEN_FILE.exists():
        t = json.loads(TOKEN_FILE.read_text())
        if t.get("expires_at", 0) <= time.time() + 60 and t.get("refresh_token"):
            print("Refreshing token...")
            r = requests.post(f"{API}/oauth/token/", data={
                "client_key": CLIENT_KEY,
                "client_secret": CLIENT_SECRET,
                "grant_type": "refresh_token",
                "refresh_token": t["refresh_token"],
            })
            if r.status_code == 200:
                return save_token(r.json())
    return load_token()

# ── OAuth flow ────────────────────────────────────────────────────────────────

_auth_code = None

class CallbackHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        global _auth_code
        qs = parse_qs(urlparse(self.path).query)
        _auth_code = qs.get("code", [None])[0]
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"<h1>Authorised! You can close this tab.</h1>")
    def log_message(self, *_): pass

def pkce_pair():
    verifier = secrets.token_urlsafe(64)
    challenge = base64.urlsafe_b64encode(
        hashlib.sha256(verifier.encode()).digest()
    ).rstrip(b"=").decode()
    return verifier, challenge

def do_oauth():
    global _auth_code
    state = secrets.token_urlsafe(16)
    code_verifier, code_challenge = pkce_pair()

    auth_url = (
        f"https://www.tiktok.com/v2/auth/authorize/"
        f"?client_key={CLIENT_KEY}"
        f"&scope={SCOPES}"
        f"&response_type=code"
        f"&redirect_uri={REDIRECT_URI}"
        f"&state={state}"
        f"&code_challenge={code_challenge}"
        f"&code_challenge_method=S256"
    )
    server = http.server.HTTPServer(("localhost", 8080), CallbackHandler)
    t = threading.Thread(target=server.serve_forever)
    t.daemon = True
    t.start()

    print(f"\nOpening TikTok auth page…")
    print(f"If it doesn't open: {auth_url}\n")
    webbrowser.open(auth_url)

    for _ in range(300):
        if _auth_code:
            break
        time.sleep(1)
    server.shutdown()

    if not _auth_code:
        print("✗ Auth timed out")
        sys.exit(1)

    r = requests.post(f"{API}/oauth/token/", data={
        "client_key": CLIENT_KEY,
        "client_secret": CLIENT_SECRET,
        "code": _auth_code,
        "grant_type": "authorization_code",
        "redirect_uri": REDIRECT_URI,
        "code_verifier": code_verifier,
    })
    if r.status_code != 200:
        print(f"✗ Token exchange failed: {r.text}")
        sys.exit(1)

    token = save_token(r.json())
    print("✓ Authorised\n")
    return token

# ── upload ────────────────────────────────────────────────────────────────────

def get_caption(name):
    f = SCRIPTS_DIR / f"{name}.json"
    if f.exists():
        return json.loads(f.read_text()).get("description", "")
    return ""

def upload_video(access_token, video_path):
    size = video_path.stat().st_size
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json; charset=UTF-8",
    }

    # 1. init upload
    r = requests.post(f"{API}/post/publish/inbox/video/init/",
        headers=headers,
        json={
            "source_info": {
                "source": "FILE_UPLOAD",
                "video_size": size,
                "chunk_size": size,
                "total_chunk_count": 1,
            }
        }
    )
    if r.status_code != 200:
        print(f"    ✗ init failed: {r.status_code} {r.text}")
        return None

    data = r.json().get("data", {})
    publish_id = data.get("publish_id")
    upload_url = data.get("upload_url")

    if not publish_id or not upload_url:
        print(f"    ✗ no publish_id/upload_url: {r.text}")
        return None

    # 2. upload file
    with open(video_path, "rb") as f:
        video_bytes = f.read()

    r2 = requests.put(
        upload_url,
        data=video_bytes,
        headers={
            "Content-Type": "video/mp4",
            "Content-Range": f"bytes 0-{size-1}/{size}",
            "Content-Length": str(size),
        },
        timeout=300,
    )
    if r2.status_code not in (200, 201, 204):
        print(f"    ✗ upload failed: {r2.status_code} {r2.text[:200]}")
        return None

    return publish_id

# ── main ──────────────────────────────────────────────────────────────────────

def load_uploaded():
    return json.loads(UPLOAD_LOG.read_text()) if UPLOAD_LOG.exists() else []

def save_uploaded(data):
    UPLOAD_LOG.write_text(json.dumps(data, indent=2))

def main():
    # get token
    access_token = refresh_token_if_needed()
    if not access_token:
        access_token = do_oauth()

    # determine which videos to upload
    uploaded = load_uploaded()

    if len(sys.argv) > 1:
        videos = [Path(sys.argv[1])]
    else:
        videos = sorted(VIDEOS_DIR.glob("*.mp4"))

    todo = [v for v in videos if v.stem not in uploaded]

    if not todo:
        print("✓ All videos already uploaded.")
        return

    print(f"Uploading {len(todo)} videos to TikTok inbox…\n")

    for video_path in todo:
        name = video_path.stem
        caption = get_caption(name)
        size_mb = video_path.stat().st_size / 1024 / 1024
        print(f"[{name}] {size_mb:.1f}MB", end=" → ", flush=True)

        publish_id = upload_video(access_token, video_path)
        if publish_id:
            print(f"✓ publish_id={publish_id}")
            uploaded.append(name)
            save_uploaded(uploaded)
        else:
            print("✗ skipped")
        time.sleep(2)

    print(f"\n✓ Done! {len(todo)} videos in your TikTok inbox.")
    print("Open TikTok → Inbox → add captions if needed → Post each one.")

if __name__ == "__main__":
    main()
