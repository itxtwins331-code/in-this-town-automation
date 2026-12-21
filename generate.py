import os, json, re, asyncio, subprocess, textwrap, random, pathlib, sys
from google import genai
from PIL import Image, ImageDraw, ImageFont
import edge_tts

OUT = pathlib.Path('output'); OUT.mkdir(exist_ok=True)
MODEL = os.getenv('GEMINI_MODEL', 'gemini-3.8-flash')
TOPIC = os.getenv('STORY_TOPIC', 'Original Roblox-inspired town roleplay stories').strip()
BRAND = 'IN THIS TOWN'
VOICE = os.getenv('TTS_VOICE', 'en-US-AriaNeural')

PROMPT = f'''You are the head writer for a YouTube Shorts channel called "{BRAND}".
Create one original, fictional story set in a colorful block-based online roleplay town inspired by social sandbox games.
Topic seed: {TOPIC or 'invent a fresh town roleplay drama'}.

Story style:
- Start with a natural hook such as "In this town..." or an immediately intriguing event.
- Use relatable town roleplay situations: school, neighbors, friendships, family, a new kid, secrets, a lost pet, a strange house, a surprise party, or a community mystery.
- Include 2-4 distinct original characters with simple names and clear motivations.
- Build to a satisfying, surprising, or emotional twist.
- Make it feel like a story that could happen during a Roblox-style town roleplay session, but do not use Roblox-owned characters, named experiences, copyrighted characters, or real creators.
- Keep it suitable for a broad, younger audience: no gore, sexual content, graphic violence, bullying glorification, or dangerous challenges.
- Do not claim the story is a real event or an actual player's experience.

Return ONLY valid JSON with keys: title (max 65 chars, engaging and clearly story-based), description (2 sentences, disclose that it is an original fictional Roblox-inspired story and that the channel is unofficial), tags (array of 5-8 short strings including relevant Roblox story terms), narration (plain spoken text), scenes (array of exactly 5 short visual scene descriptions).
Narration must be 120-150 words, with a compelling first sentence, coherent beginning/middle/twist ending, and natural spoken language. The story must be original, not a retelling of a known story or existing video.'''

def get_json(text):
    text = re.sub(r'^```(?:json)?|```$', '', text.strip(), flags=re.M).strip()
    m = re.search(r'\{.*\}', text, re.S)
    if not m: raise ValueError('Model did not return JSON')
    return json.loads(m.group(0))

def font(size):
    candidates = ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf']
    for p in candidates:
        if os.path.exists(p): return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def wrap(draw, text, fnt, max_width):
    words=text.split(); lines=[]; line=''
    for word in words:
        test=(line+' '+word).strip()
        if draw.textbbox((0,0), test, font=fnt)[2] <= max_width: line=test
        else:
            if line: lines.append(line)
            line=word
    if line: lines.append(line)
    return lines

def make_card(scene, index, total):
    w,h=1080,1920
    # Original procedural block-town artwork; no Roblox logo or copied game assets.
    im=Image.new('RGB',(w,h)); px=im.load()
    top=(104,190,235); bottom=(222,235,239)
    for y in range(h):
        t=y/(h-1)
        c=tuple(int(top[k]*(1-t)+bottom[k]*t) for k in range(3))
        for x in range(w): px[x,y]=c
    d=ImageDraw.Draw(im,'RGBA')
    # Soft clouds
    for cx,cy,rx in [(160,250,100),(420,190,125),(850,300,145)]:
        d.ellipse((cx-rx,cy-45,cx+rx,cy+45),fill=(255,255,255,150))
    # Distant blocky buildings
    rng=random.Random(index*43+11)
    building_colors=[(244,184,90,255),(238,125,111,255),(119,174,204,255),(160,190,139,255)]
    for x in range(-20,w+100,170):
        bh=rng.randint(300,540); bw=rng.randint(115,165); base=1330
        col=building_colors[rng.randrange(len(building_colors))]
        d.rectangle((x,base-bh,x+bw,base),fill=col)
        d.polygon([(x,base-bh),(x+bw//2,base-bh-65),(x+bw,base-bh)],fill=(65,92,115,255))
        for wx in range(x+22,x+bw-15,48):
            for wy in range(base-bh+85,base-100,105):
                d.rectangle((wx,wy,wx+25,wy+35),fill=(255,241,175,230))
    # Grass, road and sidewalk
    d.rectangle((0,1280,w,1500),fill=(104,174,103,255))
    d.rectangle((0,1500,w,1920),fill=(72,83,98,255))
    d.rectangle((0,1500,w,1550),fill=(203,205,190,255))
    for x in range(45,w,220):
        d.rectangle((x,1695,x+110,1710),fill=(246,225,150,230))
    # Trees with square trunks and blocky foliage
    for x in [95,930]:
        d.rectangle((x+28,1120,x+62,1320),fill=(112,76,53,255))
        d.rectangle((x,1010,x+115,1130),fill=(64,143,86,255))
        d.rectangle((x+20,960,x+95,1040),fill=(77,160,92,255))
    # A simple original block avatar silhouette
    avatar_colors=[(65,104,190,255),(185,91,116,255),(76,145,119,255),(143,101,180,255),(211,139,66,255)]
    ax=470+(index%3-1)*90; shirt=avatar_colors[index%len(avatar_colors)]
    d.rectangle((ax-58,1160,ax+58,1275),fill=(241,190,139,255))
    d.rectangle((ax-78,1275,ax+78,1455),fill=shirt)
    d.rectangle((ax-72,1455,ax-12,1580),fill=(47,58,82,255))
    d.rectangle((ax+12,1455,ax+72,1580),fill=(47,58,82,255))
    d.rectangle((ax-58,1110,ax+58,1210),fill=(239,190,145,255))
    d.rectangle((ax-63,1090,ax+63,1130),fill=(68,49,39,255))
    d.ellipse((ax-28,1150,ax-12,1166),fill=(35,35,35,255)); d.ellipse((ax+12,1150,ax+28,1166),fill=(35,35,35,255))
    # Brand and scene text panel
    d.rounded_rectangle((45,65,1035,330),radius=38,fill=(24,45,67,220))
    d.text((78,95),BRAND,font=font(54),fill=(255,255,255,255))
    d.text((80,177),f'ROBLOX-INSPIRED FICTION  •  {index+1:02d}/{total:02d}',font=font(25),fill=(195,225,242,255))
    d.rounded_rectangle((55,420,1025,930),radius=36,fill=(16,35,55,218))
    f=font(51); lines=wrap(draw=d,text=scene,fnt=f,max_width=860); y=520
    for line in lines:
        d.text((95,y),line,font=f,fill=(255,255,255,255),stroke_width=1,stroke_fill=(20,35,50,180)); y+=76
    d.text((75,1810),'ORIGINAL FAN-MADE STORY • NOT AN OFFICIAL ROBLOX PRODUCTION',font=font(20),fill=(255,255,255,235))
    path=OUT/f'scene_{index:02d}.png'; im.save(path); return path

async def make_audio(text):
    communicate=edge_tts.Communicate(text, VOICE, rate='-3%')
    await communicate.save(str(OUT/'narration.mp3'))

def run(cmd):
    subprocess.run(cmd, check=True)

def is_retryable_gemini_error(error):
    """Return True only for temporary Gemini/API HTTP status codes."""
    retryable_statuses = {429, 500, 502, 503, 504}

    # google-genai APIError exposes `code`; the fallbacks make this robust
    # across transport/version-specific exception wrappers.
    candidates = [
        getattr(error, "code", None),
        getattr(error, "status_code", None),
        getattr(getattr(error, "response", None), "status_code", None),
    ]

    for value in candidates:
        if value is None:
            continue
        try:
            if int(value) in retryable_statuses:
                return True
        except (TypeError, ValueError):
            continue

    return False


def generate_story(client):
    """Generate story JSON, retrying only temporary API failures."""
    import time

    max_attempts = 5
    base_delay_seconds = 2

    for attempt in range(1, max_attempts + 1):
        try:
            response = client.models.generate_content(
                model=MODEL,
                contents=PROMPT
            )
            break
        except Exception as error:
            if not is_retryable_gemini_error(error):
                raise

            if attempt == max_attempts:
                raise RuntimeError(
                    f"Gemini request failed after {max_attempts} attempts "
                    f"with a temporary API error: {error}"
                ) from error

            delay = base_delay_seconds * (2 ** (attempt - 1))
            print(
                f"Gemini temporarily unavailable "
                f"(HTTP {getattr(error, 'code', 'unknown')}). "
                f"Retrying in {delay} seconds "
                f"({attempt}/{max_attempts - 1} retries used)...",
                flush=True
            )
            time.sleep(delay)

    response_text = getattr(response, "text", None)
    if not isinstance(response_text, str) or not response_text.strip():
        raise RuntimeError(
            "Gemini returned an empty response. Story generation stopped; "
            "no video will be created."
        )

    story = get_json(response_text)

    # Validate required content before narration, images, or video are produced.
    required_fields = ("title", "description", "tags", "narration", "scenes")
    missing_fields = [field for field in required_fields if field not in story]
    if missing_fields:
        raise ValueError(
            "Gemini story JSON is missing required field(s): "
            + ", ".join(missing_fields)
        )

    if not isinstance(story["title"], str) or not story["title"].strip():
        raise ValueError("Gemini returned an empty or invalid story title.")
    if not isinstance(story["description"], str) or not story["description"].strip():
        raise ValueError("Gemini returned an empty or invalid description.")
    if not isinstance(story["tags"], list):
        raise ValueError("Gemini returned invalid tags; expected a JSON array.")
    if not isinstance(story["narration"], str) or not story["narration"].strip():
        raise ValueError("Gemini returned empty or invalid narration.")
    if (
        not isinstance(story["scenes"], list)
        or len(story["scenes"]) != 5
        or not all(isinstance(scene, str) and scene.strip() for scene in story["scenes"])
    ):
        raise ValueError(
            "Gemini must return exactly 5 non-empty scene descriptions."
        )

    return story


def main():
    key = os.getenv('GEMINI_API_KEY')
    if not key:
        raise RuntimeError('Missing GEMINI_API_KEY')

    client = genai.Client(api_key=key)
    story = generate_story(client)

    narration = story['narration'].strip()
    if not 80 <= len(narration.split()) <= 190:
        raise ValueError('Narration length outside safe range')

    (OUT/'story.json').write_text(
        json.dumps(story, ensure_ascii=False, indent=2),
        encoding='utf-8'
    )
    asyncio.run(make_audio(narration))
    cards = [
        make_card(scene, index, len(story['scenes']))
        for index, scene in enumerate(story['scenes'])
    ]

    # Determine voice duration, then assign scene-card durations by word count.
    probe = subprocess.check_output(
        [
            'ffprobe', '-v', 'error', '-show_entries', 'format=duration',
            '-of', 'default=noprint_wrappers=1:nokey=1',
            str(OUT/'narration.mp3')
        ],
        text=True
    ).strip()
    duration = float(probe)
    if duration <= 0:
        raise RuntimeError('Narration audio has an invalid duration.')

    weights = [max(1, len(scene.split())) for scene in story['scenes']]
    total = sum(weights)
    concat = []
    for path, weight in zip(cards, weights):
        concat += [
            f"file '{path.resolve()}'",
            f'duration {duration*weight/total:.3f}'
        ]
    concat += [f"file '{cards[-1].resolve()}'"]
    (OUT/'concat.txt').write_text(
        '\\n'.join(concat),
        encoding='utf-8'
    )

    run([
        'ffmpeg', '-y', '-f', 'concat', '-safe', '0',
        '-i', str(OUT/'concat.txt'),
        '-i', str(OUT/'narration.mp3'),
        '-vf',
        'scale=1080:1920:force_original_aspect_ratio=increase,'
        'crop=1080:1920,format=yuv420p',
        '-r', '30', '-c:v', 'libx264', '-preset', 'veryfast',
        '-crf', '23', '-c:a', 'aac', '-b:a', '128k',
        '-shortest', '-movflags', '+faststart',
        str(OUT/'video.mp4')
    ])

    # Upload metadata; no external assets or copyrighted footage are used.
    tags = story.get('tags', [])[:8]
    meta = {
        'title': story['title'][:95],
        'description': story['description']
            + '\\n\\n#Shorts #RobloxStories #TownRoleplay',
        'tags': tags,
        'categoryId': '20'
    }
    (OUT/'metadata.json').write_text(
        json.dumps(meta, ensure_ascii=False, indent=2),
        encoding='utf-8'
    )
    print('Created', OUT/'video.mp4', 'with title:', meta['title'])

if __name__=='__main__': main()
