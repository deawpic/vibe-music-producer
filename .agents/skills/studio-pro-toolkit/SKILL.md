---
name: studio-pro-toolkit
description: ชุดเครื่องมือโปรดักชันระดับโปร 5 ด้าน — (1) วัด BPM/Key และ Auto Beat-Match, (2) แยก Stems ฟรีในเครื่องด้วย Meta Demucs, (3) คลัง 16 Vibe Recipes สำเร็จรูป, (4) สร้าง Release & Distribution Kit (.lrc/.srt/Cover Art/Manifest), และ (5) วิเคราะห์ Reference Audio เป็น Vibe Blueprint แบบถูกกฎหมาย
---

# Skill: Studio Pro Toolkit (5 Pro Upgrades)

ใช้ทักษะนี้เมื่อผู้ใช้ต้องการความแม่นยำระดับสตูดิโอใน Mode 1, Mode 2, Mode 3 หรือ Vibe + Multi-Track

## 1. BPM / Key Analyzer & Auto Beat-Match (`scripts/audio_analyzer.py` + `audio_assembler.py`)
ใช้เมื่อต้องนำ Stock Files จากหลายแพลตฟอร์มที่มีจังหวะ (BPM) หรือคีย์ต่างกันมาต่อหรือซ้อนกันใน Mode 3:
1. **วิเคราะห์ไฟล์ดิบ (Read-Only):**
   ```bash
   python scripts/audio_analyzer.py analyze stocks/<slug>/01_intro.wav
   ```
   *(รายงาน Duration, LUFS, True Peak, Estimated BPM, Energy Curve และ Musical Key หากติดตั้ง `librosa` — หากไม่มี `librosa` จะไม่เดาคีย์ตามกฎ Grounding Oracle)*
2. **คำนวณอัตรา Time-Stretch / Pitch-Shift:**
   ```bash
   python scripts/audio_analyzer.py beat-match --source-bpm 118 --target-bpm 120 --pitch-semitones 0
   ```
3. **ใส่ลงใน JSON Assembly Plan ของ `scripts/audio_assembler.py`:**
   ระบุ `"source_bpm": 118, "target_bpm": 120, "pitch_semitones": 0` ในรายการ `sequence` หรือ `layers` เพื่อให้ FFmpeg ปรับจังหวะ (`atempo` chain) และคีย์ (`asetrate` + `aresample`) ให้อัตโนมัติก่อนทำ Crossfade!

---

## 2. Local Free AI Stem Splitter (`scripts/stem_splitter.py` — Meta Demucs)
ใช้เมื่อผู้ใช้ต้องการทำ **Vibe + Multi-Track ฟรี 100%** จากไฟล์เพลงรวม 1 ก้อน โดยไม่ต้องสมัคร AI DAW เสียเงิน:
1. **ตรวจความพร้อมเครื่อง:**
   ```bash
   python scripts/stem_splitter.py check
   ```
   *(หากยังไม่ได้ติดตั้ง `demucs` ให้แนะนำคำสั่ง `pip install demucs` หรือเสนอทางเลือก `Audionaut MCP` แทน — ห้ามแอบติดตั้งแพ็กเกจโดยไม่ขออนุญาต)*
2. **แยกเป็น 4 Stems (`htdemucs`) หรือ 6 Stems (`htdemucs_6s`):**
   ```bash
   python scripts/stem_splitter.py split stocks/<slug>/demo.mp3 --slug <slug> --model htdemucs
   ```
   สคริปต์จะบันทึก Stems ลง `stocks/<slug>/stems/` (ไม่แก้ไขต้นฉบับ) และสร้างแผนมิกซ์เริ่มต้น `temp/<slug>-stems-plan.json` พร้อมค่า `gain_db`, `pan`, `mute`, `solo`, `highpass_hz` สำหรับสั่งมิกซ์ต่อใน `audio_assembler.py` ทันที!

---

## 3. คลัง 16 Vibe Recipes สำเร็จรูป (`presets/vibe_recipes.json` + `scripts/preset_manager.py`)
ใช้เมื่อผู้ใช้ต้องการเริ่มไวแบบ Vibe Coding (เช่น *"ใช้สูตร Thai Indie ฝนตก เปลี่ยนเนื้อเรื่องเป็นรถไฟฟ้า"* หรือ *"ขอดูสูตรเพลงทั้งหมด"*):
```bash
# ดูรายการสูตรทั้ง 16 แนว
python scripts/preset_manager.py list --format markdown

# กรองเฉพาะเพลงบรรเลง หรือเฉพาะเพลงมีเสียงร้อง
python scripts/preset_manager.py list --instrumental --format markdown
python scripts/preset_manager.py list --vocals --format markdown

# ดึงรายละเอียดสูตร (Suno Prompt, Universal Brief, BPM, Key, Mode 3 Polish Preset)
python scripts/preset_manager.py get morlam-ukgarage-132
```

---

## 4. Release & Distribution Kit Generator (`scripts/release_kit.py`)
ใช้เมื่อมาสเตอร์เพลงเสร็จแล้วและผู้ใช้ต้องการชุดพร้อมเผยแพร่ (Spotify, YouTube, TikTok, Reels, Steam):
1. สร้างไฟล์สเปก JSON (`temp/<slug>-release-spec.json`) ระบุ `title`, `slug`, `artist`, `genre`, `mood`, `bpm`, `key`, `language`, `master_audio`, `platforms_used`, `sfx_sources`, `visual_theme`, `lyrics`
2. รันเครื่องมือสร้างแพ็กเกจ:
   ```bash
   python scripts/release_kit.py --spec-json temp/<slug>-release-spec.json
   ```
3. ผลลัพธ์ที่ได้ใน `./output/<YYYY-MM-DD>-<slug>-release-kit/` + รายงานสรุป `./output/<YYYY-MM-DD>-<slug>-release-kit.md`:
   - `lyrics.lrc` (เนื้อเพลงพร้อม Timecode สำหรับสตรีมมิง)
   - `subtitles.srt` (ซับไตเติลสำหรับวิดีโอ MV / Reels)
   - `cover_art_prompts.md` (Master Prompt สร้างปก 3 สัดส่วน: `1:1`, `16:9`, `9:16`)
   - `release_manifest.json` (ทะเบียน Metadata, แหล่งที่มาแพลตฟอร์ม/SFX และเช็กลิสต์ AI Disclosure โดยไม่การันตีลิขสิทธิ์ 100%)

---

## 5. Voice-to-Vibe / Reference Audio Blueprint (`scripts/audio_analyzer.py reference-blueprint`)
ใช้เมื่อผู้ใช้ส่งไฟล์ฮัมเมโลดี้หรือเพลง Reference เข้ามาใน `stocks/` เพื่อถอดโครงสร้างอารมณ์มาทำเพลงต้นฉบับใหม่:
```bash
python scripts/audio_analyzer.py reference-blueprint stocks/<slug>/ref.mp3 --slug <slug>
```
- สคริปต์จะสร้างไฟล์สะอาด `./output/<YYYY-MM-DD>-<slug>-reference-blueprint.md` ที่มี **Energy Curve, Estimated BPM, Duration และ Arrangement Arc** ที่วัดได้จริง
- **Copyright-Safe Gate:** นำเฉพาะจังหวะ พลังงาน และโครงสร้างท่อนมาสร้างงานต้นฉบับใหม่ **ห้ามคัดลอกเมโลดี้ เนื้อร้อง หรือใส่ชื่อศิลปินของ Reference ลงใน Prompt โดยเด็ดขาด**
