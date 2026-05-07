import requests, base64, json, subprocess, os, shutil, time, sys, asyncio, hashlib
from datetime import date
from PIL import Image

FFMPEG    = '/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg'
FFPROBE   = '/opt/homebrew/opt/ffmpeg-full/bin/ffprobe'
GEMINI_KEY = '${GEMINI_API_KEY}'
IMG_URL   = f'https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-image:generateContent?key={GEMINI_KEY}'

VEO_ENABLED = False  # Veo video generation is disabled — images + ffmpeg assembly only
DAILY_IMAGE_LIMIT = 15  # max new images per day (~$0.59). Cached images are free.

_counter_path = os.path.expanduser('~/randandsense/scripts/.daily_image_count.json')

def _load_counter():
    today = str(date.today())
    if os.path.exists(_counter_path):
        d = json.load(open(_counter_path))
        if d.get('date') == today:
            return d['count']
    return 0

def _save_counter(n):
    json.dump({'date': str(date.today()), 'count': n}, open(_counter_path, 'w'))

_images_generated_today = _load_counter()
if _images_generated_today >= DAILY_IMAGE_LIMIT:
    print(f'Daily image limit reached ({_images_generated_today}/{DAILY_IMAGE_LIMIT}). Aborting.')
    sys.exit(1)

script_path = sys.argv[1]
output_path = sys.argv[2]
speed = float(sys.argv[3]) if len(sys.argv) > 3 else 1.1

style_ref   = os.path.expanduser('~/randandsense/scripts/veo-style-ref.png')
img_library = os.path.expanduser('~/randandsense/scripts/image-library')
os.makedirs(img_library, exist_ok=True)
work_dir = f'/tmp/vid-{os.path.basename(script_path).replace(".json","")}'
os.makedirs(work_dir, exist_ok=True)
FPS=25; OW=1080; OH=1920; IS=1.3; PZI=0.07
TTS_VOICE = 'en-ZA-LukeNeural'

ISTYLE = "Match the EXACT 3D animated Pixar-like art style from the reference image. ABSOLUTELY NO text, NO words, NO letters, NO numbers, NO digits anywhere. 9:16 portrait, full bleed edge to edge."
CHAR   = "EXACT SAME CHARACTER from the reference image: Young Black South African man, light blue button-up shirt, short curly hair, slim build"

with open(style_ref, 'rb') as f: ref_b64 = base64.b64encode(f.read()).decode()
with open(script_path) as f: data = json.load(f)

def scene_cache_path(prompt):
    key = hashlib.md5(prompt.strip().lower().encode()).hexdigest()
    return os.path.join(img_library, f'{key}.png')

# VOICE (edge-tts — free)
print('Voice...', end=' ', flush=True)
tts_out = f'{work_dir}/vr.mp3'
tts_text = ' ... '.join([t for _, t in data['script']])

async def run_tts():
    import edge_tts
    communicate = edge_tts.Communicate(tts_text, TTS_VOICE)
    await communicate.save(tts_out)

asyncio.run(run_tts())
subprocess.run([FFMPEG,'-y','-i',tts_out,'-af','aecho=0.97:0.97:10:0.05','-c:a','libmp3lame','-b:a','192k',f'{work_dir}/voice.mp3'],capture_output=True,timeout=15)
subprocess.run([FFMPEG,'-y','-i',f'{work_dir}/voice.mp3','-c:a','aac','-b:a','192k',f'{work_dir}/voice.m4a'],capture_output=True,timeout=15)
subprocess.run([FFMPEG,'-y','-i',f'{work_dir}/voice.m4a','-ar','16000','-ac','1',f'{work_dir}/voice.wav'],capture_output=True,timeout=15)
rr = subprocess.run([FFPROBE,'-v','quiet','-print_format','json','-show_format',f'{work_dir}/voice.m4a'],capture_output=True,text=True)
vd = float(json.loads(rr.stdout)['format']['duration'])
print(f'{vd:.1f}s')

# WHISPER + ASS
print('Whisper+ASS...', end=' ', flush=True)
from faster_whisper import WhisperModel
mdl = WhisperModel('base', device='cpu', compute_type='int8')
segs, _ = mdl.transcribe(f'{work_dir}/voice.wav', word_timestamps=True)
words = []
for s in segs:
    for w in s.words: words.append({'word':w.word.strip().upper(),'start':round(w.start,3),'end':round(w.end,3)})
for w in words:
    w['word'] = w['word'].replace('$','')
    c = w['word'].rstrip('.,?!')
    if c == 'RANS': w['word'] = w['word'].replace('RANS','RANDS')
    if c == 'RAN':  w['word'] = w['word'].replace('RAN','RAND')
with open(f'{work_dir}/wt.json','w') as f: json.dump(words,f,indent=2)
mg = []; i = 0
while i < len(words):
    w = words[i].copy()
    if i+1 < len(words) and words[i+1]['word'].startswith(','):
        w['word'] += words[i+1]['word']; w['end'] = words[i+1]['end']; i += 2
    else: i += 1
    w['display'] = w['word'].rstrip('.,?!').upper(); mg.append(w)
bk = set()
for i in range(len(mg)-1):
    if mg[i+1]['start'] - mg[i]['end'] > 0.3: bk.add(i)
gr = []; i = 0
while i < len(mg):
    if i in bk: gr.append([mg[i]]); i += 1
    elif i+1 < len(mg): gr.append([mg[i],mg[i+1]]); i += 2
    else: gr.append([mg[i]]); i += 1
def ta(s): h=int(s//3600);m=int((s%3600)//60);s=s%60;return f"{h}:{m:02d}:{s:05.2f}"
ass = "[Script Info]\nTitle: R\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\nStyle: Default,Arial,85,&H00FFFFFF,&H000000FF,&H00000000,&H80000000,-1,-1,0,0,100,100,0,0,1,5,0,5,40,40,0,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
pe = 0.0
for g in gr:
    gs = max(g[0]['start'], pe); ge = g[-1]['end']
    for wi, w in enumerate(g):
        es = max(w['start'], gs if wi==0 else g[wi-1]['end']); ee = g[wi+1]['start'] if wi < len(g)-1 else ge+0.05
        pts = []
        for j, gw in enumerate(g): c = "{\\c&H4560E9&}" if j==wi else "{\\c&HFFFFFF&}"; pts.append(c+gw['display'])
        ass += f"Dialogue: 0,{ta(es)},{ta(ee)},Default,,0,0,0,,"+"{\\pos(540,1280)}"+" ".join(pts)+"\n"
    pe = ge + 0.05
with open(f'{work_dir}/captions.ass','w') as f: f.write(ass)
print(f'{len(gr)} groups')

# IMAGES — Gemini with local library cache (generate once, reuse forever)
print('Images...')
for i, sc in enumerate(data['scenes']):
    ip = f'{work_dir}/img-{i+1:02d}.png'
    if os.path.exists(ip): print(f'  {i+1}/{len(data["scenes"])}: exists (work)'); continue
    scene_prompt = sc[1]
    cached = scene_cache_path(scene_prompt)
    if os.path.exists(cached):
        shutil.copy(cached, ip); print(f'  {i+1}/{len(data["scenes"])}: cached'); continue
    if _images_generated_today >= DAILY_IMAGE_LIMIT:
        print(f'  {i+1}/{len(data["scenes"])}: daily limit reached ({_images_generated_today}/{DAILY_IMAGE_LIMIT}) — using fallback')
        shutil.copy(style_ref, ip); continue
    fp = f"{ISTYLE} {CHAR} {scene_prompt}"
    print(f'  {i+1}/{len(data["scenes"])}...', end=' ', flush=True)
    r = requests.post(IMG_URL, json={'contents':[{'parts':[{'inline_data':{'mime_type':'image/png','data':ref_b64}},{'text':f'Using the EXACT art style and character from this reference: {fp}'}]}],'generationConfig':{'responseModalities':['TEXT','IMAGE']}}, timeout=120)
    if r.status_code == 200 and 'candidates' in r.json():
        for p in r.json()['candidates'][0]['content']['parts']:
            if 'inlineData' in p:
                with open(ip,'wb') as f: f.write(base64.b64decode(p['inlineData']['data']))
                img = Image.open(ip); w, h = img.size; t = 9/16
                if abs(w/h-t) > 0.05:
                    if w/h > t: nw=int(h*t);l=(w-nw)//2;img=img.crop((l,0,l+nw,h))
                    else: nh=int(w/t);tp2=(h-nh)//2;img=img.crop((0,tp2,w,tp2+nh))
                img.save(ip)
                shutil.copy(ip, cached)
                _images_generated_today += 1; _save_counter(_images_generated_today)
                print(f'OK ({_images_generated_today}/{DAILY_IMAGE_LIMIT})'); break
    else: print(f'FAILED ({r.status_code}) — fallback'); shutil.copy(style_ref, ip)
    time.sleep(0.5)

# INTRO — 2.5s animated zoom-in with fade from black (no API cost)
print('Intro...', end=' ', flush=True)
INTRO_DUR = 2.5
INTRO_FRAMES = int(INTRO_DUR * FPS)
subprocess.run([FFMPEG,'-y',
    '-loop','1','-i',f'{work_dir}/img-01.png',
    '-f','lavfi','-i','anullsrc=r=44100:cl=stereo',
    '-filter_complex',f"[0:v]scale=iw*2:ih*2,zoompan=z='min(zoom+0.003,1.2)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={INTRO_FRAMES}:s={OW}x{OH}:fps={FPS},fade=t=in:st=0:d=0.4[v]",
    '-map','[v]','-map','1:a',
    '-c:v','libx264','-crf','18','-r',str(FPS),'-pix_fmt','yuv420p',
    '-c:a','aac','-b:a','192k','-t',str(INTRO_DUR),
    f'{work_dir}/thumb-norm.mp4'],capture_output=True,timeout=60)
print('OK')

# RENDER
print('Rendering...')
ns = len(data['scenes']); sd = vd / ns
def kb(si, pr):
    bw,bh=si.size; sc=1.0-pr*PZI; cw,ch=int(OW*sc),int(OH*sc); cx,cy=(bw-cw)//2,(bh-ch)//2
    cx=max(0,min(cx,bw-cw)); cy=max(0,min(cy,bh-ch))
    return si.crop((cx,cy,cx+cw,cy+ch)).resize((OW,OH),Image.LANCZOS)
for i in range(ns):
    ip = f'{work_dir}/img-{i+1:02d}.png'; tf = int(sd*FPS)
    bw,bh = int(OW*IS),int(OH*IS); src = Image.open(ip); sw,sh = src.size; cs = max(bw/sw,bh/sh)
    nw,nh = int(sw*cs),int(sh*cs); src = src.resize((nw,nh),Image.LANCZOS)
    l,t = (nw-bw)//2,(nh-bh)//2; src = src.crop((l,t,l+bw,t+bh))
    fd = f'{work_dir}/sc-{i:02d}'; os.makedirs(fd,exist_ok=True)
    for fn in range(tf):
        pr = fn/max(tf-1,1); fr = kb(src,pr); fr.save(f'{fd}/f-{fn:04d}.png')
    subprocess.run([FFMPEG,'-y','-framerate',str(FPS),'-i',f'{fd}/f-%04d.png','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-r',str(FPS),'-an',f'{work_dir}/clip-{i:02d}.mp4'],capture_output=True,timeout=120)
    shutil.rmtree(fd); print(f'  Scene {i+1}/{ns}')

# ASSEMBLE
print('Assembling...')
with open(f'{work_dir}/cc.txt','w') as f:
    for i in range(ns): f.write(f"file '{work_dir}/clip-{i:02d}.mp4'\n")
subprocess.run([FFMPEG,'-y','-f','concat','-safe','0','-i',f'{work_dir}/cc.txt','-c:v','libx264','-crf','18','-r','25','-movflags','+faststart',f'{work_dir}/visual.mp4'],capture_output=True,timeout=180)
subprocess.run([FFMPEG,'-y','-i',f'{work_dir}/visual.mp4','-vf',f"ass='{work_dir}/captions.ass'",'-c:v','libx264','-crf','18','-r','25','-movflags','+faststart',f'{work_dir}/vc.mp4'],capture_output=True,timeout=300)
music = os.path.join(os.path.dirname(os.path.abspath(__file__)),'music.mp3')
fs = max(vd-3, 0)
subprocess.run([FFMPEG,'-y','-i',f'{work_dir}/vc.mp4','-i',f'{work_dir}/voice.m4a','-i',music,'-filter_complex',f'[1:a]volume=1.4[voice];[2:a]volume=0.10,afade=t=in:d=0.5,afade=t=out:st={fs}:d=2[music];[voice][music]amix=inputs=2:duration=first[aout]','-map','0:v','-map','[aout]','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',f'{work_dir}/base.mp4'],capture_output=True,timeout=180)
subprocess.run([FFMPEG,'-y','-i',f'{work_dir}/base.mp4','-filter_complex',f'[0:v]setpts=PTS/{speed}[v];[0:a]atempo={speed}[a]','-map','[v]','-map','[a]','-c:v','libx264','-crf','18','-r','25','-c:a','aac','-b:a','192k','-ar','44100','-movflags','+faststart',f'{work_dir}/base-norm.mp4'],capture_output=True,timeout=120)
with open(f'{work_dir}/fc.txt','w') as f:
    f.write(f"file '{work_dir}/thumb-norm.mp4'\n")
    f.write(f"file '{work_dir}/base-norm.mp4'\n")
subprocess.run([FFMPEG,'-y','-f','concat','-safe','0','-i',f'{work_dir}/fc.txt','-c','copy','-movflags','+faststart',output_path],capture_output=True,timeout=60)
r = subprocess.run([FFPROBE,'-v','quiet','-print_format','json','-show_format',output_path],capture_output=True,text=True)
info = json.loads(r.stdout); d = float(info['format']['duration']); sz = int(info['format']['size'])//1024
print(f'\nDone! {d:.1f}s, {sz}KB')
if d > 60: print('⚠️ OVER 60s')
else: print('✓ Under 60s')
