# คู่มือการใช้งานฉบับสมบูรณ์ — Vibe Music Producer Agent Harness (MANUAL)

คู่มือนี้อธิบายขั้นตอนการใช้งาน **Vibe Music Producer** ตั้งแต่ระดับเริ่มต้นจนถึงโปรดิวเซอร์มืออาชีพ ครอบคลุม **3 โหมดการทำงาน (Automatic / Manual Master Prompt / Hybrid Assembly)**, **การแต่งเพลงแบบ Vibe + Multi-Track (เลียนแบบมนุษย์)**, **การตั้งค่า 3 MCP ฟรีอัตโนมัติ**, **การเชื่อมต่อแพลตฟอร์มทั้ง 7 กลุ่ม (29+ แพลตฟอร์ม)**, **ชุดเครื่องมือ Pro Studio 5 ด้าน**, รายงานการคัดเลือกทักษะจากคลัง AI Skills, และวิธีแก้ปัญหาที่พบบ่อย

---

## 1. แนวคิด "Vibe Producing" และผังการทำงานครบวงจร

**Vibe Producing** คือการสั่งสร้างงานดนตรีด้วยภาษาธรรมชาติง่ายๆ คล้าย Vibe Coding คุณไม่จำเป็นต้องจำข้อจำกัดตัวอักษรของแต่ละแพลตฟอร์มหรือเขียน FFmpeg Filter เอง เพียงบอกอารมณ์ เรื่องราว เลือกสูตรจาก **16 Vibe Recipes** หรือส่งไฟล์เสียงดิบมา Agent จะจัดการตั้งแต่ต้นจนจบถึงชุดพร้อมเผยแพร่ (**Release Kit**)

```mermaid
flowchart TD
    Start["1. รับคำสั่ง Vibe / Reference Audio / Vibe Recipe"] --> LyricsQ{"ให้แต่งเนื้อเพลงให้ไหม?<br/>(แต่งให้ / มีเนื้อแล้ว / บรรเลง)"}
    LyricsQ --> TrackQ{"Single-Track หรือ<br/>Vibe + Multi-Track?"}
    TrackQ -- "Single-Track" --> Mode{"2. เลือกโหมดการทำงาน"}
    TrackQ -- "Vibe + Multi-Track" --> MT["4-Stage Multi-Track Plan<br/>Ideation -> Stem Split -> Overdub/MIDI -> Mix"]
    MT --> Mode

    Mode -- "Mode 1" --> Auto["<b>Mode 1: Automatic</b><br/>เช็ก 3 MCP ฟรี / Suno / ElevenLabs / API / CLI<br/>Approval Gate -> สร้างไฟล์จริง"]
    Mode -- "Mode 2" --> Manual["<b>Mode 2: Manual Master Prompt</b><br/>แปล Prompt เฉพาะทุกแพลตฟอร์ม<br/>ส่งออกไฟล์สะอาดลง ./output/"]
    Mode -- "Mode 3" --> Hybrid["<b>Mode 3: Hybrid Assembly</b><br/>FFprobe + BPM Beat-Match + Demucs Stems<br/>Crossfade / Pan / Mute-Solo / Duck / -14 LUFS"]

    Manual --> UserDo["ผู้ใช้สร้างไฟล์ดิบ/Stems จากเว็บที่ชอบ<br/>แล้ววางใน stocks/project-slug/"]
    UserDo --> Hybrid

    Auto --> Log["3. ตรวจ Ground Truth & บันทึก tracks/<br/>+ ส่งออก Release Kit (.lrc/.srt/Cover/Manifest)"]
    Hybrid --> Log
```

---

## 2. การเตรียมเครื่อง & ตั้งค่า 3 MCP ฟรีอัตโนมัติ (Zero API Key / Zero Credit Card)

### 2.1 ตรวจความพร้อมของระบบ
```bash
python scripts/platform_router.py status
```
ระบบจะตรวจหา `Python 3.10+`, `FFmpeg/FFprobe`, `npx`, `uvx`, `mmx`, MCP Config และตัวแปร `.env` แบบ **Read-Only** (ไม่พิมพ์ค่า Secret และไม่เสียเครดิต)

### 2.2 ตั้งค่า 3 MCP ฟรีเริ่มต้นอัตโนมัติ (`free-3mcp-bootstrap`)
หากเครื่องยังไม่มี **3 MCP ฟรีที่ใช้งานได้ทันทีโดยไม่ต้องใช้ API Key หรือบัตรเครดิต**:
1. **SFXMint** (`https://sfxmint.com/mcp`) — ดึง SFX แบบ **CC0 Public Domain** ทันที (Keyless)
2. **Soundza** (`https://mcp.soundza.com/mcp/oauth`) — ดึง **Ambience, SFX และ Music Loops** ฟรีเชิงพาณิชย์ผ่าน OAuth
3. **Audionaut** (`npx -y audionaut-mcp`) — คุม **Multi-Track Editor + แยก Stems ในเครื่อง** พร้อม **Undo Step** ทุกคำสั่ง

รันคำสั่งตรวจและผสาน Config อัตโนมัติ (**คง MCP เดิมของผู้ใช้ไว้ครบ 100% + สำรองไฟล์ `.bak` ก่อนเขียนเสมอ**):
```bash
# 1) ตรวจว่ายังขาด MCP ฟรีตัวไหนใน Antigravity / agy / Claude Desktop / Cursor
python scripts/bootstrap_free_mcps.py check --client all

# 2) พรีวิวการผสาน Config แบบ Dry-Run (ยังไม่เขียนลงดิสก์)
python scripts/bootstrap_free_mcps.py install --client antigravity

# 3) บันทึกจริง (รองรับ --client antigravity | agy | claude-desktop | cursor | all)
python scripts/bootstrap_free_mcps.py install --client antigravity --apply

# ทางแก้หาก Client ติดปัญหา OAuth HTTP โดยตรง (ใช้ mcp-remote)
python scripts/bootstrap_free_mcps.py install --client antigravity --use-mcp-remote --apply
```
หลังบันทึกให้ **Restart AI Client**, กด Authorize ฟรี 1 ครั้งสำหรับ Soundza และเปิดแอป Audionaut เมื่อใช้งานตัดต่อ Multi-Track

---

## 3. คู่มือการใช้งานทั้ง 3 โหมดแบบละเอียด

### 3.1 Mode 1: Automatic Mode (โหมดอัตโนมัติเต็มรูปแบบ)
1. **สั่งงานแบบ Vibe Coding:** เช่น *"Mode 1: แต่งเพลง T-Pop 120 BPM เรื่องแอบชอบเพื่อนร่วมงาน สร้างด้วย Suno"* หรือ *"Mode 1: สร้างเพลง Cyberpunk 45 วินาทีไม่มีคนร้องด้วย Stable Audio"*
2. **ผ่าน Approval Gate (บังคับก่อนใช้เครดิต):** Agent จะแสดง Platform, Title, Style Prompt (พร้อมนับตัวอักษร), Lyrics/Duration และเงื่อนไขสิทธิ์ให้คุณยืนยันก่อนเรียกเครื่องมือทุกครั้ง
3. **ตัวอย่างคำสั่ง `scripts/api_connectors.py` โดยตรง:**
```bash
# ElevenLabs Music REST API (ต้องมี ELEVENLABS_API_KEY ใน .env)
python scripts/api_connectors.py elevenlabs --prompt "Warm Thai Indie Pop, 92 BPM, breathy female vocal, Rhodes piano, soft drums" --duration 90 --out exports/demo/eleven_v1.mp3 --confirm-spend

# Stable Audio 2 REST API (ต้องมี STABILITY_API_KEY ใน .env)
python scripts/api_connectors.py stable-audio --prompt "Cyberpunk synthwave chase theme, 128 BPM, analog bass, punchy drums, no vocals" --negative-prompt "vocals, singing, muddy mix" --duration 45 --format wav --out stocks/cyber/01_bgm.wav --confirm-spend

# MiniMax Music via mmx CLI (ผ่าน mmx auth login และมีสิทธิ์ paid music API)
python scripts/api_connectors.py minimax --prompt "Cinematic orchestral tension building to heroic brass climax, 110 BPM" --instrumental --out stocks/epic/01_score.mp3 --confirm-spend

# SFXMint Keyless CC0 SFX Search & Download (ฟรี ไม่ต้องใช้ API Key)
python scripts/api_connectors.py sfxmint-search --query "cinematic riser" --format wav --limit 3
python scripts/api_connectors.py sfxmint-download --url "<URL จากผลค้นหา>" --out stocks/cyber/02_riser.wav

# Local Meta MusicGen ฟรีบนเครื่องตัวเอง (ต้องติดตั้ง torch, transformers, scipy)
python scripts/api_connectors.py musicgen-local --prompt "Cozy lo-fi hip hop beat with dusty vinyl and Rhodes chords, 78 BPM" --duration 20 --out stocks/lofi/01_loop.wav
```

---

### 3.2 Mode 2: Manual Master Prompt Mode (ไม่ต้องใช้ API Key หรือ MCP)
เหมาะสำหรับแพลตฟอร์มเว็บทุกค่าย (โดยเฉพาะ Udio, Google Flow Music, Soundraw, AIVA, Riffusion, Tunee, Freebeat, Boomy หรือ Suno เว็บ):
1. พิมพ์ไอเดียสั้นๆ เช่น *"Mode 2: อยากทำเพลง Rock ผสมออร์เคสตรา สไตล์อนิเมะ ขอ Master Prompt สำหรับ Suno, Udio และ ElevenLabs"*
2. Agent จะคำนวณห้องดนตรี ($T_{\text{bar}} = \frac{240}{\text{BPM}}$), วางตาราง Energy Map, แต่งเนื้อร้องพร้อม Metatags และแปลงเป็น **Copy-Paste Master Prompt** ตามขีดจำกัดตัวอักษรของแต่ละค่าย
3. ส่งออกไฟล์สะอาด UTF-8 ลง `./output/<YYYY-MM-DD>-<slug>-master-prompt.md` เพื่อคัดลอกไปเจนแล้วนำไฟล์เสียงกลับมาประกอบใน **Mode 3**

---

### 3.3 Mode 3: Hybrid Assembly Mode (ประกอบงานจาก Stock Files / Stems ด้วย FFmpeg)
ผสานไฟล์ดิบจากหลายแพลตฟอร์มเข้าด้วยกัน พร้อม **Auto Beat-Match (`source_bpm`/`target_bpm`)**, **Pitch-Shift (`pitch_semitones`)**, **Stem Mixer (`pan`, `mute`, `solo`)**, **Sidechain Auto-Ducking**, **EQ Polish** และ **EBU R128 Mastering**

1. **วางไฟล์ดิบลง `stocks/<project-slug>/`** *(Read-Only — Agent จะไม่แก้ไขหรือลบไฟล์ต้นฉบับ)*
2. **ตรวจสอบไฟล์ดิบด้วย FFprobe:**
   ```bash
   python scripts/audio_assembler.py inspect stocks/midnight-drive --format markdown
   ```
3. **ยืนยัน JSON Assembly Plan (`temp/<slug>-plan.json`):**
   ```json
   {
     "project_slug": "midnight-drive",
     "title": "Midnight Drive (Hybrid Beat-Matched Master)",
     "stocks_dir": "stocks/midnight-drive",
     "sequence": [
       {
         "file": "01_intro_stable_audio_118bpm.wav",
         "start": 0.0,
         "end": 16.0,
         "source_bpm": 118,
         "target_bpm": 120,
         "pitch_semitones": 0.0,
         "gain_db": -1.0,
         "fade_in": 1.5,
         "crossfade_sec": 2.0
       },
       {
         "file": "02_main_suno_120bpm.mp3",
         "start": 0.0,
         "end": 145.0,
         "gain_db": 0.0,
         "crossfade_sec": 2.0
       },
       {
         "file": "03_outro_aiva.wav",
         "start": 0.0,
         "end": 18.0,
         "gain_db": -1.5,
         "fade_out": 3.0
       }
     ],
     "layers": [
       {
         "file": "04_sfx_riser_sfxmint.wav",
         "offset_sec": 13.5,
         "gain_db": -4.0,
         "pan": 0.25,
         "mute": false,
         "solo": false,
         "highpass_hz": 120
       }
     ],
     "ducking": {
       "enabled": false,
       "vocal_file": "05_voiceover.wav",
       "vocal_offset_sec": 4.0,
       "vocal_gain_db": 1.0,
       "threshold": 0.03,
       "ratio": 4.0
     },
     "polish": {
       "highpass_hz": 35,
       "de_mud_250hz_db": -1.5,
       "presence_3khz_db": 1.0,
       "gentle_compress": true
     },
     "master_preset": "streaming"
   }
   ```
4. **สั่งประกอบและมาสเตอร์:**
   ```bash
   python scripts/audio_assembler.py assemble --plan temp/midnight-drive-plan.json --out-dir exports/midnight-drive
   ```
   ผลลัพธ์: `exports/<slug>/<slug>-master.wav` (48kHz/24-bit), `exports/<slug>/<slug>-master.mp3` (320kbps) และรายงานตรวจสอบ FFprobe ใน `./output/<YYYY-MM-DD>-<slug>-assembly-report.md`

#### มาตรฐานความดังเสียง (Mastering Presets)

| Preset | Integrated Loudness | True Peak | LRA | เหมาะสำหรับ |
| :--- | :--- | :--- | :--- | :--- |
| `streaming` *(แนะนำ)* | `-14.0 LUFS` | `-1.0 dBTP` | `11` | Spotify, YouTube, Apple Music, TikTok, Reels |
| `broadcast` | `-23.0 LUFS` | `-1.0 dBTP` | `7` | โทรทัศน์, พอดแคสต์ Broadcast, ภาพยนตร์ |
| `club` | `-9.0 LUFS` | `-0.5 dBTP` | `8` | EDM, Phonk, Club, Festival Track |
| `raw` | ไม่ปรับ `loudnorm` | คงเดิม | คงเดิม | ส่งออกไปมาสเตอร์ต่อใน DAW ภายนอก |

---

## 4. คู่มือการแต่งเพลงแบบ "Vibe + Multi-Track" (เลียนแบบมนุษย์)

Agent จะถามคุณตั้งแต่เริ่มโปรเจกต์เสมอว่าต้องการแต่งแบบ **Single-Track (รวมก้อนเดียว จบเร็ว)** หรือแบบ **Vibe + Multi-Track (แยกแทร็ก Stems/MIDI แก้เฉพาะชิ้น Overdub และมิกซ์แยกแทร็ก)**

```mermaid
flowchart LR
    MT1["<b>1. Ideation</b><br/>บรีฟ Vibe + เนื้อร้อง<br/>เจนเดโมตั้งต้น 1-2 เวอร์ชัน"] --> MT2["<b>2. Stem Split</b><br/>แยก Vocal / Drums / Bass<br/>(AI DAW / Audionaut / Demucs)"]
    MT2 --> MT3["<b>3. Overdub & MIDI</b><br/>Mute ชิ้นที่ไม่ชอบ<br/>เจนซ่อมเฉพาะแทร็ก / แก้ MIDI"]
    MT3 --> MT4["<b>4. Mix & Master</b><br/>Volume / Pan / Automation<br/>Free DAW MCP หรือ FFmpeg"]
```

### 5 แพลตฟอร์ม AI DAW สำหรับ Vibe + Multi-Track

| แพลตฟอร์ม AI DAW | ความสามารถเด่นแบบ Multi-Track | หมายเหตุแพ็กเกจ |
| :--- | :--- | :--- |
| **Suno Studio** | Browser DAW สูงสุด **16 แทร็ก**, แก้ MIDI, วาด Automation, เจนซ่อมเฉพาะท่อน/เฉพาะชิ้น, แชตสร้าง Custom Plugins | ฟีเจอร์ DAW เต็มรูปแบบอยู่ในแพ็กเกจ **Premier (เสียเงิน)** |
| **Soundverse AI Studio** | Multi-track Timeline + ผู้ช่วย **Agent One** สั่งพิมพ์เขียนไลน์ MIDI, เพิ่มแทร็ก, ตัดต่อ, ปรับ EQ, Layering ทีละชิ้น | ฟีเจอร์ Multi-track เต็มรูปแบบอยู่ในแพ็กเกจเสียเงิน |
| **Veena Studio** | AI Co-Producer สร้างทีละองค์ประกอบ (Beat $\rightarrow$ Chords $\rightarrow$ Melody $\rightarrow$ Arrangement) เป็นแทร็กแยก | ตรวจสิทธิ์การส่งออก Stems ตามแพ็กเกจ |
| **ACE Studio** | สร้าง AI Instruments & เสียงร้องสังเคราะห์จากโน้ต MIDI แยกแทร็ก + ปลั๊กอิน **ACE Bridge** เชื่อม Logic/Cubase/FL Studio | มีค่าบริการ เหมาะกับสายทำเพลงระดับสตูดิโอ |
| **MusicCreator AI DAW** | AI MIDI Editor (Piano Roll) ปรับ Velocity + Stem Splitter ส่งออก MIDI/WAV เข้า DAW อื่นได้ | ตรวจสิทธิ์แพ็กเกจก่อนส่งออกเชิงพาณิชย์ |

---

## 5. คู่มือเชื่อมต่อแพลตฟอร์มทั้ง 7 กลุ่ม (MCP, OAuth, API, CLI & Free DAWs)

### 5.1 การตั้งค่า Cloud Music MCP (Suno, ElevenLabs, Hugging Face + SFXMint/Soundza)
- **Antigravity Desktop:** ดูแม่แบบเต็มใน `config/mcp_templates/antigravity_desktop_mcp.json` (ไฟล์เป้าหมาย `~/.gemini/antigravity/mcp_config.json` ใช้ key `"serverUrl"`)
- **`agy` CLI:** ดูแม่แบบเต็มใน `config/mcp_templates/agy_cli_settings.json` (ไฟล์เป้าหมาย `~/.gemini/settings.json` ใช้ key `"httpUrl"`)
- **กรณีติดปัญหา OAuth:** ใช้ `npx -y mcp-remote <endpoint>` แทน HTTP โดยตรง

### 5.2 การตั้งค่า REST API & CLI (`.env`)
คัดลอก `.env.example` เป็น `.env` แล้วใส่เฉพาะ Key ที่ใช้งาน:
- `ELEVENLABS_API_KEY`, `STABILITY_API_KEY`, `GEMINI_API_KEY` (ใช้ `google-genai` SDK), `MINIMAX_API_KEY` (หรือ `mmx auth login`), `MUREKA_API_KEY`, `SONAUTO_API_KEY`, `MUSICGPT_API_KEY`, `BEATOVEN_API_KEY`, `MUBERT_API_KEY`, `HF_TOKEN`

### 5.3 การตั้งค่าแอปตัดต่อเสียง & DAW ฟรี/Open-Source ผ่าน MCP (`scripts/daw_mcp_setup.py`)

| แอป / MCP Server | จุดเด่นสำคัญ | คำสั่ง MCP หลัก | คำแนะนำเริ่มต้น |
| :--- | :--- | :--- | :--- |
| **Audionaut** (`audionaut-mcp`) | Open-source Win/Mac/Linux, **Native MCP** คำสั่งเดียว, แยก Stems ในเครื่อง, ทุกการแก้เป็น **Undo Step** | `npx -y audionaut-mcp` | **แนะนำอันดับ 1** ติดตั้งไวและคุมงานลื่นสุด |
| **Audacity 4 + `Audacity4-MCP`** | โปรแกรมตัดต่อฟรีระดับตำนาน คุมได้กว่า **140 คำสั่ง** (ตัดต่อ, FX, Noise Reduction, Real-Time Mastering) | `uvx audacity4-mcp` | เด่นแต่งเสียงร้อง ลบเสียงรบกวน และมาสเตอร์ |
| **Ardour + `ardour-mcp`** | Full Open-Source Multi-Track DAW เชื่อมผ่าน **OSC (`127.0.0.1:3819`)** คุม Transport, Gain/Trim, Mute/Solo และเมนู | `uvx ardour-mcp` | เด่นทำเพลง Multi-Track จริงจัง + ปลั๊กอิน VST/LV2 |
| **`audio-studio-mcp`** | รัน **Stable Audio Open บนเครื่องฟรี** (ไม่ใช้ API Key) เจน BGM/SFX ลงเครื่องแล้วดึงเข้า DAW ต่อได้ทันที | `uvx audio-studio-mcp` | คู่หูเจนวัตถุดิบฟรีป้อนเข้า DAW |

```bash
# ตรวจความพร้อมและสร้าง JSON Config / คำสั่ง claude mcp add ตาม OS และ Client
python scripts/daw_mcp_setup.py check
python scripts/daw_mcp_setup.py generate-config --client antigravity --daws audionaut,audacity4,ardour,audio-studio
python scripts/daw_mcp_setup.py generate-config --client claude-code --daws audionaut,ardour,audio-studio
```
> **การเปิด OSC ใน Ardour:** เข้าเมนู `Edit` $\rightarrow$ `Preferences` $\rightarrow$ `Control Surfaces` $\rightarrow$ ติ๊กเปิด **Open Sound Control (OSC)** (พอร์ต `3819` บน `127.0.0.1`)

### 5.4 ตารางช่วยเลือกแพลตฟอร์มตามโจทย์ (Quick Decision Matrix)

| โจทย์ของคุณ | แพลตฟอร์มแนะนำอันดับ 1–2 | โหมดแนะนำ |
| :--- | :--- | :--- |
| เพลงไทยมีเนื้อร้อง ครบจบเร็ว แยก Stems ได้ | **Suno**, **ElevenLabs Music** | Mode 1 / Mode 2 |
| เน้นลิขสิทธิ์พาณิชย์ชัด เสียงร้องคมระดับสตูดิโอ | **ElevenLabs Music** | Mode 1 / Mode 2 |
| ปรับแก้ดนตรีละเอียดทีละท่อน / Multi-Track บนเว็บ | **Suno Studio**, **Soundverse**, **Udio**, **Mureka** | Mode 2 $\rightarrow$ Mode 3 |
| ทำ Multi-Track & แยก Stems ฟรี 100% บนเครื่อง | **Audionaut MCP**, **Ardour MCP**, **Demucs** | Mode 1 / Mode 3 |
| คุยปรับฟีลเพลงไปเรื่อยๆ / ทำคู่กับภาพและ MV | **Google Flow Music**, **Freebeat**, **Tunee** | Mode 2 $\rightarrow$ Mode 3 |
| ดนตรีคลอคลิป YouTube / พอดแคสต์ เลี่ยง Content ID | **Soundraw**, **Stable Audio**, **Beatoven.ai** | Mode 1 / Mode 2 $\rightarrow$ Mode 3 |
| เพลงภาพยนตร์ / เกม / ออร์เคสตรา ส่งออก MIDI เข้า DAW | **AIVA**, **Stable Audio**, **ACE Studio** | Mode 2 $\rightarrow$ Mode 3 |
| รันฟรีบนเครื่อง / ฝังในแอป Vibe Coding | **Meta MusicGen**, **Google Lyria API**, **`audio-studio-mcp`** | Mode 1 / Mode 2 |
| หา SFX, Riser, Ambience ฟรีมาประกอบงาน | **SFXMint (CC0)**, **Soundza (Free Commercial)** | Mode 1 (3 MCP ฟรี) $\rightarrow$ Mode 3 |

---

## 6. ชุดเครื่องมือ Pro Studio Toolkit (ครบทั้ง 5 ฟีเจอร์ขั้นสูง)

| ฟีเจอร์ | คำสั่งใช้งานด่วน | ประโยชน์หลัก |
| :--- | :--- | :--- |
| **1. BPM/Key Analyzer & Auto Beat-Match** | `python scripts/audio_analyzer.py analyze stocks/<slug>/a.wav` <br/> `python scripts/audio_analyzer.py beat-match --source-bpm 118 --target-bpm 120` | วัดจังหวะ, Energy Curve และคำนวณ `source_bpm`/`target_bpm`/`pitch_semitones` ใส่ในแผน `audio_assembler.py` เพื่อผสมคลิปข้ามแพลตฟอร์มให้ลงจังหวะเป๊ะ |
| **2. Local Free Stem Splitter (Demucs)** | `python scripts/stem_splitter.py check` <br/> `python scripts/stem_splitter.py split stocks/<slug>/demo.mp3 --model htdemucs` | แยกไฟล์เพลงเป็น 4–6 Stems ฟรีบนเครื่องตัวเอง พร้อมสร้าง Mode 3 Starter Mix Plan JSON อัตโนมัติ |
| **3. คลัง 16 Vibe Recipes สำเร็จรูป** | `python scripts/preset_manager.py list --format markdown` <br/> `python scripts/preset_manager.py get morlam-ukgarage-132` | เรียกสูตรสำเร็จ 16 แนวเพลงไทย-สากล (Suno Prompt, Universal Brief, BPM, Key, Polish Preset) เริ่มงานไวขึ้น 3 เท่า |
| **4. Release & Distribution Kit** | `python scripts/release_kit.py --spec-json temp/<slug>-release.json` | ส่งออก `lyrics.lrc`, `subtitles.srt`, Cover Art Prompts 3 สัดส่วน (`1:1`, `16:9`, `9:16`) และ `release_manifest.json` พร้อมเช็กลิสต์ AI Disclosure ลง `./output/` |
| **5. Reference-to-Vibe Blueprint** | `python scripts/audio_analyzer.py reference-blueprint stocks/<slug>/ref.mp3 --slug <slug>` | ถอด Energy Arc และ BPM จากไฟล์อ้างอิงหรือไฟล์ฮัมเสียงเป็น Blueprint ต้นฉบับใหม่แบบถูกกฎหมาย (ไม่ก๊อปเมโลดี้/ไม่ใส่ชื่อศิลปิน) |

---

## 6.5 ส่งงานประมวลผล GPU ขึ้น Google Colab ผ่าน Google Drive Folder Sync

สำหรับเครื่อง Local ที่ไม่มีการ์ดจอ (GPU) หรือมี VRAM จำกัด สามารถโยนงาน AI Audio หนักๆ ไปรันบน **Google Colab GPU (T4 / L4 / A100)** ผ่าน **Google Drive Folder Sync (File-Based Watch-Folder Queue)** ได้อย่างปลอดภัยและมีระบบ Auto-Checkpoint ลง Google Drive ทันที

> [!CAUTION]
> **คำเตือนด้าน Terms of Service (TOS) ของ Google Colab:**
> - การเปิด **Remote SSH** บน Colab ใช้ได้เฉพาะแพ็กเกจแบบเสียเงิน (**Colab Pro / Pro+ / Google AI Pro / Ultra**) เท่านั้น **ห้ามใช้กับ Colab Free Tier โดยเด็ดขาดเพราะผิด Terms of Service ของ Google**
> - แนะนำให้ติดตั้ง **Google Drive for Desktop** บนเครื่อง Local เพื่อใช้งานระบบ **Google Drive Folder Sync** ของโปรเจกต์นี้แทน (ปลอดภัยตาม TOS 100% ไม่ต้องเปิดพอร์ตหรือทำ SSH Tunnel)

```mermaid
flowchart LR
    L1["Local Agent<br/>colab_gdrive_worker.py"] --> L2{"heartbeat.json<br/>Online?"}
    L2 -- "Offline / Stale" --> L3["Local CPU Fallback"]
    L2 -- "Online (GPU)" --> L4["Atomic Stage -> Drive/queue/"]
    L4 --> L5["Colab Daemon ประมวลผล<br/>Demucs / MusicGen / MIDI / Master"]
    L5 --> L6["Drive/completed/ -> ซิงก์กลับ + FFprobe Verify"]
```

### ขั้นตอนติดตั้งและทดสอบ (4 ขั้นตอน)
1. ติดตั้ง **Google Drive for Desktop** บนเครื่อง Local และล็อกอินบัญชี Google เดียวกับ Colab
2. ตั้งค่า `.env`: เปิด `COLAB_GDRIVE_ENABLED=true` และกำหนด `COLAB_GDRIVE_BRIDGE_DIR` ให้ชี้ไปยังโฟลเดอร์ `MyDrive/vibe-music-producer-bridge` ที่ Mount บนเครื่อง
3. อัปโหลด `colab/colab_gdrive_daemon.py` ลง `MyDrive/vibe-music-producer-bridge/daemon/` แล้วเปิด `colab/Vibe_Producer_GDrive_Worker.ipynb` บน Google Colab เลือก Runtime แบบ GPU และกดรัน Cell 1 $\rightarrow$ 2 $\rightarrow$ 3
4. ตรวจสอบสถานะและจำลองการทำงานบนเครื่อง (ไม่ต้องเปิด Colab):
   ```bash
   python scripts/colab_gdrive_worker.py status
   python scripts/colab_gdrive_worker.py --simulate-local
   ```

### ตัวอย่างการส่งงาน GPU Offload
```bash
# 1) แยก 6 Stems ด้วย Demucs บน Colab GPU (สลับ Local อัตโนมัติถ้า Colab ปิด)
python scripts/stem_splitter.py split stocks/<slug>/song.mp3 --slug <slug> --model htdemucs_6s --compute auto --confirm-compute

# 2) สร้างเพลงด้วย MusicGen-Large หรือ Stable Audio Open บน Colab GPU (ไม่เสียค่า API)
python scripts/api_connectors.py colab-musicgen --prompt "Atmospheric synthwave night drive, 108 BPM" --duration 25 --out exports/<slug>/mg.wav
python scripts/api_connectors.py colab-stable-audio --prompt "Cinematic rain and warm strings bed" --duration 30 --out exports/<slug>/sa.wav

# 3) แปลงไฟล์ Stem เป็น MIDI (Basic Pitch) หรือ AI Mastering เทียบ Reference (Matchering)
python scripts/colab_gdrive_worker.py run --task midi --input tracks/<slug>/stems/piano.wav --output tracks/<slug>/midi
python scripts/colab_gdrive_worker.py run --task master --input exports/<slug>/mix.wav --reference stocks/<slug>/ref.wav --output exports/<slug>/ai_master
```

---

## 7. รายงานการสแกนและคัดเลือกทักษะจากคลัง AI Skills (14 Modular Skills)

จากการสแกนคลังทักษะมาตรฐาน (`antigravity-awesome-skills`, `antigravity-skills`, และ `forensic-ai-skills`) ร่วมกับข้อกำหนดแพลตฟอร์มและหลักการแต่งเพลงไทยมืออาชีพ ได้สังเคราะห์เป็น **14 Modular Skills** ใน `.agents/skills/`:

| # | ทักษะใน Agent (`.agents/skills/`) | แหล่งต้นทางที่คัดเลือก / สังเคราะห์ | สิ่งที่นำมาปรับใช้ใน Agent |
| :--- | :--- | :--- | :--- |
| 1 | `vibe-brainstorming` | `brainstorming`, `pro-motion` (`audio-first.md`) | Vibe Intake (ถาม Single-Track vs Multi-Track), Genre Fusion ทั่วโลก และ 3 ทิศทาง |
| 2 | `universal-lyricist` | อัปเกรด `thai-intl-lyricist` + `pro-motion` | ฉันทลักษณ์ไทย-สากลทุกแนว คุมพยางค์ และ Universal Metatags |
| 3 | `lyrics-to-song-blueprint` | `suno-lyrics-to-song`, `pro-motion` (`audio-plan.md`) | แปลงข้อความดิบ/ไดอารี่เป็น Blueprint พร้อมสูตรห้องดนตรีและตาราง Energy Map |
| 4 | `multi-platform-connectors` | `mmx-cli`, `gemini-api-dev`, `hf-mcp`, `muapi-media`, `mcp-config-guard`, `mcp-wire-check` | แผนที่เชื่อมต่อทั้ง 7 กลุ่ม (MCP, OAuth, API, `mmx` CLI, `google-genai`, HF MCP) |
| 5 | `master-prompt-architect` | `prompt-engineering-patterns`, `enhance-prompt`, `pro-motion` (§4), `suno-studio-producer` | เครื่องยนต์ **Mode 2** แปล Vibe เป็น Master Prompt เฉพาะทุกแพลตฟอร์มลง `./output/` |
| 6 | `sfx-ambience-library` | `sfxmint`, `soundza` | เชื่อมต่อคลัง SFX ฟรีจริง **SFXMint (CC0)** และ **Soundza (OAuth)** + บันทึก SHA256/License |
| 7 | `hybrid-audio-assembly` | `media-use` (`mixing.md`, `local.md`), `pro-motion` (§5 Post) | เครื่องยนต์ **Mode 3**: Inspect LUFS, Beat-Match, Crossfade, Stem Mix (`pan`/`mute`/`solo`), Ducking, EQ และ Master |
| 8 | `studio-quality-auditor` | `mcp-config-guard` + HarnessMaster Production Standards | บังคับใช้ 8 Golden Pillars (Mermaid Guardian, Clean Export, Grounding Oracle, Red-Flag Gate, Cache, 3-Tier Persona, Zero-Test) |
| 9 | `multitrack-vibe-composer` | สังเคราะห์จาก `Vibe _Multi-Track.txt` + `pro-motion` | ระบบถามคัดกรอง Single-Track vs Multi-Track, เวิร์กโฟลว์ 4 ขั้นตอนแบบมนุษย์ และ 5 AI DAWs |
| 10 | `free-daw-mcp-setup` | สังเคราะห์จาก `daw_mcp_free.txt` + `mcp-config-guard` | ตั้งค่า Audionaut, Audacity 4, Ardour (OSC) และ `audio-studio-mcp` ผ่าน `scripts/daw_mcp_setup.py` |
| 11 | `free-3mcp-bootstrap` | สังเคราะห์จาก `sfxmint`, `soundza`, `daw_mcp_free.txt` | ตรวจและผสาน **3 MCP ฟรีอัตโนมัติ** (SFXMint / Soundza / Audionaut) โดยไม่ทับของเดิมและสำรอง `.bak` |
| 12 | `studio-pro-toolkit` | สังเคราะห์จาก `pro-motion`, `media-use` + Local FFmpeg/Demucs | คู่มือ 5 เครื่องมือ Pro: BPM/Key Beat-Match, Demucs Stems, 16 Vibe Recipes, Release Kit และ Reference Blueprint |
| 13 | `thai-prose-songwriter` | Custom Thai Songwriting Standard (Prose-to-Lyrics) | แปลงข้อความร้อยแก้วเป็นเนื้อเพลงไทย (กลอนเพลง/กลอนสุภาพ 6–9 พยางค์) รักษา Core Meaning ครบ 100% พร้อม 4-Step Workflow และตารางตรวจความครบถ้วนท้ายเพลง |
| 14 | `colab-gdrive-offload` | Google Drive Folder-Sync GPU Offload Spec | ส่งงาน Demucs 6-Stems, MusicGen-Large, Stable Audio Open, Basic Pitch MIDI และ Matchering ไปรันบน Colab GPU พร้อมคำเตือน TOS และ Google Drive for Desktop |

---

## 8. โมดูลแกนกลางใน `harness/` และ `scripts/`

| ไฟล์ | ประเภท | หน้าที่หลัก |
| :--- | :--- | :--- |
| `harness/mermaid_guardian.py` | Guardrail | ตรวจและซ่อมแผนภาพ Mermaid ให้รองรับภาษาไทย/Unicode 100% |
| `harness/document_exporter.py` | Guardrail | ตรวจจับและห้ามตาราง/แผนภาพ ASCII รวมถึงบังคับใช้ Clean File Gate |
| `harness/cache.py` | Resilience | แคช 2 ชั้น (L1 LRU RAM + L2 SQLite WAL + zlib) สำหรับข้อมูล `ffprobe` และการวิเคราะห์ |
| `harness/grounding_oracle.py` | Safety Oracle | ดักจับ Secret Leak, ชื่อศิลปิน/การโคลนเสียง, คำสั่งลบ `stocks/` และคำการันตี 100% |
| `harness/test_guardian.py` | FinOps | บังคับใช้นโยบายประหยัด Token (Zero-Test by Default) |
| `scripts/bootstrap_free_mcps.py` | Auto-Bootstrap | ตรวจและผสาน 3 MCP ฟรี (SFXMint, Soundza, Audionaut) อัตโนมัติพร้อม `.bak` backup |
| `scripts/platform_router.py` | Mode 1 & 2 Engine | เช็กสถานะ MCP/Env, แนะนำแพลตฟอร์ม (`--multitrack`, `--free-daw`) และส่งออก Master Prompt Pack |
| `scripts/daw_mcp_setup.py` | Free DAW MCP Engine | ตรวจและสร้าง MCP Config สำหรับ Audionaut, Audacity 4, Ardour (OSC) และ `audio-studio-mcp` |
| `scripts/api_connectors.py` | Mode 1 Engine | เรียก ElevenLabs, Stable Audio 2, MiniMax `mmx`, SFXMint CC0 และ Local MusicGen |
| `scripts/audio_assembler.py` | Mode 3 Engine | ตรวจ `stocks/` ด้วย FFprobe, Auto Beat-Match/Pitch-Shift, Stem Mix (`pan`/`mute`/`solo`), Ducking, EQ และ Master |
| `scripts/audio_analyzer.py` | Pro Analysis Engine | วัด BPM/Key/Energy Curve, คำนวณ Beat-Match และถอด Reference Blueprint ลง `./output/` |
| `scripts/stem_splitter.py` | Local Stems Engine | แยก 4–6 Stems ฟรีในเครื่องด้วย Meta Demucs + สร้าง Mode 3 Starter Plan |
| `scripts/preset_manager.py` | Preset Engine | เรียกใช้คลัง 16 Vibe Recipes จาก `presets/vibe_recipes.json` |
| `scripts/release_kit.py` | Release Engine | สร้าง `.lrc`, `.srt`, Cover Art Prompts 3 สัดส่วน และ `release_manifest.json` ลง `./output/` |
| `scripts/colab_gdrive_worker.py` | Colab GPU RPC Client | ตรวจ `heartbeat.json`, ส่งงาน Atomic เข้า Google Drive `queue/`, ตรวจ `ffprobe` และรองรับ `--simulate-local` |
| `colab/colab_gdrive_daemon.py` | Colab GPU Daemon | สคริปต์ฝั่ง Colab อัปเดต `heartbeat.json` ทุก 15s และรัน Demucs / MusicGen / Stable Audio / Basic Pitch / Matchering |
| `colab/Vibe_Producer_GDrive_Worker.ipynb` | Colab Notebook | Notebook พร้อมรันบน Google Colab GPU สำหรับ Mount Google Drive ติดตั้งไลบรารีและสตาร์ท Daemon |

---

## 9. การแก้ปัญหาที่พบบ่อย (Troubleshooting & FAQ)

| อาการที่พบ | สาเหตุที่เป็นไปได้ | วิธีแก้ไข |
| :--- | :--- | :--- |
| **หน้าต่างล็อกอิน OAuth ของ Suno หรือ Soundza ไม่เด้ง** | Client ไม่รองรับ Streamable HTTP OAuth โดยตรง | รัน `bootstrap_free_mcps.py install --use-mcp-remote --apply` หรือสลับไปใช้ `npx -y mcp-remote <endpoint>` แล้ว Restart โปรแกรม |
| **กลัวสคริปต์ตั้งค่า 3 MCP ฟรีจะลบ MCP เดิมทิ้ง** | กังวลเรื่องการเขียนทับไฟล์ Config | `bootstrap_free_mcps.py` ผสานเฉพาะตัวที่ขาดแบบ **Non-Destructive** และสร้างไฟล์สำรอง `*.bak` อัตโนมัติก่อนบันทึกทุกครั้ง (พรีวิวแบบ Dry-Run ได้ก่อนเสมอ) |
| **ผสมคลิปจากหลายแพลตฟอร์มแล้วจังหวะไม่ลงห้องกัน** | BPM ต้นทางของแต่ละไฟล์ไม่เท่ากัน | รัน `audio_analyzer.py analyze` หา BPM จริง แล้วใส่ `"source_bpm"` และ `"target_bpm"` (และ `"pitch_semitones"` หากต่างคีย์) ในแผน `audio_assembler.py` |
| **แยก Stems ด้วย `stem_splitter.py` แจ้งว่าไม่พบ `demucs`** | ยังไม่ได้ติดตั้ง Demucs ใน Python environment | รัน `pip install demucs` หรือส่งงานขึ้น **Google Colab GPU** ผ่าน `colab/Vibe_Producer_GDrive_Worker.ipynb` (ต้องติดตั้ง Google Drive for Desktop) หรือใช้ **Audionaut MCP** |
| **Colab GPU Worker แจ้ง `heartbeat is stale` หรือหลุดกลางคัน** | Colab Idle Timeout หรือ Compute Unit หมด | ไฟล์ก่อนหน้าถูก Auto-Checkpoint บน Google Drive แล้ว กดรัน Cell 3 ใน Notebook ใหม่ หรือสลับกลับมารัน Local ด้วย `--compute local` |
| **Ardour MCP เชื่อมต่อไม่ได้** | ยังไม่ได้เปิด OSC หรือพอร์ตไม่ตรง | เปิด Ardour $\rightarrow$ `Edit` $\rightarrow$ `Preferences` $\rightarrow$ `Control Surfaces` $\rightarrow$ ติ๊กเปิด **Open Sound Control (OSC)** พอร์ต `3819` บน `127.0.0.1` |
| **`audio_assembler.py` แจ้งว่าไม่พบ FFmpeg** | ยังไม่ได้ติดตั้ง FFmpeg หรือไม่อยู่ใน `PATH` | ติดตั้งด้วย `winget install Gyan.FFmpeg` (Windows) หรือ `brew install ffmpeg` (macOS) แล้วเปิด Terminal ใหม่ |
| **เสียงร้องหรือเสียงพากย์จมใต้ดนตรีประกอบ** | ความถี่ย่านกลางทับกันหรือเสียงดนตรีดังเกินไป | เปิด `"ducking": {"enabled": true}` และปรับ `polish.presence_3khz_db: 2.0`, `de_mud_250hz_db: -2.0` |
| **รอยต่อระหว่างท่อนใน Mode 3 มีเสียงคลิกหรือสะดุด** | ไม่ได้ใส่ `crossfade_sec` หรือไม่ได้ตัดปลายท่อนที่เงียบ | ตั้งค่า `"crossfade_sec": 1.5` ถึง `2.5` และระบุ `start`/`end` ให้ลงจังหวะห้องดนตรี |
| **อยากแปลงรายงาน `.md` ใน `./output/` เป็นไฟล์ PDF** | ไฟล์ส่งออกเป็น Markdown-Native เพื่อความคมชัดของภาษาไทยและ Mermaid | เปิดไฟล์ด้วย **Obsidian** (Export to PDF), **VS Code** (Markdown PDF / Markdown Preview Enhanced), หรือ **Typora** เพื่อส่งออก PDF ที่รองรับภาษาไทย + Mermaid + สูตรคณิตศาสตร์ 100% |
