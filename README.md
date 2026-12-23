# VoxelStudio v2 — Real-Time 3D Machinima & Book-to-Episode Studio

**VoxelStudio** is a 100% local, real-time 60fps 3D Voxel & Procedural Primitive Machinima Studio built to turn original book chapters and story ideas into voiced, scored, multi-scene animated episodes — exported to 720p H.264 MP4 in **1× real time** with zero video-AI morphing or character drift.

---

## 1. How It Works (Architecture)

VoxelStudio runs entirely on your local **EVO-X2** workstation (`http://127.0.0.1:5300`) using Python stdlib on the backend and Three.js WebGL + Web Audio API in the browser:

```
Book Chapter / Story Idea
        │
        ▼
  Qwen4-35B (llama-server :8081)
  + Series Bible (persistent cast)
  + 3D Stage Vocabulary (worlds, kits, signs, popups, VFX, cameras)
        │  Structured JSON Episode (saved to episodes/*.json)
        ▼
  Kokoro TTS (QwenMovieStudio :4000) ──► Cached WAVs (cache/tts/*.wav)
        │
        ▼
  Three.js 60fps WebGL Stage + Web Audio Mixer (index.html)
  ├── 12 Procedural 3D Worlds + Custom Props & Readable 3D Signs
  ├── Expressive Lego Characters (audio-reactive lips, blinking, head-tracking, costumes)
  ├── Procedural 3D Vehicles & AI-Forged Objects (kits.js + objects/*.json)
  ├── Synced Web Audio SFX (footsteps, whoosh, zap, boom, qi, pop, bark) + World Ambience
  └── Auto-Ducked Stereo Music Beds (shared from C:\Projects\StoryStudio\music\)
        │
        ▼
  Browser MediaRecorder (Canvas 30fps + Mixed Audio) ──► FFmpeg H.264 MP4 (renders/*.mp4)
```

### Key Dependencies (Local Stack)
- **LLM Director:** `llama-server` (`qwen4-35b-a3b`) at `http://127.0.0.1:8081` (JSON mode, thinking disabled for fast generation).
- **Voice Synthesis:** `QwenMovieStudio` Kokoro TTS at `http://127.0.0.1:4000/api/tts` (cached locally by SHA-1 hash in `cache/tts/`).
- **Music Beds:** Reuses stereo music beds from `C:\Projects\StoryStudio\music\` (`xianxia_action`, `epic_action`, `adventure_fantasy`, `drama_emotional`, `noir_mystery`, `upbeat_comedy`).
- **MP4 Transcoding:** Local `ffmpeg.exe` (`C:\Projects\QwenMovieStudio\node_modules\ffmpeg-static\ffmpeg.exe`).

---

## 2. Project File Map (`C:\Projects\VoxelStudio\`)

| Path | Purpose |
| :--- | :--- |
| `server.py` | Python stdlib HTTP server (`:5300`): AI Director, Chapter Adapter, 3D Object Forge, Series Bible API, Episode persistence, TTS proxy/cache, FFmpeg MP4 export. |
| `static/index.html` | Full 60fps Three.js stage, 12 worlds, character rig & costumes, face animator, camera director, Web Audio SFX/ambience/music mixer, MP4 recorder, and UI. |
| `static/lib/kits.js` | Procedural Three.js geometry library (`starship`, `cargo_hauler`, `space_station`, `fighter_jet`, `car`, `battleship`, `flying_sword`, `pagoda`) + `buildFromParts()` for AI-forged objects. |
| `static/lib/three.module.min.js` | Local copy of Three.js (zero external CDN dependency). |
| `series/*.json` | **Series Bibles** storing persistent cast definitions (ID, voice, colors, costumes) reused across chapters. |
| `episodes/*.json` | Auto-saved generated episodes (appear automatically in the top episode dropdown). |
| `objects/*.json` | Reusable 3D objects designed by Qwen via the **3D Object Forge**. |
| `renders/*.mp4` | Final recorded 720p 30fps H.264 MP4 videos ready for YouTube / editing. |
| `cache/tts/` | Cached Kokoro WAV voice lines + durations. |
| `launch_voxelstudio.vbs` | One-click silent launcher for Windows. |

---

## 3. Workflow: Book Chapter → Finished 3D Episode

1. **Create or Select a Series Bible** *(Book Chapter tab)*:
   - Click **`+ Series`** and name your book/series (e.g., `Wei - Desolate Realm` or `Kung Fu Kevin`).
   - On your first chapter, Qwen designs the cast and VoxelStudio automatically saves their exact `id`, `voice`, colors, and costumes into `series/<slug>.json`.
   - On every subsequent chapter, selecting that Series Bible injects the cast into the prompt so recurring characters keep the exact same look and voice across the entire season.
2. **Choose Your Storytelling / Narration Mode**:
   - **Sparse Comedy Narrator *(Recommended)***: Enforces 4–6 British-narrator (`bm_george`) lines across the episode (opening premise, scene transitions, and the sharpest comedic prose), blended with character dialogue and inner monologue. Styled in gold italics.
   - **Storybook / Full Narrator**: ~40–50% narrator voiceover weaving around dialogue — closest to an animated audiobook.
   - **Cinematic (Dialogue + Thoughts)**: Zero narrator; relies on character dialogue, **inner-thought voiceover** (`isThought: true` — spoken in the character's voice without moving their lips, styled in cyan italics), readable 3D signs, and comic popups.
3. **Paste Chapter & Click `Adapt Chapter`**:
   - Qwen4-35B adapts up to 9,000 characters into 2–3 continuous 3D scenes (5–7 beats per scene), choosing matching worlds, spawning readable 3D signs and props, picking camera angles, and placing VFX/popups.
   - The episode auto-saves to `episodes/` and begins playback immediately (generating & caching Kokoro voices on the first play).
4. **Forge Custom 3D Objects *(Optional — 3D Object Forge tab)***:
   - Need a specific ship, airship, pagoda, or gadget? Enter a name + description and click **`Forge 3D Object`**. Qwen builds it out of Three.js primitives, saves it to `objects/<slug>.json`, previews it on stage, and makes it available to the AI Director in all future episodes.
5. **Export to MP4**:
   - Pick your background soundtrack in the top **Music** dropdown (or use the episode's auto-selected track).
   - Click **`Record MP4`**. VoxelStudio plays the episode in real time, capturing the 1280×720 30fps canvas plus the mixed Web Audio stream (voices + auto-ducked music + SFX + world ambience), and transcodes it via FFmpeg into `renders/<title>_<time>.mp4`.

---

## 4. The Storytelling Balance Toolkit

Books rely on prose, internal monologue, and visual gags that can get lost if you only use dialogue. VoxelStudio combines five coordinated channels so every beat lands clearly:

- **Narration & Inner Monologue:** `speaker: "narrator"` uses British narrator `bm_george` (gold italic subtitles). `isThought: true` plays the character's own voice without opening their mouth (cyan italic `Name (thinking): ...` subtitles).
- **Readable 3D World-Space Signs (`kind: "sign"`):** Auto-fitted `CanvasTexture` signs mounted in the 3D world (e.g., `STARBUCKS COFFEE`, `CHESS $5`, `AZURE CLOUD SECT`) so the scenery visually delivers jokes.
- **Floating Comic Reaction Popups (`popup`):** Rounded badges (`!`, `?`, `Alchemy?!`, `⚡`) that float up above a character's head with a comic *pop* sound.
- **Synced Procedural SFX & World Ambience:**
  - Auto-triggered SFX: rhythmic footsteps while moving, `whoosh` on sword swings/kicks, `zap` on electricity, `boom` on explosions, `qi` chime on Qi bursts, `spark` on sparks, `bark` on barks, `pop` on comic badges.
  - Continuous procedural ambient beds per world (starship reactor hum, café/tavern murmur, park breeze, urban rumble) that gently duck under speech.
- **Auto-Ducked Music:** Background soundtrack ducks smoothly from `0.24` to `0.08` whenever a character or narrator speaks.

---

## 5. 3D Stage Reference

### 12 Built-in Worlds
- **Urban & Everyday:** `city_park` (benches, duck pond, checkered chess tables), `cafe_interior` (espresso counter, pastry case, pendant lights), `maple_street` (suburban sidewalk, trees, houses, falling leaves), `voxel_city` (downtown street & skyline), `basement` (Kevin's dojo & breaker panel), `christmas_living_room` (tree, fireplace, gifts).
- **Xianxia / Fantasy:** `jade_arena` (floating marble tournament platform & mountain peaks), `sect_courtyard` (stone courtyard & pagoda gate), `sect_hall` (grand crimson-and-jade throne hall with braziers & banners), `tavern` (timber bar, barrels, glowing stone hearth).
- **Sci-Fi:** `cockpit` (enclosed starship bridge with CRT consoles, flight stick, Florida postcard, and viewport to space), `deep_space` (starfield & ringed gas giant for ship-to-ship flying & docking).

### Built-in Procedural Object Kits (`static/lib/kits.js`)
`starship`, `cargo_hauler`, `space_station`, `fighter_jet`, `car`, `battleship`, `flying_sword`, `pagoda` — plus any custom objects created in `objects/*.json`.

### Character Costumes, Props & Animations
- **Costume Flags:** `robe` (flowing Xianxia/wizard robe + sash), `beard` (`short` | `long`), `hat` (`cap` | `tophat` | `wizard` | `straw`), `glasses`, `backpack`, `hasCape`, `isKnight` (armor + shield + plumed helmet), `isDog`, `isDino` (articulated T-Rex).
- **Held Props:** `none`, `broom`, `glowing_sword`, `coffee`, `staff`, `phone`, `mug`, `blaster`, `scroll`.
- **Animations:** `idle`, `walk`, `run`, `wave`, `point`, `jump`, `kick`, `sword_swing`, `sweep`, `bow`, `sit`, `shocked`, `bark`.
- **Emotions:** `neutral`, `happy`, `angry`, `shocked`, `smug`.
- **Cameras:** `follow`, `closeup` (always front-facing relative to character's facing angle), `ots` (over-the-shoulder), `twoshot`, `crane`, `orbit`, `cut`.
- **VFX & Lighting:** VFX (`qi_burst`, `sparks`, `electricity`, `dust`, `explosion`) + dynamic lighting (`normal`, `red_alert`, `golden`, `storm`).

---

## 6. Running & API Endpoints

Start the server manually or via `launch_voxelstudio.vbs`:

```powershell
python C:\Projects\VoxelStudio\server.py
```

Open **http://127.0.0.1:5300**.

| Endpoint | Method | Purpose |
| :--- | :--- | :--- |
| `/api/status` | GET | Health check for `llama-server`, Kokoro TTS, and FFmpeg. |
| `/api/episodes` & `/api/episodes/<id>` | GET | List and load saved episode JSONs. |
| `/api/series` & `/api/series/<id>` | GET / POST | List, load, or create/update Series Bibles. |
| `/api/objects` & `/api/forge-object` | GET / POST | List procedural kits/custom objects or forge a new 3D object with AI. |
| `/api/adapt-chapter` | POST | Adapt a book chapter (`{chapterText, narration, seriesId}`) into a multi-scene episode. |
| `/api/generate-scene` | POST | Direct a single 3D scene from a short prompt. |
| `/api/tts` | POST | Cached Kokoro TTS synthesis. |
| `/api/music` | GET | List available auto-ducked music tracks. |
| `/api/export/mp4?title=...` | POST | Transcode recorded browser WebM stream into H.264 MP4 (`renders/`). |

---

## 7. Next Planned Upgrades

- **One-Click `9:16` Vertical Shorts Mode** (`720×1280` framing + centered large subtitles for TikTok / YouTube Shorts).
- **Click-to-Edit Beat Inspector** (edit dialogue, switch narrator/thought/dialogue, tweak camera/popup/VFX, and replay without regenerating).
- **Batch Book-to-Season Producer** (point at a folder of chapters with a Series Bible and queue overnight episode generation).
