"""
VoxelStudio v2 - Real-Time 3D Voxel / Lego-Style Machinima Studio.

Features:
- 5 procedural voxel worlds + LLM-spawned custom 3D voxel props/sets.
- Pixel-art / Lego block textures, Action VFX (qi_burst, sparks, electricity, dust, explosion),
  head-tracking, dynamic dog leash, and expressive audio-reactive Lego faces.
- Full Book Chapter -> Multi-Scene 3D Episode adapter (WYSIWYG zero-narrator or sparse comedy narrator).
- Auto-ducked background music beds (reusing StoryStudio's stereo music library).
- Real-time 720p 30fps H.264 MP4 recording via FFmpeg.

Python stdlib only. Port: 5300.
"""

import hashlib
import json
import mimetypes
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(ROOT, "static")
RENDERS_DIR = os.path.join(ROOT, "renders")
OBJECTS_DIR = os.path.join(ROOT, "objects")
EPISODES_DIR = os.path.join(ROOT, "episodes")
SERIES_DIR = os.path.join(ROOT, "series")
BUILDS_DIR = os.path.join(ROOT, "builds")
STORYTIME_DIR = os.path.join(ROOT, "storytime")
WORLDS_DIR = os.path.join(ROOT, "worlds")
TTS_CACHE = os.path.join(ROOT, "cache", "tts")
STORYSTUDIO_ROOT = r"C:\Projects\StoryStudio"
STORYSTUDIO_SFX = os.path.join(STORYSTUDIO_ROOT, "sfx")
STORYSTUDIO_MUSIC = os.path.join(STORYSTUDIO_ROOT, "music")

if os.path.isdir(STORYSTUDIO_ROOT) and STORYSTUDIO_ROOT not in sys.path:
    sys.path.insert(0, STORYSTUDIO_ROOT)
try:
    import music_gen
except Exception:
    music_gen = None

os.makedirs(RENDERS_DIR, exist_ok=True)
os.makedirs(OBJECTS_DIR, exist_ok=True)
os.makedirs(EPISODES_DIR, exist_ok=True)
os.makedirs(SERIES_DIR, exist_ok=True)
os.makedirs(BUILDS_DIR, exist_ok=True)
os.makedirs(STORYTIME_DIR, exist_ok=True)
os.makedirs(WORLDS_DIR, exist_ok=True)
os.makedirs(TTS_CACHE, exist_ok=True)

PORT = int(os.environ.get("VOXELSTUDIO_PORT", "5300"))
LLM_URL = os.environ.get("VOXELSTUDIO_LLM_URL", "http://127.0.0.1:8081/v1/chat/completions")
LLM_MODELS_URL = os.environ.get("VOXELSTUDIO_LLM_MODELS", "http://127.0.0.1:8081/v1/models")
QMS_BASE = os.environ.get("VOXELSTUDIO_QMS_URL", "http://127.0.0.1:4000").rstrip("/")

FFMPEG_CANDIDATES = [
    os.environ.get("FFMPEG_PATH", ""),
    r"C:\Projects\QwenMovieStudio\node_modules\ffmpeg-static\ffmpeg.exe",
    shutil.which("ffmpeg") or "",
]
FFMPEG = next((p for p in FFMPEG_CANDIDATES if p and os.path.isfile(p)), "")

VALID_WORLDS = (
    "maple_street", "city_park", "cafe_interior", "tavern",
    "jade_arena", "sect_courtyard", "sect_hall",
    "basement", "cockpit", "christmas_living_room", "voxel_city", "deep_space",
    "farmstead",
)
BUILTIN_KIT_NAMES = ("starship", "cargo_hauler", "space_station", "fighter_jet", "car", "battleship", "flying_sword", "pagoda")
_model_cache = None


def http_json(url, payload=None, timeout=30):
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {"Content-Type": "application/json"} if payload is not None else {}
    req = urllib.request.Request(url, data=data, headers=headers, method="POST" if payload is not None else "GET")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8", errors="replace"))


def get_llm_model():
    global _model_cache
    if _model_cache:
        return _model_cache
    try:
        d = http_json(LLM_MODELS_URL, timeout=4)
        ms = d.get("data") or []
        if ms:
            _model_cache = ms[0].get("id", "qwen4-35b-a3b")
            return _model_cache
    except Exception:
        pass
    return "qwen4-35b-a3b"


def fetch_voices():
    try:
        d = http_json(f"{QMS_BASE}/api/voices", timeout=4)
        vs = d.get("voices") or []
        if vs:
            return [v["id"] for v in vs]
    except Exception:
        pass
    return ["am_adam", "am_eric", "am_fenrir", "am_onyx", "am_michael", "af_heart", "af_nova", "af_bella", "bm_george"]


def synthesize_tts(text, voice="am_adam", speed=1.0):
    text = (text or "").strip()
    if not text:
        return None, 0.0
    key = hashlib.sha1(f"{voice}|{speed}|{text}".encode("utf-8")).hexdigest()[:16]
    wav_name = f"{key}.wav"
    wav_path = os.path.join(TTS_CACHE, wav_name)
    meta_path = os.path.join(TTS_CACHE, f"{key}.json")

    if os.path.isfile(wav_path) and os.path.isfile(meta_path):
        try:
            meta = json.load(open(meta_path, "r", encoding="utf-8"))
            return f"/cache/tts/{wav_name}", float(meta.get("durationSec") or 2.0)
        except Exception:
            pass

    d = http_json(f"{QMS_BASE}/api/tts", payload={"text": text, "voice": voice, "speed": speed}, timeout=60)
    wav_url = d.get("wavUrl", "")
    if wav_url.startswith("/"):
        wav_url = QMS_BASE + wav_url
    dur = float(d.get("durationSec") or 2.0)
    with urllib.request.urlopen(wav_url, timeout=30) as r:
        with open(wav_path, "wb") as f:
            f.write(r.read())
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump({"durationSec": dur, "voice": voice, "text": text}, f)
    return f"/cache/tts/{wav_name}", round(dur, 2)


def _salvage_truncated_json(txt):
    """Salvage a truncated LLM JSON object: keep complete top-level array items, close brackets."""
    # Find the last complete object inside the "parts" array
    idx = txt.find('"parts"')
    if idx == -1:
        return None
    arr_start = txt.find("[", idx)
    if arr_start == -1:
        return None
    # Scan forward tracking depth & strings to find complete {...} items
    items, depth, in_str, esc, item_start = [], 0, False, False, -1
    i = arr_start + 1
    n = len(txt)
    while i < n:
        c = txt[i]
        if in_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
        else:
            if c == '"':
                in_str = True
            elif c == "{":
                if depth == 0:
                    item_start = i
                depth += 1
            elif c == "}":
                depth -= 1
                if depth == 0 and item_start != -1:
                    items.append(txt[item_start:i + 1])
                    item_start = -1
            elif c == "]" and depth == 0:
                break  # array closed cleanly
        i += 1
    if not items:
        return None
    # Rebuild: head (everything before parts array) + complete items + close
    head = txt[:arr_start + 1]
    rebuilt = head + ",".join(items) + "]}"
    try:
        return json.loads(rebuilt)
    except json.JSONDecodeError:
        return None


def _extract_json(raw):
    raw = re.sub(r"<think>.*?</think>", "", str(raw or ""), flags=re.S).strip()
    start, end = raw.find("{"), raw.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise ValueError("No JSON object found in LLM response")
    txt = raw[start:end + 1]
    try:
        return json.loads(txt)
    except json.JSONDecodeError:
        # Clean common LLM JSON issues: trailing commas & stray control chars
        cleaned = re.sub(r",\s*([}\]])", r"\1", txt)
        cleaned = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", " ", cleaned)
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            # Truncated output (hit max_tokens mid-array): salvage complete parts
            salvaged = _salvage_truncated_json(txt)
            if salvaged is not None:
                return salvaged
            try:
                with open(os.path.join(ROOT, "cache", "last_bad_json.txt"), "w", encoding="utf-8") as f:
                    f.write(txt)
            except Exception:
                pass
            raise


def save_episode_json(ep):
    slug = re.sub(r"[^a-z0-9]+", "_", str(ep.get("title") or "episode").lower()).strip("_")[:42] or "episode"
    ep_id = ep.get("id") or f"{slug}_{time.strftime('%H%M%S')}"
    ep["id"] = ep_id
    ep["savedAt"] = time.time()
    with open(os.path.join(EPISODES_DIR, f"{ep_id}.json"), "w", encoding="utf-8") as f:
        json.dump(ep, f, indent=2)
    return ep


def list_saved_episodes():
    out = []
    for fname in os.listdir(EPISODES_DIR):
        if fname.lower().endswith(".json"):
            try:
                d = json.load(open(os.path.join(EPISODES_DIR, fname), "r", encoding="utf-8"))
                out.append({
                    "id": d.get("id", os.path.splitext(fname)[0]),
                    "title": d.get("title", fname),
                    "scenes": len(d.get("scenes") or []),
                    "savedAt": d.get("savedAt", 0),
                })
            except Exception:
                pass
    out.sort(key=lambda x: x.get("savedAt", 0), reverse=True)
    return out


SERIES_CHAR_KEYS = (
    "id", "name", "isDog", "isDino", "isKnight", "scale", "hasCape", "capeColor",
    "shirtColor", "pantsColor", "skinColor", "hairColor", "headbandColor",
    "robe", "beard", "hat", "glasses", "backpack", "prop", "voice", "floatY",
)


def list_series_bibles():
    out = []
    for fname in sorted(os.listdir(SERIES_DIR)):
        if fname.lower().endswith(".json"):
            try:
                d = json.load(open(os.path.join(SERIES_DIR, fname), "r", encoding="utf-8"))
                out.append({
                    "id": d.get("id", os.path.splitext(fname)[0]),
                    "name": d.get("name", fname),
                    "characters": d.get("characters") or [],
                    "updatedAt": d.get("updatedAt", 0),
                })
            except Exception:
                pass
    out.sort(key=lambda x: x.get("updatedAt", 0), reverse=True)
    return out


def load_series_bible(series_id):
    sid = re.sub(r"[^a-zA-Z0-9_-]", "", str(series_id or "")).lower()
    if not sid:
        return None
    p = os.path.join(SERIES_DIR, f"{sid}.json")
    if not os.path.isfile(p):
        return None
    try:
        return json.load(open(p, "r", encoding="utf-8"))
    except Exception:
        return None


def save_series_bible(name, characters=None, series_id=""):
    sid = re.sub(r"[^a-z0-9_-]+", "_", str(series_id or name or "series").lower()).strip("_")[:40] or "series"
    existing = load_series_bible(sid) or {"id": sid, "name": name or sid, "characters": []}
    if name:
        existing["name"] = str(name).strip()
    if characters is not None:
        existing["characters"] = characters
    existing["updatedAt"] = time.time()
    with open(os.path.join(SERIES_DIR, f"{sid}.json"), "w", encoding="utf-8") as f:
        json.dump(existing, f, indent=2)
    return existing


def merge_episode_into_series(series_id, ep):
    bible = load_series_bible(series_id)
    if not bible:
        return None
    cast_map = {str(c.get("id", "")).lower(): c for c in (bible.get("characters") or []) if c.get("id")}
    for sc in ep.get("scenes") or []:
        for c in sc.get("characters") or []:
            cid = str(c.get("id") or "").strip().lower()
            if not cid or cid == "narrator":
                continue
            if cid not in cast_map:
                clean = {k: c[k] for k in SERIES_CHAR_KEYS if k in c}
                clean["id"] = cid
                cast_map[cid] = clean
    bible["characters"] = list(cast_map.values())
    bible["updatedAt"] = time.time()
    with open(os.path.join(SERIES_DIR, f"{bible['id']}.json"), "w", encoding="utf-8") as f:
        json.dump(bible, f, indent=2)
    return bible


def load_custom_objects():
    out = {}
    for fname in sorted(os.listdir(OBJECTS_DIR)):
        if fname.lower().endswith(".json"):
            try:
                d = json.load(open(os.path.join(OBJECTS_DIR, fname), "r", encoding="utf-8"))
                slug = os.path.splitext(fname)[0].lower()
                out[slug] = d
            except Exception:
                pass
    return out


def forge_procedural_object(name, description):
    """Use Qwen4-35B to design a reusable 3D procedural object out of Three.js primitives and save to objects/."""
    slug = re.sub(r"[^a-z0-9]+", "_", str(name or "custom_obj").lower()).strip("_")[:40] or "custom_obj"
    system = (
        "You are an expert Three.js procedural 3D artist. Build a crisp, recognizable, well-proportioned 3D object "
        "centered at (0, 0, 0) facing +Z, using 6 to 16 geometric primitives.\n"
        "Available shapes and their `size` arrays:\n"
        "- box: [width, height, depth]\n"
        "- sphere: [radius]\n"
        "- cylinder: [radiusTop, radiusBottom, height]\n"
        "- cone: [radius, height]\n"
        "- torus: [radius, tubeRadius]\n"
        "- capsule: [radius, length]\n"
        "Respond ONLY with valid JSON:\n"
        "{\n"
        '  "name": "Friendly Name",\n'
        '  "parts": [\n'
        '    {"shape": "cylinder", "size": [0.5, 0.8, 3.0], "pos": [0, 0, 0], "rot": [1.57, 0, 0], "color": "#cbd5e1", "metal": 0.6, "rough": 0.35, "emissive": "#000000"}\n'
        "  ]\n"
        "}"
    )
    payload = {
        "model": get_llm_model(),
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": f"Object name: {name}\nDescription: {description}"},
        ],
        "response_format": {"type": "json_object"},
        "chat_template_kwargs": {"enable_thinking": False},
        "max_tokens": 2500,
        "temperature": 0.55,
    }
    res = http_json(LLM_URL, payload=payload, timeout=120)
    obj = _extract_json(res["choices"][0]["message"]["content"])
    obj["id"] = slug
    obj["name"] = str(obj.get("name") or name).strip()
    obj["description"] = description
    with open(os.path.join(OBJECTS_DIR, f"{slug}.json"), "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2)
    return obj


def _director_rules(voices):
    custom_objs = list(load_custom_objects().keys())
    all_kits = list(BUILTIN_KIT_NAMES) + custom_objs
    return (
        "3D STAGE VOCABULARY:\n"
        f"- Worlds: {', '.join(VALID_WORLDS)}\n"
        "- Coordinates: X in [-12, 12], Z in [-12, 12] (deep_space allows wider [-25, 25]).\n"
        f"- Animatable 3D Vehicles/Objects (`vehicles` array): each item {{id, kit: one of [{', '.join(all_kits)}] OR custom inline `parts: [...]`, x, y, z, rotY, scale, color, trimColor, glowColor}}. Animate vehicles inside beat `actions` with `moveTo: [x,y,z]` (or `[x,z]`), `lookAt`, `bank`!\n"
        "- Custom static `props` array: spawn extra objects using kit names, simple boxes, OR readable 3D signs (`{\"kind\": \"sign\", \"text\": \"STARBUCKS COFFEE\", \"x\": 3.5, \"y\": 2.6, \"z\": -3.5, \"color\": \"#14532d\", \"textColor\": \"#ffffff\", \"w\": 3.6, \"h\": 1.1}`) so scenery visually tells jokes!\n"
        "- Character anims: idle, walk, run, wave, point, jump, kick, sword_swing, sweep, bow, sit, shocked, bark.\n"
        "- Emotions: neutral, happy, angry, shocked, smug.\n"
        "- Character costumes (optional fields on each character): `robe`: true (flowing cultivation/wizard robe), `beard`: 'none'|'short'|'long', `hat`: 'none'|'cap'|'tophat'|'wizard'|'straw', `glasses`: true, `backpack`: true, `hasCape`: true, `isKnight`: true.\n"
        "- Held props (`prop`): none, broom, glowing_sword, coffee, staff, phone, mug, blaster, scroll.\n"
        "- Beat VFX (`vfx`): '', 'qi_burst', 'sparks', 'electricity', 'dust', 'explosion'.\n"
        "- Beat SFX (`sfx`, optional): '', 'whoosh', 'zap', 'boom', 'qi', 'spark', 'pop', 'bark', 'bell', 'chime' (VFX, pops, footsteps & sword swings also auto-trigger SFX!).\n"
        "- Beat `popup`: optional short comic badge floating above a character's head (e.g. '!', '?', 'Alchemy?!', '⚡') with `popupTarget` (character id).\n"
        "- Beat `isThought`: set `true` for a character's inner monologue (spoken in their voice without moving their lips).\n"
        "- Camera modes: 'follow', 'closeup', 'ots' (over-the-shoulder with `overTarget`), 'twoshot' (with `target2`), 'crane', 'orbit', 'cut'.\n"
        "- Beat `lighting`: 'normal', 'red_alert', 'golden', 'storm'.\n"
        "- Music tracks: 'xianxia_action', 'epic_action', 'adventure_fantasy', 'drama_emotional', 'noir_mystery', 'upbeat_comedy', 'none'.\n"
        f"- Voices: {', '.join(voices[:16])}\n"
    )


def generate_voxel_scene(prompt, world="maple_street"):
    voices = fetch_voices()
    system = (
        "You are an acclaimed 3D Voxel / Lego-style Machinima Director.\n"
        "STRICT RULES:\n"
        "- WYSIWYG CINEMA: NO NARRATOR! Tell the story purely through 3D movement, props, emotions, VFX, and natural dialogue.\n"
        "- Use smooth CONTINUOUS cameras (`follow` tracking moving characters, then `closeup` or `orbit`).\n"
        + _director_rules(voices) +
        "\nRespond ONLY with valid JSON matching this schema:\n"
        "{\n"
        '  "title": "Short punchy title",\n'
        '  "musicTrack": "upbeat_comedy",\n'
        '  "scenes": [\n'
        "    {\n"
        '      "title": "Scene title",\n'
        '      "world": "maple_street",\n'
        '      "props": [],\n'
        '      "characters": [\n'
        '        {"id": "steve", "name": "Steve", "isDog": false, "shirtColor": "#2b59c3", "pantsColor": "#3b4252", "skinColor": "#f1c27d", "hairColor": "#3b2314", "headbandColor": "", "prop": "none", "leashTo": "", "voice": "am_adam", "x": -6, "z": 0, "rotY": 1.57}\n'
        "      ],\n"
        '      "beats": [\n'
        "        {\n"
        '          "durationSec": 3.0,\n'
        '          "camera": {"mode": "follow", "target": "steve", "offset": [0, 3.2, 7.5], "lookOffset": [0, 1.3, 0]},\n'
        '          "actions": [{"char": "steve", "moveTo": [0, 0], "lookAt": [2, 0], "anim": "walk", "emotion": "happy"}],\n'
        '          "speaker": "steve",\n'
        '          "dialogue": "Natural spoken line (or empty for pure action)",\n'
        '          "vfx": "",\n'
        '          "vfxTarget": "steve"\n'
        "        }\n"
        "      ]\n"
        "    }\n"
        "  ]\n"
        "}\n"
        "Write 1 rich scene with 6 to 9 flowing beats (~20-30s total)."
    )
    payload = {
        "model": get_llm_model(),
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": f"World: {world}\nStory Idea: {prompt}"},
        ],
        "response_format": {"type": "json_object"},
        "chat_template_kwargs": {"enable_thinking": False},
        "max_tokens": 5000,
        "temperature": 0.72,
    }
    res = http_json(LLM_URL, payload=payload, timeout=180)
    ep = _extract_json(res["choices"][0]["message"]["content"])
    for sc in ep.get("scenes") or []:
        if sc.get("world") not in VALID_WORLDS:
            sc["world"] = world
    return ep


BUILD_SHAPES = ("box", "cylinder")
BUILD_TEX = ("wood", "stone", "brick", "metal", "leaves", "grass", "marble")
BUILD_CATEGORIES = ("ground", "structure", "roof", "detail", "npc", "creature")
BUILD_SFX = ("pop", "spark", "whoosh", "boom", "chime")
BUILD_MAX_PARTS = 140


def _clamp(v, lo, hi):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return None
    return max(lo, min(hi, v))


def _validate_build_parts(raw_parts):
    """Drop malformed parts, clamp coordinates/dimensions, and cap the part count."""
    out = []
    for p in raw_parts if isinstance(raw_parts, list) else []:
        if not isinstance(p, dict):
            continue
        shape = str(p.get("shape") or "box").strip().lower()
        if shape not in BUILD_SHAPES:
            continue
        w = _clamp(p.get("w"), 0.05, 40)
        h = _clamp(p.get("h"), 0.05, 40)
        d = _clamp(p.get("d"), 0.05, 40)
        if w is None or h is None or d is None:
            continue
        x = _clamp(p.get("x"), -20, 20)
        y = _clamp(p.get("y"), 0, 30)
        z = _clamp(p.get("z"), -16, 8)
        if x is None or y is None or z is None:
            continue
        tex = str(p.get("tex") or "").strip().lower()
        if tex not in BUILD_TEX:
            tex = ""
        category = str(p.get("category") or "structure").strip().lower()
        if category not in BUILD_CATEGORIES:
            category = "structure"
        sfx = str(p.get("sfx") or "").strip().lower()
        if sfx not in BUILD_SFX:
            sfx = ""
        color = str(p.get("color") or "#8b5a2b").strip()
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
            color = "#8b5a2b"
        rot_y = _clamp(p.get("rotY"), -6.29, 6.29)
        if rot_y is None:
            rot_y = 0.0
        group = re.sub(r"[^a-zA-Z0-9_-]", "", str(p.get("group") or ""))[:32]
        out.append({
            "shape": shape, "w": round(w, 3), "h": round(h, 3), "d": round(d, 3),
            "color": color, "tex": tex, "x": round(x, 3), "y": round(y, 3), "z": round(z, 3),
            "rotY": round(rot_y, 3), "category": category, "sfx": sfx, "group": group,
        })
        if len(out) >= BUILD_MAX_PARTS:
            break
    return out


def generate_build_script(prompt, world="farmstead"):
    """Turn a scene description into an ordered voxel build script via Qwen."""
    system = (
        "You are a voxel construction director. Convert a scene description into an ordered BUILD SCRIPT of voxel parts "
        "that a stop-motion assembler will place one by one.\n"
        "Respond ONLY with valid JSON matching this schema:\n"
        "{\n"
        '  "title": "short title",\n'
        '  "world": "one of: ' + ", ".join(VALID_WORLDS) + '",\n'
        '  "parts": [\n'
        '    {"shape":"box","w":2.0,"h":1.0,"d":2.0,"color":"#8b5a2b","tex":"wood","x":0,"y":0.5,"z":0,"rotY":0,"category":"structure","sfx":"pop","group":"keep_wall_1"}\n'
        "  ]\n"
        "}\n"
        "PART RULES:\n"
        '- shape: "box" or "cylinder". w/h/d are FULL dimensions (not half-extents).\n'
        "- y is the CENTER height of the part (a box standing on the ground has y = h/2).\n"
        '- tex: one of wood|stone|brick|metal|leaves|grass|marble or "" (no texture).\n'
        "- category: ground | structure | roof | detail | npc | creature.\n"
        '- sfx: pop|spark|whoosh|boom|chime or "" — pick the sound that fits each part.\n'
        "- ORDER IS CRITICAL: list parts in assembly order — ground/foundation first, then walls/structure bottom-to-top, "
        "then roofs, then details (doors, windows, banners, fences), then npc, then creature LAST.\n"
        "- 50-140 parts total. Coordinates within x:-20..20, z:-16..8.\n"
        '- Groups: parts sharing a "group" id animate together (e.g. one wall, one tower, one character).\n'
        "- npc = humanoid characters (guards, kings, villagers). creature = large beasts (dragon, troll, giant) — "
        "these get MANY parts (10-30) so they visibly assemble.\n"
        '- world: pick the background environment that fits the scene contextually (default "farmstead" is fine).\n'
    )
    payload = {
        "model": get_llm_model(),
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": f"Scene description: {prompt}"},
        ],
        "response_format": {"type": "json_object"},
        "chat_template_kwargs": {"enable_thinking": False},
        "max_tokens": 16000,
        "temperature": 0.6,
    }
    res = http_json(LLM_URL, payload=payload, timeout=300)
    script = _extract_json(res["choices"][0]["message"]["content"])
    if script.get("world") not in VALID_WORLDS:
        script["world"] = world if world in VALID_WORLDS else "farmstead"
    script["title"] = str(script.get("title") or "Build").strip()[:60]
    script["prompt"] = str(prompt).strip()[:500]
    script["parts"] = _validate_build_parts(script.get("parts"))
    if not script["parts"]:
        raise ValueError("LLM returned no valid build parts")
    return script


def save_build_json(script):
    slug = re.sub(r"[^a-z0-9]+", "_", str(script.get("title") or "build").lower()).strip("_")[:42] or "build"
    build_id = script.get("id") or f"{slug}_{time.strftime('%H%M%S')}"
    script["id"] = build_id
    script["savedAt"] = time.time()
    with open(os.path.join(BUILDS_DIR, f"{build_id}.json"), "w", encoding="utf-8") as f:
        json.dump(script, f, indent=2)
    return script


def list_saved_builds():
    out = []
    for fname in os.listdir(BUILDS_DIR):
        if fname.lower().endswith(".json"):
            try:
                d = json.load(open(os.path.join(BUILDS_DIR, fname), "r", encoding="utf-8"))
                out.append({
                    "id": d.get("id", os.path.splitext(fname)[0]),
                    "title": d.get("title", fname),
                    "parts": len(d.get("parts") or []),
                    "savedAt": d.get("savedAt", 0),
                })
            except Exception:
                pass
    out.sort(key=lambda x: x.get("savedAt", 0), reverse=True)
    return out


def load_build(build_id):
    bid = re.sub(r"[^a-zA-Z0-9_-]", "", str(build_id or ""))
    if not bid:
        return None
    p = os.path.join(BUILDS_DIR, f"{bid}.json")
    if not os.path.isfile(p):
        return None
    try:
        return json.load(open(p, "r", encoding="utf-8"))
    except Exception:
        return None


def is_valid_world(name):
    """True if name is a built-in world or a saved custom world."""
    name = str(name or "")
    return name in VALID_WORLDS or load_world(name) is not None


def generate_world(description):
    """Turn a world description into a full voxel world (sky/fog/sun + ordered parts) via Qwen."""
    system = (
        "You are a voxel world designer. Convert a world description into a COMPLETE voxel world: "
        "sky/lighting settings plus an ordered list of voxel parts that a stop-motion assembler will place one by one.\n"
        "Respond ONLY with valid JSON matching this schema:\n"
        "{\n"
        '  "title": "short world name",\n'
        '  "sky": "#8ecae6", "fogColor": "#8ecae6", "fogNear": 26, "fogFar": 70,\n'
        '  "sunColor": "#ffe5b4", "sunIntensity": 1.45,\n'
        '  "parts": [\n'
        '    {"shape":"box","w":2.0,"h":1.0,"d":2.0,"color":"#8b5a2b","tex":"wood","x":0,"y":0.5,"z":0,"rotY":0,"category":"structure","sfx":"pop","group":"keep_wall_1"}\n'
        "  ]\n"
        "}\n"
        "WORLD RULES:\n"
        '- shape: "box" or "cylinder". w/h/d are FULL dimensions (not half-extents).\n'
        "- y is the CENTER height of the part (a box standing on the ground has y = h/2).\n"
        '- tex: one of wood|stone|brick|metal|leaves|grass|marble or "" (no texture).\n'
        "- category: ground | structure | roof | detail | npc.\n"
        '- sfx: pop|spark|whoosh|boom|chime or "" — pick the sound that fits each part.\n'
        "- ORDER IS CRITICAL (the world assembles in this order): ground/foundation FIRST, then large structures "
        "bottom-to-top, then roofs, then details (doors, windows, fences, lamps, signs), then npc characters LAST.\n"
        "- 80-200 parts total. Coordinates within x:-20..20, z:-16..8. The world must feel COMPLETE and walkable: "
        "ground, buildings/terrain, foliage, props, lighting fixtures.\n"
        '- Groups: parts sharing a "group" id animate together (e.g. one house, one tree, one character).\n'
        "- sky/fogColor are hex colors matching the mood (night, dusk, sunny, space...). fogNear/fogFar 20-80. "
        "sunColor hex, sunIntensity 0.3-2.0.\n"
        "- npc = humanoid characters placed in the world (shopkeepers, villagers) — give them MANY parts (8-20) "
        "so they visibly assemble.\n"
    )
    payload = {
        "model": get_llm_model(),
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": f"World description: {description}"},
        ],
        "response_format": {"type": "json_object"},
        "chat_template_kwargs": {"enable_thinking": False},
        "max_tokens": 16000,
        "temperature": 0.6,
    }
    res = http_json(LLM_URL, payload=payload, timeout=300)
    world = _extract_json(res["choices"][0]["message"]["content"])
    world["title"] = str(world.get("title") or "Custom World").strip()[:60]
    world["description"] = str(description).strip()[:500]
    world["sky"] = re.sub(r"[^#0-9a-fA-F]", "", str(world.get("sky") or ""))[:7] or "#8ecae6"
    world["fogColor"] = re.sub(r"[^#0-9a-fA-F]", "", str(world.get("fogColor") or ""))[:7] or world["sky"]
    world["fogNear"] = _clamp(world.get("fogNear"), 15, 90) or 26.0
    world["fogFar"] = _clamp(world.get("fogFar"), 40, 120) or 70.0
    world["sunColor"] = re.sub(r"[^#0-9a-fA-F]", "", str(world.get("sunColor") or ""))[:7] or "#ffe5b4"
    world["sunIntensity"] = _clamp(world.get("sunIntensity"), 0.2, 2.5) or 1.45
    world["parts"] = _validate_build_parts(world.get("parts"))
    if not world["parts"]:
        raise ValueError("LLM returned no valid world parts")
    return world


def save_world_json(world):
    slug = re.sub(r"[^a-z0-9]+", "_", str(world.get("title") or "world").lower()).strip("_")[:42] or "world"
    world_id = world.get("id") or f"{slug}_{time.strftime('%H%M%S')}"
    world["id"] = world_id
    world["savedAt"] = time.time()
    with open(os.path.join(WORLDS_DIR, f"{world_id}.json"), "w", encoding="utf-8") as f:
        json.dump(world, f, indent=2)
    return world


def list_saved_worlds():
    out = []
    for fname in os.listdir(WORLDS_DIR):
        if fname.lower().endswith(".json"):
            try:
                d = json.load(open(os.path.join(WORLDS_DIR, fname), "r", encoding="utf-8"))
                out.append(d)
            except Exception:
                pass
    out.sort(key=lambda x: x.get("savedAt", 0), reverse=True)
    return out


def load_world(world_id):
    wid = re.sub(r"[^a-zA-Z0-9_-]", "", str(world_id or ""))
    if not wid:
        return None
    p = os.path.join(WORLDS_DIR, f"{wid}.json")
    if not os.path.isfile(p):
        return None
    try:
        return json.load(open(p, "r", encoding="utf-8"))
    except Exception:
        return None


def _validate_story_moves(raw_moves):
    """Validate optional beat moves: group id, from/to coords, style, duration."""
    out = []
    for m in raw_moves if isinstance(raw_moves, list) else []:
        if not isinstance(m, dict):
            continue
        group = re.sub(r"[^a-zA-Z0-9_-]", "", str(m.get("group") or ""))[:32]
        if not group:
            continue
        frm, to = m.get("from"), m.get("to")
        if not (isinstance(frm, (list, tuple)) and len(frm) >= 2 and isinstance(to, (list, tuple)) and len(to) >= 2):
            continue
        fx = _clamp(frm[0], -20, 20); fz = _clamp(frm[1], -16, 8)
        tx = _clamp(to[0], -20, 20); tz = _clamp(to[1], -16, 8)
        if None in (fx, fz, tx, tz):
            continue
        style = str(m.get("style") or "walk").strip().lower()
        if style not in ("walk", "ride", "fly"):
            style = "walk"
        dur = _clamp(m.get("duration"), 2, 20) or 6.0
        out.append({
            "group": group,
            "from": [round(fx, 2), round(fz, 2)],
            "to": [round(tx, 2), round(tz, 2)],
            "style": style,
            "duration": round(float(dur), 1),
        })
        if len(out) >= 4:
            break
    return out


def generate_story_beats(story, world="farmstead"):
    """Split a 'Lego Story Time' story into narration beats, each with DELTA build parts."""
    all_worlds = list(VALID_WORLDS) + [w.get("id") for w in list_saved_worlds() if w.get("id")]
    system = (
        "You are a LEGO story-time showrunner. Split the story into 3-8 sequential BEATS. "
        "Each beat has a narration line (read aloud by a storyteller) and a DELTA BUILD SCRIPT: "
        "ONLY the NEW voxel parts that beat introduces.\n"
        "Respond ONLY with valid JSON matching this schema:\n"
        "{\n"
        '  "title": "short story title",\n'
        '  "world": "one of: ' + ", ".join(all_worlds) + '",\n'
        '  "beats": [\n'
        '    {"scene": "The Castle", "world": "farmstead", "narration": "Once upon a time there was a princess in a castle.",\n'
        '     "parts": [\n'
        '       {"shape":"box","w":2.0,"h":1.0,"d":2.0,"color":"#8b5a2b","tex":"wood","x":0,"y":0.5,"z":0,"rotY":0,"category":"structure","sfx":"pop","group":"keep_wall_1"}\n'
        '     ],\n'
        '     "moves": [{"group": "prince_and_horse", "from": [16, 6], "to": [2, 2], "style": "ride", "duration": 8}]\n'
        "    ]}\n"
        "  ]\n"
        "}\n"
        "PART RULES:\n"
        '- shape: "box" or "cylinder". w/h/d are FULL dimensions (not half-extents).\n'
        "- y is the CENTER height of the part (a box standing on the ground has y = h/2).\n"
        '- tex: one of wood|stone|brick|metal|leaves|grass|marble or "" (no texture).\n'
        "- category: ground | structure | roof | detail | npc | creature.\n"
        '- sfx: pop|spark|whoosh|boom|chime or "" — pick the sound that fits each part.\n'
        "- ORDER IS CRITICAL within a beat: structure bottom-to-top, then roofs, then details, then npc, then creature LAST.\n"
        "- Coordinates within x:-20..20, z:-16..8. Leave the center-front area (x:-4..4, z:2..8) open for the camera.\n"
        '- Groups: parts sharing a "group" id animate together (e.g. one wall, one tower, one character).\n'
        "- npc = humanoid characters (princess, prince, knight). creature = large beasts (dragon, horse is npc-scale).\n"
        "DELTA RULES (CRITICAL):\n"
        "- The world environment (ground, sky, trees, etc.) is built automatically — NEVER include ground planes, grass, or scenery in parts.\n"
        "- Beat 1 builds the establishing scene (e.g. the castle): 40-100 parts.\n"
        "- Later beats add ONLY what is new (a character, an animal, a prop): 10-50 parts each.\n"
        "- Place new parts in EMPTY space so they don't overlap earlier beats' structures.\n"
        "- CHARACTER CONSISTENCY: once a character appears, describe them with the SAME colors in every later beat "
        "(e.g. princess = pink dress #ec4899, blonde hair #fbbf24).\n"
        "- GROUP ID RULE (CRITICAL): a recurring character ALWAYS keeps the EXACT SAME group id in every beat — "
        "e.g. always \"pig1\", never \"pig1_crafting\" or \"pig1_fleeing\". When a character does something new, "
        "rebuild them under the same group id at their new position. Never invent suffixed group names for the same character. "
        "If two characters appear together, give each their own stable group id (pig1, pig2) — never a combined id like \"pig1_pig2\".\n"
        "- narration: 1-2 warm storybook sentences, past tense, no speaker labels.\n"
        "SCENE RULES (for longer stories with multiple locations):\n"
        '- Each beat has a "scene" (short human-readable location name, e.g. "The Castle", "The Market Square", "The Dragon\'s Cave") and a "world" (one of the valid environments).\n'
        "- Consecutive beats with the SAME scene name stay in the same environment (no transition).\n"
        "- When the story moves to a NEW location, give that beat a NEW scene name and a fitting \"world\" environment.\n"
        "- A story can have 1-4 scenes. Do not over-fragment — group beats that happen in the same place.\n"
        "- When a scene changes, the new beat's parts should RE-ESTABLISH the characters present in that scene (same colors as before), since the stage is rebuilt.\n"
        "- The narration should naturally signal the transition (e.g. \"And so the princess traveled to the busy market town...\").\n"
        "- For a single-location story, just use one scene name for all beats (the default \"farmstead\" world is fine).\n"
        "MOVES RULES (optional but encouraged):\n"
        '- Add a "moves" array to a beat when the narration describes something MOVING (riding up, walking over, flying overhead, running toward).\n'
        '- Each move: {"group": "<exact group id of parts built in THIS beat>", "from": [x, z], "to": [x, z], "style": "walk|ride|fly", "duration": 4-12}.\n'
        "- The group MUST match a group you assigned to parts in the same beat (the character/creature assembles, then moves).\n"
        "- from/to are ground coordinates within x:-20..20, z:-16..8. Start moves at the scene edge, end near the action.\n"
        "- style: walk = characters, ride = mounted characters (prince on horse), fly = birds/dragons/bugs (they arc upward).\n"
        "- Only add moves when the story actually describes motion — do not invent movement.\n"
    )
    payload = {
        "model": get_llm_model(),
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": f"Story: {story}"},
        ],
        "response_format": {"type": "json_object"},
        "chat_template_kwargs": {"enable_thinking": False},
        "max_tokens": 16000,
        "temperature": 0.6,
    }
    res = http_json(LLM_URL, payload=payload, timeout=300)
    data = _extract_json(res["choices"][0]["message"]["content"])
    if not is_valid_world(data.get("world")):
        data["world"] = world if is_valid_world(world) else "farmstead"
    data["title"] = str(data.get("title") or "Lego Story Time").strip()[:60]
    data["story"] = str(story).strip()[:1000]
    beats = []
    default_world = data.get("world") if is_valid_world(data.get("world")) else (world if is_valid_world(world) else "farmstead")
    for b in (data.get("beats") if isinstance(data.get("beats"), list) else []):
        if not isinstance(b, dict):
            continue
        narration = str(b.get("narration") or "").strip()[:300]
        parts = _validate_build_parts(b.get("parts"))
        if narration and parts:
            beat = {"narration": narration, "parts": parts}
            scene = re.sub(r"[^a-zA-Z0-9 '-]", "", str(b.get("scene") or "")).strip()[:40]
            if scene:
                beat["scene"] = scene
            beat_world = b.get("world")
            if not is_valid_world(beat_world):
                beat_world = default_world
            beat["world"] = beat_world
            moves = _validate_story_moves(b.get("moves"))
            if moves:
                beat["moves"] = moves
            beats.append(beat)
    data["beats"] = beats
    if not beats:
        raise ValueError("LLM returned no valid story beats")
    return data


def save_story_json(story):
    slug = re.sub(r"[^a-z0-9]+", "_", str(story.get("title") or "story").lower()).strip("_")[:42] or "story"
    story_id = story.get("id") or f"{slug}_{time.strftime('%H%M%S')}"
    story["id"] = story_id
    story["savedAt"] = time.time()
    with open(os.path.join(STORYTIME_DIR, f"{story_id}.json"), "w", encoding="utf-8") as f:
        json.dump(story, f, indent=2)
    return story


def list_saved_stories():
    out = []
    for fname in os.listdir(STORYTIME_DIR):
        if fname.lower().endswith(".json"):
            try:
                d = json.load(open(os.path.join(STORYTIME_DIR, fname), "r", encoding="utf-8"))
                beats = d.get("beats") or []
                out.append({
                    "id": d.get("id", os.path.splitext(fname)[0]),
                    "title": d.get("title", fname),
                    "beats": len(beats),
                    "savedAt": d.get("savedAt", 0),
                })
            except Exception:
                pass
    out.sort(key=lambda x: x.get("savedAt", 0), reverse=True)
    return out


def load_story(story_id):
    sid = re.sub(r"[^a-zA-Z0-9_-]", "", str(story_id or ""))
    if not sid:
        return None
    p = os.path.join(STORYTIME_DIR, f"{sid}.json")
    if not os.path.isfile(p):
        return None
    try:
        return json.load(open(p, "r", encoding="utf-8"))
    except Exception:
        return None


def adapt_chapter_to_voxel_episode(chapter_text, narration="sparse", series_id=""):
    voices = fetch_voices()
    bible = load_series_bible(series_id) if series_id else None
    bible_rule = ""
    if bible and bible.get("characters"):
        bible_rule = (
            f"- SERIES BIBLE ('{bible.get('name')}'): Whenever any of these recurring characters appear, REUSE their EXACT id, voice, colors, and costume fields verbatim:\n"
            + json.dumps(bible["characters"], indent=None) + "\n"
        )
    if narration == "full":
        narr_rule = (
            "- STORYBOOK FULL NARRATOR (REQUIRED): Use `\"speaker\": \"narrator\"` on roughly 40-50% of beats—including the opening beat of every scene, key action descriptions, and punchlines—weaving smoothly between character dialogue and inner thoughts (`\"isThought\": true`). NEVER leave a beat with empty dialogue!\n"
        )
        example_beat = (
            '        {\n'
            '          "durationSec": 3.5,\n'
            '          "camera": {"mode": "orbit", "target": "wei", "offset": [0, 3.2, 7.5], "lookOffset": [0, 1.4, 0]},\n'
            '          "actions": [{"char": "wei", "moveTo": [0, 0], "lookAt": [3.5, -3.5], "anim": "walk", "emotion": "shocked"}],\n'
            '          "speaker": "narrator",\n'
            '          "dialogue": "A crisp witty narrator line setting up the scene or delivering the author\'s best prose.",\n'
            '          "popup": "Alchemy?!",\n'
            '          "popupTarget": "wei",\n'
            '          "vfx": "",\n'
            '          "vfxTarget": "wei"\n'
            '        }\n'
        )
    elif narration == "cinematic":
        narr_rule = (
            "- CINEMATIC (NO NARRATOR): Do NOT use 'narrator'. Tell the story 100% through 3D acting, readable `sign` props, comic `popup` badges, character dialogue, AND character inner thoughts (`\"speaker\": \"wei\", \"isThought\": true`) so the viewer never misses a joke or plot beat!\n"
        )
        example_beat = (
            '        {\n'
            '          "durationSec": 3.2,\n'
            '          "camera": {"mode": "closeup", "target": "wei"},\n'
            '          "actions": [{"char": "wei", "moveTo": [0, 0], "lookAt": [3.5, -3.5], "anim": "idle", "emotion": "smug"}],\n'
            '          "speaker": "wei",\n'
            '          "isThought": true,\n'
            '          "dialogue": "Alchemy. They are brewing potions. Finally, a trade I understand.",\n'
            '          "popup": "!",\n'
            '          "popupTarget": "wei",\n'
            '          "vfx": "",\n'
            '          "vfxTarget": "wei"\n'
            '        }\n'
        )
    else:
        narr_rule = (
            "- SPARSE COMEDY NARRATOR (REQUIRED): You MUST include 4 to 6 beats with `\"speaker\": \"narrator\"` across the episode—specifically: (1) the opening beat of Scene 1 to establish the premise, (2) the opening beat of each new scene transition, and (3) the 2-3 funniest prose observations/punchlines! Use character dialogue and `\"isThought\": true` inner monologue for the rest. Avoid silent empty beats (`\"\"`)—every beat should either have dialogue, an inner thought, or a crisp narrator line!\n"
        )
        example_beat = (
            '        {\n'
            '          "durationSec": 3.4,\n'
            '          "camera": {"mode": "follow", "target": "wei", "offset": [0, 3.0, 6.8], "lookOffset": [0, 1.4, 0]},\n'
            '          "actions": [{"char": "wei", "moveTo": [0, 0], "lookAt": [3.5, -3.5], "anim": "walk", "emotion": "shocked"}],\n'
            '          "speaker": "narrator",\n'
            '          "dialogue": "Grandmaster Wei squinted at the glowing green storefront, convinced he had found a rival alchemy sect.",\n'
            '          "popup": "?",\n'
            '          "popupTarget": "wei",\n'
            '          "vfx": "",\n'
            '          "vfxTarget": "wei"\n'
            '        },\n'
            '        {\n'
            '          "durationSec": 3.0,\n'
            '          "camera": {"mode": "closeup", "target": "wei"},\n'
            '          "actions": [{"char": "wei", "moveTo": [1.0, 0], "lookAt": [3.5, -3.5], "anim": "point", "emotion": "smug"}],\n'
            '          "speaker": "wei",\n'
            '          "isThought": true,\n'
            '          "dialogue": "Alchemy. They are brewing potions. Finally, a trade I understand.",\n'
            '          "vfx": "",\n'
            '          "vfxTarget": "wei"\n'
            '        }\n'
        )

    system = (
        "You are an acclaimed 3D Voxel / Lego-style Machinima Showrunner adapting a book chapter into a multi-scene 3D animated episode.\n"
        "CRITICAL RULES:\n"
        "1. PRESERVE THE AUTHOR'S EXACT BEST DIALOGUE, INNER THOUGHTS, AND JOKES! Use single quotes ('...') for any quotes inside dialogue—NEVER put unescaped double quotes inside JSON strings.\n"
        "2. Create 2 to 3 continuous 3D scenes (changing `world` when the location changes—e.g. `maple_street` -> `voxel_city`, or `basement` -> `jade_arena`), 5 to 7 beats per scene (compact, well-paced).\n"
        "3. Spawn 1-3 custom 3D `props` per scene—INCLUDING readable `\"kind\": \"sign\"` props whenever the chapter mentions a storefront, landmark, or visual gag (e.g. `STARBUCKS COFFEE`, `CHESS $5`, `CLOUDVEIL SECT`)!\n"
        "4. Use `vfx` ('electricity', 'qi_burst', 'sparks', 'explosion', 'dust') and `popup` badges ('!', '?', '⚡', etc.) to make visual reactions pop!\n"
        + bible_rule
        + narr_rule
        + _director_rules(voices) +
        "\nRespond ONLY with valid JSON matching this schema:\n"
        "{\n"
        '  "title": "Episode title",\n'
        '  "musicTrack": "upbeat_comedy",\n'
        '  "scenes": [\n'
        "    {\n"
        '      "title": "Scene title",\n'
        '      "world": "city_park | cafe_interior | tavern | sect_hall | basement | jade_arena | maple_street | cockpit | sect_courtyard | voxel_city | deep_space",\n'
        '      "props": [\n'
        '        {"kind": "sign", "text": "STARBUCKS COFFEE", "x": 3.5, "y": 2.6, "z": -3.5, "color": "#14532d", "textColor": "#ffffff", "w": 3.8, "h": 1.1}\n'
        '      ],\n'
        '      "characters": [\n'
        '        {"id": "wei", "name": "Wei", "isDog": false, "shirtColor": "#0f766e", "pantsColor": "#1e293b", "skinColor": "#f1c27d", "hairColor": "#111827", "headbandColor": "", "prop": "none", "leashTo": "", "voice": "am_eric", "x": -3, "z": 0, "rotY": 1.57}\n'
        "      ],\n"
        '      "beats": [\n'
        + example_beat +
        "      ]\n"
        "    }\n"
        "  ]\n"
        "}\n"
    )
    last_err = None
    for attempt in range(2):
        payload = {
            "model": get_llm_model(),
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": f"ADAPT THIS CHAPTER INTO A 3D VOXEL EPISODE:\n\n{chapter_text[:9000]}"},
            ],
            "response_format": {"type": "json_object"},
            "chat_template_kwargs": {"enable_thinking": False},
            "max_tokens": 12000,
            "temperature": 0.55 if attempt == 0 else 0.3,
        }
        res = http_json(LLM_URL, payload=payload, timeout=240)
        try:
            ep = _extract_json(res["choices"][0]["message"]["content"])
            for sc in ep.get("scenes") or []:
                if sc.get("world") not in VALID_WORLDS:
                    sc["world"] = "voxel_city"
                for b in sc.get("beats") or []:
                    if isinstance(b.get("speaker"), str) and b["speaker"].strip().lower() == "narrator":
                        b["speaker"] = "narrator"
            return ep
        except Exception as e:
            last_err = e
            print(f"[voxelstudio] adapt-chapter JSON attempt {attempt+1} failed: {e}", flush=True)
    raise last_err


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def _send_json(self, code, obj):
        raw = json.dumps(obj).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def _read_json(self):
        n = int(self.headers.get("Content-Length", 0) or 0)
        if n <= 0:
            return {}
        return json.loads(self.rfile.read(n).decode("utf-8"))

    def _serve_file(self, full_path):
        if not os.path.isfile(full_path):
            self._send_json(404, {"error": "not found"})
            return
        ctype, _ = mimetypes.guess_type(full_path)
        if full_path.endswith(".js"):
            ctype = "application/javascript; charset=utf-8"
        ctype = ctype or "application/octet-stream"
        size = os.path.getsize(full_path)
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(size))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        with open(full_path, "rb") as f:
            shutil.copyfileobj(f, self.wfile)

    def do_GET(self):
        path = urllib.parse.unquote(self.path.split("?")[0])
        if path in ("/", "/index.html"):
            self._serve_file(os.path.join(STATIC_DIR, "index.html"))
        elif path.startswith("/lib/"):
            self._serve_file(os.path.join(STATIC_DIR, "lib", os.path.basename(path[len("/lib/"):])))
        elif path.startswith("/cache/tts/"):
            self._serve_file(os.path.join(TTS_CACHE, os.path.basename(path[len("/cache/tts/"):])))
        elif path.startswith("/sfx/"):
            self._serve_file(os.path.join(STORYSTUDIO_SFX, os.path.basename(path[len("/sfx/"):])))
        elif path.startswith("/music/"):
            rel = os.path.basename(path[len("/music/"):])
            full = music_gen.ensure_music_file(STORYSTUDIO_MUSIC, rel) if music_gen else os.path.join(STORYSTUDIO_MUSIC, rel)
            self._serve_file(full or "")
        elif path.startswith("/renders/"):
            self._serve_file(os.path.join(RENDERS_DIR, os.path.basename(path[len("/renders/"):])))
        elif path == "/api/episodes":
            self._send_json(200, {"episodes": list_saved_episodes()})
        elif path == "/api/builds":
            self._send_json(200, {"builds": list_saved_builds()})
        elif path == "/api/storytime":
            self._send_json(200, {"stories": list_saved_stories()})
        elif path == "/api/worlds":
            self._send_json(200, {"worlds": list_saved_worlds()})
        elif path.startswith("/api/worlds/"):
            world = load_world(path[len("/api/worlds/"):])
            if world:
                self._send_json(200, {"world": world})
            else:
                self._send_json(404, {"error": "world not found"})
        elif path.startswith("/api/storytime/"):
            story = load_story(path[len("/api/storytime/"):])
            if story:
                self._send_json(200, {"story": story})
            else:
                self._send_json(404, {"error": "story not found"})
        elif path.startswith("/api/builds/"):
            build = load_build(path[len("/api/builds/"):])
            if build:
                self._send_json(200, {"build": build})
            else:
                self._send_json(404, {"error": "build not found"})
        elif path == "/api/series":
            self._send_json(200, {"series": list_series_bibles()})
        elif path.startswith("/api/series/"):
            sid = re.sub(r"[^a-zA-Z0-9_-]", "", path[len("/api/series/"):])
            b = load_series_bible(sid)
            if b:
                self._send_json(200, {"series": b})
            else:
                self._send_json(404, {"error": "series not found"})
        elif path.startswith("/api/episodes/"):
            ep_id = re.sub(r"[^a-zA-Z0-9_-]", "", path[len("/api/episodes/"):])
            p = os.path.join(EPISODES_DIR, f"{ep_id}.json")
            if os.path.isfile(p):
                self._send_json(200, {"episode": json.load(open(p, "r", encoding="utf-8"))})
            else:
                self._send_json(404, {"error": "episode not found"})
        elif path == "/api/objects":
            self._send_json(200, {"builtins": list(BUILTIN_KIT_NAMES), "custom": load_custom_objects()})
        elif path == "/api/music":
            tracks = music_gen.list_music_tracks(STORYSTUDIO_MUSIC) if music_gen else []
            self._send_json(200, {"tracks": tracks})
        elif path == "/api/status":
            llm_ok = tts_ok = False
            try:
                http_json(LLM_MODELS_URL, timeout=2); llm_ok = True
            except Exception:
                pass
            try:
                http_json(f"{QMS_BASE}/api/health", timeout=2); tts_ok = True
            except Exception:
                pass
            self._send_json(200, {"llm": llm_ok, "tts": tts_ok, "ffmpeg": bool(FFMPEG)})
        else:
            self._send_json(404, {"error": "not found"})

    def do_DELETE(self):
        path = urllib.parse.unquote(self.path.split("?")[0])
        if path.startswith("/api/worlds/"):
            wid = re.sub(r"[^a-zA-Z0-9_-]", "", path[len("/api/worlds/"):])
            p = os.path.join(WORLDS_DIR, f"{wid}.json")
            if wid and os.path.isfile(p):
                try:
                    os.remove(p)
                    self._send_json(200, {"ok": True})
                except Exception as e:
                    self._send_json(500, {"error": str(e)})
                return
            self._send_json(404, {"error": "world not found"})
            return
        self._send_json(404, {"error": "not found"})

    def do_POST(self):
        path = urllib.parse.unquote(self.path.split("?")[0])
        try:
            if path == "/api/forge-object":
                body = self._read_json()
                name = str(body.get("name") or "").strip()
                desc = str(body.get("description") or name).strip()
                if not name:
                    self._send_json(400, {"error": "name is required"})
                    return
                obj = forge_procedural_object(name, desc)
                self._send_json(200, {"object": obj})
                return

            if path == "/api/tts":
                body = self._read_json()
                wav_url, dur = synthesize_tts(body.get("text", ""), body.get("voice", "am_adam"), float(body.get("speed") or 1.0))
                self._send_json(200, {"wavUrl": wav_url, "durationSec": dur})
                return

            if path == "/api/generate-scene":
                body = self._read_json()
                prompt = str(body.get("prompt") or "").strip()
                if not prompt:
                    self._send_json(400, {"error": "prompt is required"})
                    return
                ep = save_episode_json(generate_voxel_scene(prompt, str(body.get("world") or "maple_street")))
                self._send_json(200, {"episode": ep})
                return

            if path == "/api/build-scene":
                body = self._read_json()
                prompt = str(body.get("prompt") or "").strip()
                if not prompt:
                    self._send_json(400, {"error": "prompt is required"})
                    return
                script = save_build_json(generate_build_script(prompt, str(body.get("world") or "farmstead")))
                self._send_json(200, {"build": script})
                return

            if path == "/api/generate-world":
                body = self._read_json()
                description = str(body.get("description") or body.get("prompt") or "").strip()
                if not description:
                    self._send_json(400, {"error": "description is required"})
                    return
                try:
                    world = save_world_json(generate_world(description))
                except Exception as e:
                    self._send_json(500, {"error": str(e)})
                    return
                self._send_json(200, {"world": world})
                return

            if path == "/api/story-beats":
                body = self._read_json()
                story_text = str(body.get("story") or body.get("prompt") or "").strip()
                if not story_text:
                    self._send_json(400, {"error": "story is required"})
                    return
                try:
                    story = save_story_json(generate_story_beats(story_text, str(body.get("world") or "farmstead")))
                except Exception as e:
                    self._send_json(500, {"error": str(e)})
                    return
                self._send_json(200, {"story": story})
                return

            if path == "/api/series":
                body = self._read_json()
                name = str(body.get("name") or "").strip()
                if not name:
                    self._send_json(400, {"error": "name is required"})
                    return
                b = save_series_bible(name, body.get("characters"), str(body.get("id") or ""))
                self._send_json(200, {"series": b})
                return

            if path == "/api/adapt-chapter":
                body = self._read_json()
                chapter_text = str(body.get("chapterText") or "").strip()
                if not chapter_text:
                    self._send_json(400, {"error": "chapterText is required"})
                    return
                series_id = str(body.get("seriesId") or "").strip()
                ep = save_episode_json(adapt_chapter_to_voxel_episode(chapter_text, str(body.get("narration") or "sparse"), series_id))
                if series_id:
                    merge_episode_into_series(series_id, ep)
                self._send_json(200, {"episode": ep})
                return

            if path == "/api/export/mp4":
                if not FFMPEG:
                    self._send_json(500, {"error": "FFmpeg not found"})
                    return
                n = int(self.headers.get("Content-Length", 0) or 0)
                raw_webm = self.rfile.read(n)
                qs = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
                title = re.sub(r"[^a-z0-9]+", "_", (qs.get("title", ["voxel_movie"])[0]).lower()).strip("_")[:48] or "voxel_movie"
                stamp = time.strftime("%H%M%S")
                webm_path = os.path.join(RENDERS_DIR, f"{title}_{stamp}.webm")
                mp4_name = f"{title}_{stamp}.mp4"
                mp4_path = os.path.join(RENDERS_DIR, mp4_name)
                with open(webm_path, "wb") as f:
                    f.write(raw_webm)
                proc = subprocess.run([
                    FFMPEG, "-hide_banner", "-loglevel", "error", "-y",
                    "-i", webm_path,
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", mp4_path
                ], capture_output=True, text=True)
                try:
                    os.remove(webm_path)
                except OSError:
                    pass
                if proc.returncode != 0:
                    self._send_json(500, {"error": f"FFmpeg failed: {proc.stderr[-300:]}"})
                    return
                self._send_json(200, {"mp4Url": f"/renders/{mp4_name}", "filePath": mp4_path})
                return

            self._send_json(404, {"error": "not found"})
        except Exception as e:
            print(f"[voxelstudio] POST {path} failed: {e}", flush=True)
            self._send_json(500, {"error": str(e)})


def main():
    srv = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print(f"[voxelstudio] v2 listening on http://127.0.0.1:{PORT}", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
