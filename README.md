# Vibe Music Producer — Universal Multi-Platform AI Music Agent Harness

Agent Harness ระดับโปรดักชันที่เปลี่ยน AI Coding Agent (Antigravity Desktop / `agy` CLI / Claude Code / Claude Desktop / Codex / Cursor) ให้กลายเป็น **โปรดิวเซอร์เพลง นักแต่งเพลง วิศวกรมิกซ์ และมาสเตอร์เสียงระดับมืออาชีพ** ด้วยประสบการณ์แบบ **Vibe Producing** (สั่งงานด้วยภาษาธรรมชาติง่ายๆ คล้าย Vibe Coding)

- **สร้างเพลงได้ทุกแนว ทุกสไตล์ ทั่วโลก:** T-Pop, Thai Indie, ลูกทุ่ง, หมอลำ Fusion, K-Pop, J-Pop/City Pop, Pop, Hip-Hop/Trap/Drill, R&B/Neo-Soul, Lo-fi, EDM/House/Techno/DnB/Phonk/Synthwave, Rock/Metal/Shoegaze, Jazz/Bossa Nova/Funk, Orchestral/Film Score, Game OST/8-bit, Ambient และ Cross-Genre Fusion
- **ไม่จำกัดแค่ Suno (รองรับ 29+ แพลตฟอร์มทั้ง 7 กลุ่ม):** ครอบคลุม 4 กลุ่มแพลตฟอร์มแต่งเพลงหลัก, คลังเสียงฟรี **Soundza / SFXMint MCP**, แพลตฟอร์ม **AI DAW แบบ Vibe + Multi-Track** (Suno Studio, Soundverse, Veena, ACE Studio, MusicCreator) และ **Free / Open-Source DAW MCP** (Audionaut, Audacity 4, Ardour, `audio-studio-mcp`)
- **ถามความต้องการก่อนเริ่มเสมอ (Proactive Intake):** Agent จะถามก่อนเริ่มเสมอว่า **(1) ต้องการให้แต่งเนื้อเพลงให้หรือไม่** (แต่งให้ใหม่ / แปลงจากร้อยแก้ว / ใช้เนื้อของผู้ใช้ / ดนตรีบรรเลงล้วน) และ **(2) ต้องการแต่งแบบ `Single-Track` (จบไว) หรือ `Vibe + Multi-Track` (เลียนแบบมนุษย์ — แยก Stems/MIDI แก้เฉพาะชิ้น Overdub และมิกซ์/มาสเตอร์แยกแทร็ก)**
- **ทำงานครบ 3 โหมด:** 1) **Automatic**, 2) **Manual Master Prompt**, และ 3) **Hybrid Assembly** (ประกอบงานจาก Stock Files / Stems ด้วย FFmpeg หรือ Free DAW MCP จนได้มาสเตอร์ `-14 LUFS`)
- **ชุด Pro Studio 5 ด้าน + 3 MCP ฟรีอัตโนมัติ + Google Colab GPU Offload:** วัด BPM/Key & Auto Beat-Match, แยก Stems ด้วย Demucs (Local หรือส่งขึ้น **Colab GPU** เร็วขึ้น 10–30 เท่าผ่าน **Google Drive Folder Sync**), แปลงเสียงเป็น MIDI (`Basic Pitch`), AI Mastering (`Matchering`), รัน `MusicGen-Large` / `Stable Audio Open`, คลัง **16 Vibe Recipes**, สร้าง **Release Kit** และสคริปต์ตั้งค่า **3 MCP ฟรี (SFXMint / Soundza / Audionaut)** อัตโนมัติโดยไม่ต้องใช้ API Key หรือบัตรเครดิต

---

## สถาปัตยกรรมระบบครบวงจร (End-to-End Architecture)

```mermaid
flowchart TD
    User["User Vibe Prompt / Reference Audio<br/>(หรือเลือกจาก 16 Vibe Recipes)"] --> LyricsChoice{"ให้แต่งเนื้อเพลงให้ไหม?<br/>(แต่งให้ / มีเนื้อแล้ว / บรรเลง)"}
    LyricsChoice --> TrackChoice{"Single-Track หรือ<br/>Vibe + Multi-Track?"}
    TrackChoice -- "Single-Track" --> ModeSwitch{"เลือกโหมดการทำงาน"}
    TrackChoice -- "Vibe + Multi-Track" --> MTFlow["4-Stage Multi-Track Plan<br/>Ideation -> Stem Split -> Overdub/MIDI -> Mix"]
    MTFlow --> ModeSwitch

    ModeSwitch -- "Mode 1: Automatic" --> M1["<b>Mode 1: Automatic</b><br/>3 MCP ฟรี / Suno / ElevenLabs<br/>Stable Audio / Lyria / MiniMax / MusicGen"]
    ModeSwitch -- "Mode 2: Manual Prompt" --> M2["<b>Mode 2: Manual Master Prompt</b><br/>สร้าง Master Prompt เฉพาะทุกแพลตฟอร์ม<br/>ส่งออกไฟล์สะอาดลง ./output/"]
    ModeSwitch -- "Mode 3: Hybrid Assembly" --> M3["<b>Mode 3: Hybrid Assembly</b><br/>FFprobe + BPM Beat-Match + Demucs Stems<br/>Crossfade / Pan / Ducking / -14 LUFS"]

    M2 --> DropStocks["วางไฟล์ดิบ/Stems ลง stocks/"]
    DropStocks --> M3
    M1 --> Release["Release & Distribution Kit<br/>exports/ (WAV+MP3) + .lrc/.srt + Cover Prompts"]
    M3 --> Release
```

---

## เปรียบเทียบ 3 โหมดการทำงาน (Mode Comparison)

| โหมดการทำงาน | ต้องใช้ API Key / MCP หรือไม่ | เหมาะสำหรับ | ผลลัพธ์ที่ได้รับ |
| :--- | :--- | :--- | :--- |
| **Mode 1: Automatic** | เชื่อมต่ออย่างน้อย 1 ช่องทาง *(มี 3 MCP ฟรีที่ไม่ต้องใช้ Key)* | ต้องการให้ Agent แต่ง สั่งสร้างเพลง ดึง SFX หรือคุม DAW จบในแชทเดียว | ไฟล์เพลง/SFX จริง + Track ID + บันทึกเวอร์ชันใน `tracks/` |
| **Mode 2: Manual Master Prompt** | **ไม่ต้องใช้** (ทำงานได้ทันที 100%) | อยากนำ Prompt ไปสร้างเองบนแพลตฟอร์มเว็บ (Suno, Udio, Google Flow, Soundraw, AIVA, Riffusion ฯลฯ) | ชุด Master Prompt เฉพาะแพลตฟอร์มในแชท + ไฟล์สะอาดใน `./output/` |
| **Mode 3: Hybrid Assembly** | **ไม่ต้องใช้ Key** (ใช้ FFmpeg บนเครื่องฟรี) | มีไฟล์ดิบ/Stems จากหลายแพลตฟอร์ม อยากให้ Agent Beat-Match ตัดต่อ มิกซ์ และมาสเตอร์ | ไฟล์มาสเตอร์ `.wav` (48kHz 24-bit) + `.mp3` (320kbps) ใน `exports/` + รายงาน LUFS ใน `./output/` |

---

## แพลตฟอร์มที่รองรับทั้งหมด (29+ แพลตฟอร์ม 7 กลุ่ม)

| กลุ่มแพลตฟอร์ม | แพลตฟอร์มที่รองรับ | ช่องทางเชื่อมต่อหลัก | โหมดที่รองรับ |
| :--- | :--- | :--- | :--- |
| **1. All-in-One (มีเสียงร้อง + เนื้อเพลง)** | Suno, ElevenLabs Music, MiniMax Music, Mureka, Sonauto, Udio, Riffusion | Suno MCP (OAuth), ElevenLabs MCP/API, MiniMax `mmx` CLI, REST API, Web Studio | Mode 1, 2, 3 *(Udio/Riffusion: Mode 2, 3)* |
| **2. Creative Vibe & Multi-Media** | Google Flow Music (Lyria), MusicGPT, Tunee, Freebeat, Boomy | Gemini API / OAuth, REST API, Web Studio | Mode 1, 2, 3 *(Tunee/Freebeat/Boomy: Mode 2, 3)* |
| **3. Instrumental, Film & BGM** | Stable Audio, Soundraw, AIVA (MIDI), Beatoven.ai, Mubert, Loudly & Soundful | Stability API / Open-Weight Local, REST API, Web Studio | Mode 1, 2, 3 *(Soundraw/AIVA/Loudly: Mode 2, 3)* |
| **4. Dev & Open-Source** | Meta MusicGen (AudioCraft), Google Lyria (Gemini API / Vertex AI), **Google Colab GPU Offload (GDrive Sync)** | Local Python, Hugging Face MCP, `google-genai` SDK, **Watch-Folder RPC (T4/L4/A100)** | Mode 1, 2, 3 |
| **5. SFX, Ambience & Loops** | Soundza, SFXMint (CC0 Public Domain) | Soundza MCP (Free OAuth), SFXMint Keyless MCP / REST API | Mode 1, 3 |
| **6. AI DAW (Vibe + Multi-Track)** | Suno Studio (16-track), Soundverse AI Studio (Agent One), Veena Studio, ACE Studio (+ ACE Bridge), MusicCreator AI DAW | Web AI DAW / ACE Bridge Plugin / MCP | Mode 1, 2, 3 |
| **7. Free / Open-Source DAW MCP** | Audionaut (`audionaut-mcp`), Audacity 4 (`Audacity4-MCP`), Ardour (`ardour-mcp` via OSC), `audio-studio-mcp` (Local Stable Audio) | Local Free MCP (`npx` / `uvx` — ตั้งค่าผ่าน `scripts/daw_mcp_setup.py`) | Mode 1, 3 |

---

## ข้อกำหนดระบบ (Prerequisites)

| เครื่องมือ | สถานะ | ใช้สำหรับ |
| :--- | :--- | :--- |
| **Python 3.10+** | จำเป็น | รันเครื่องมือใน `scripts/` และโมดูล Guardrails ใน `harness/` |
| **FFmpeg & FFprobe** | จำเป็นสำหรับ Mode 3 | Inspect ไฟล์ดิบ, Beat-Match, Crossfade, Stem Mix, Ducking และ `-14 LUFS` Master |
| **Node.js (`npx`) & `uvx`** | แนะนำ | รัน MCP ฟรี (`audionaut-mcp`, `mcp-remote`, `elevenlabs-mcp`, `ardour-mcp`) |
| **`demucs` / `librosa`** *(ทางเลือก)* | ไม่บังคับ | แยก 4–6 Stems ฟรีในเครื่อง (`pip install demucs`) และตรวจ Musical Key (`pip install librosa`) |
| **Google Drive for Desktop** *(แนะนำสำหรับ Colab)* | ไม่บังคับ | ซิงก์โฟลเดอร์งานอัตโนมัติเพื่อส่งงานหนัก (Demucs / MusicGen / MIDI / Matchering) ไปรันบน **Google Colab GPU** อย่างปลอดภัยตาม TOS 100% |

> [!WARNING]
> **คำเตือนเรื่อง Google Colab TOS:** การเปิด **Remote SSH** บน Colab อนุญาตเฉพาะแพ็กเกจแบบเสียเงิน (**Colab Pro / Pro+ / Google AI Pro / Ultra**) เท่านั้น **ห้ามใช้กับ Colab Free Tier เพราะผิด Terms of Service ของ Google** — แนะนำให้ติดตั้ง **Google Drive for Desktop** และใช้ระบบ **Google Drive Folder Sync** ของโปรเจกต์นี้แทนซึ่งปลอดภัย 100% และไม่ต้องทำ SSH Tunnel

---

## เริ่มต้นใช้งานด่วน (Quick Start ใน 60 วินาที)

### ขั้นตอนที่ 1: ตรวจความพร้อม & ตั้งค่า 3 MCP ฟรีอัตโนมัติ (ไม่ใช้ API Key / บัตรเครดิต)
```bash
# ตรวจสถานะเครื่อง + เช็กว่าขาด MCP ฟรีตัวไหน (SFXMint / Soundza / Audionaut)
python scripts/platform_router.py status
python scripts/bootstrap_free_mcps.py check --client all

# พรีวิวการผสาน 3 MCP ฟรี (Dry-Run ไม่ทับของเดิม) และบันทึกจริงพร้อมสำรอง .bak
python scripts/bootstrap_free_mcps.py install --client antigravity
python scripts/bootstrap_free_mcps.py install --client antigravity --apply
```

### ขั้นตอนที่ 2: ตัวอย่างคำสั่ง Vibe Coding ที่สั่ง Agent ได้ทันที

| เป้าหมาย | ตัวอย่างคำสั่งภาษาธรรมชาติ |
| :--- | :--- |
| **เริ่มไวจาก 16 Vibe Recipes** | *"ขอดู Vibe Recipes ทั้งหมด แล้วใช้สูตร `thai-indie-rain-88` แต่งเพลงเรื่องรอรถไฟฟ้าคืนฝนตก"* |
| **แปลงร้อยแก้วเป็นเนื้อเพลงไทย** | *"เอาข้อความไดอารี่/บทความนี้ไปแต่งเป็นเนื้อเพลงไทยที่รักษาความหมายเดิมครบทุกประเด็น พร้อมสรุปตรวจความครบถ้วนท้ายเพลง"* |
| **Mode 1: สร้างเพลงอัตโนมัติ** | *"Mode 1: แต่งเพลง Synthwave ผสม Thai Indie 108 BPM ร้องไทย ใช้ Suno หรือ ElevenLabs"* |
| **Mode 2: Master Prompt ทุกค่าย** | *"Mode 2: ทำ Master Prompt เพลงหมอลำผสม UK Garage สำหรับ Suno, Udio และ Google Flow Music"* |
| **Vibe + Multi-Track (เลียนแบบมนุษย์)** | *"แต่งเพลง Neo-Soul แบบ Multi-Track แยก Stems ด้วย Demucs/Audionaut แล้วมิกซ์แยกแทร็ก"* |
| **ตั้งค่า DAW ฟรีผ่าน MCP** | *"ช่วยตั้งค่า Audionaut + Ardour OSC MCP บน Windows สำหรับ Antigravity Desktop"* |
| **Mode 3: ประกอบ + Beat-Match** | *"Mode 3: ตรวจไฟล์ใน `stocks/midnight-drive/` ปรับ BPM ให้ตรง 120 แล้วต่อ Crossfade + มาสเตอร์ -14 LUFS"* |
| **สร้างชุดพร้อมปล่อยเพลง** | *"สร้าง Release Kit (`.lrc`, `.srt`, Cover Art Prompts 3 สัดส่วน, AI Disclosure) จากไฟล์มาสเตอร์นี้"* |
| **ส่งงาน GPU ขึ้น Google Colab** | *"เช็กสถานะ Colab GPU แล้วส่ง `stocks/demo/song.mp3` ขึ้นไปแยก 6 Stems ด้วย `htdemucs_6s` และแกะโน้ตเปียโนเป็น MIDI"* |

---

## โครงสร้างโปรเจกต์ (Project Structure)

| โฟลเดอร์ / ไฟล์ | บทบาทหน้าที่ |
| :--- | :--- |
| `AGENTS.md` | กฎหลัก 3 โหมด, Multi-Track Intake, 14-Skill Matrix, Approval Gate, Colab TOS Guard และ HarnessMaster 8 Pillars |
| `README.md` | ภาพรวมโปรเจกต์ สถาปัตยกรรม และ Quick Start (ไฟล์นี้) |
| `MANUAL.md` | คู่มือการใช้งานฉบับสมบูรณ์ทุกโหมด การตั้งค่าทุกแพลตฟอร์ม และรายงานทักษะที่คัดเลือก |
| `.env.example` | แม่แบบตัวแปร API Key และ Ardour OSC (คัดลอกเป็น `.env` เฉพาะเมื่อใช้งาน) |
| `.gitignore` | ป้องกัน Secret/Key, `.bak`, ไฟล์เสียงขนาดใหญ่, ไฟล์ DAW Cache, โมเดล AI และ Python venv |
| `config/platforms_registry.json` | ฐานข้อมูลกลางของ **29+ แพลตฟอร์มทั้ง 7 กลุ่ม** (ขีดจำกัดตัวอักษร, สิทธิ์, โหมด และช่องทางเชื่อมต่อ) |
| `config/mcp_templates/` | แม่แบบ MCP พร้อมใช้ (`antigravity_desktop_mcp.json`, `agy_cli_settings.json`, `free_3mcp_starter.json`, `free_daw_mcp_bundle.json`) |
| `presets/vibe_recipes.json` | คลัง **16 Vibe Recipes** สำเร็จรูปพร้อม Style Prompt, BPM, Key และ Mode 3 Polish Preset |
| `.agents/skills/` | คลัง **14 Modular Skills** ครอบคลุมตั้งแต่ Brainstorming, นักแต่งเพลงไทยจากร้อยแก้ว (`thai-prose-songwriter`), Multi-Track, Free DAW MCP, **Colab GPU Offload** ถึง Release Kit |
| `colab/` | Notebook (`Vibe_Producer_GDrive_Worker.ipynb`) และ GPU Daemon (`colab_gdrive_daemon.py`) สำหรับรันบน Google Colab |
| `harness/` | 5 โมดูล Guardrails (`mermaid_guardian`, `document_exporter`, `cache`, `grounding_oracle`, `test_guardian`) |
| `scripts/` | 10 เครื่องมือ Python พร้อมรัน (รวม `colab_gdrive_worker.py` สำหรับส่งงาน GPU ผ่าน Google Drive Sync + `--simulate-local`) |
| `stocks/` | โฟลเดอร์วางไฟล์เสียงดิบและ Stems ของ Mode 3 (**Read-Only** — Agent จะไม่แก้ไขหรือลบต้นฉบับ) |
| `tracks/` | บันทึกโปรเจกต์เพลง เนื้อร้อง Stem Cue Sheet และประวัติเวอร์ชัน (อ้างอิง `tracks/_TEMPLATE.md`) |
| `exports/` | ไฟล์เพลงมาสเตอร์ที่ผลิตเสร็จแล้ว (`.wav` 48kHz/24-bit + `.mp3` 320kbps) |
| `output/` | รายงาน Markdown สะอาด UTF-8 (Master Prompt Packs, Assembly Reports, Reference Blueprints, Release Kits) |

---

## มาตรฐานความปลอดภัยและคุณภาพ (Built-in Guardrails)

- **Approval Gate & FinOps Cap:** ขอยืนยันก่อนทุกคำสั่งที่เสียเครดิต และป้องกันการส่งคำขอซ้ำโดยไม่ได้ตั้งใจ
- **Copyright & Impersonation Guard:** ห้ามใส่ชื่อศิลปินจริงลงใน Prompt ห้ามโคลนเสียงโดยไม่ได้รับอนุญาต และแจ้งเงื่อนไขลิขสิทธิ์แต่ละแพลตฟอร์มตามจริงโดยไม่การันตี 100%
- **Read-Only Stocks & Non-Destructive Config:** ปกป้องไฟล์ดิบใน `stocks/` และสำรองไฟล์ `.bak` ทุกครั้งก่อนผสาน MCP Config
- **Verified Evidence Only (Iron Law):** รายงานเฉพาะ Track ID, URL, BPM, ความยาว และค่า LUFS ที่วัดได้จริงจากเครื่องมือและ `ffprobe`

---

## คู่มือฉบับเต็ม

อ่านคู่มือทีละขั้นตอน ตัวอย่าง JSON Assembly Plan แบบ Beat-Match + Stem Mixer, วิธีเปิด OSC บน Ardour, คู่มือส่งงาน GPU ขึ้น Google Colab ผ่าน Google Drive Sync, ตาราง 16 Vibe Recipes, รายงานทักษะทั้ง 14 โมดูล และวิธีแก้ปัญหาได้ที่ **[MANUAL.md](MANUAL.md)**
