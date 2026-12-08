---
name: hybrid-audio-assembly
description: โหมด 3 (Hybrid Assembly) — ตรวจสอบไฟล์เสียงดิบใน stocks/ วางแผน Timeline, ตัดต่อ Crossfade, ซ้อนเลเยอร์ SFX/Stems, Auto-Ducking, ปรับ EQ และมาสเตอร์ระดับ -14 LUFS ด้วย FFmpeg (คัดเลือกและปรับปรุงจาก antigravity-awesome-skills: media-use/mixing.md + local.md + pro-motion)
---

# Skill: Hybrid Audio Assembly & Studio Mastering (Mode 3)
*(Synthesized from `antigravity-awesome-skills`: `media-use/references/mixing.md`, `media-use/references/local.md` & `pro-motion/references/audio-first.md` §5)*

ใช้ทักษะนี้ใน **Mode 3 (Hybrid Assembly)** เมื่อผู้ใช้สร้างไฟล์เสียงดิบ (Stock Files) จากแพลตฟอร์มภายนอก 1 แห่งหรือหลายแห่งรวมกัน (เช่น Intro จาก Stable Audio + เพลงร้องจาก Suno/ElevenLabs + โซโล่จาก Udio/AIVA + SFX จาก SFXMint/Soundza + เสียงอัดเอง) และต้องการให้ Agent ประกอบเป็นงานโปรดักชันระดับมาสเตอร์

## 1. กฎเหล็กความปลอดภัยของไฟล์ต้นฉบับ (Read-Only Stocks Rule)
- โฟลเดอร์ `stocks/` เป็น **Read-Only** ห้ามแก้ไข ทับ หรือลบไฟล์ต้นฉบับของผู้ใช้โดยเด็ดขาด
- ไฟล์ที่เรนเดอร์และมาสเตอร์เสร็จแล้วต้องส่งออกไปยัง `exports/<project-slug>/` และรายงานสรุปไปยัง `./output/` เท่านั้น

## 2. ขั้นตอนการทำงาน Mode 3 (4-Step Production Pipeline)

```mermaid
flowchart LR
    Step1["1. Inspect Stocks via FFprobe"] --> Step2["2. Design Timeline & Mix Plan"]
    Step2 --> Step3["3. User Approval Gate"]
    Step3 --> Step4["4. FFmpeg Assemble & LUFS Master"]
    Step4 --> Step5["5. Verify Output & Export Report"]
```

### ขั้นตอนที่ 1: ตรวจสอบวัตถุดิบด้วย Ground Truth (ห้ามเดาความยาวหรือความดัง)
รันคำสั่งตรวจสอบไฟล์ทั้งหมดใน `stocks/<project-slug>/`:
```bash
python scripts/audio_assembler.py inspect stocks/<project-slug> --format markdown
```
แสดงตารางความยาว (วินาที), Sample Rate, Channels, Integrated LUFS และ True Peak จริงให้ผู้ใช้ดู

### ขั้นตอนที่ 2: ออกแบบ Assembly / Multi-Track Mix Plan (JSON) & ขอยืนยัน
สร้างแผนการประกอบงาน (บันทึกเป็นไฟล์ JSON ชั่วคราวใน `temp/<slug>-plan.json`) โดยเลือกเทคนิคให้เหมาะกับงาน:
1. **Sequence & Crossfade:** เรียงท่อนเพลงต่อกัน (`start`, `end`, `fade_in`, `fade_out`, `crossfade_sec`) ให้รอยต่อเนียนไร้เสียงคลิก
2. **Multi-Track Stem & SFX Layering:** ซ้อนเสียง Stems (Vocal, Drums, Bass, Keys, Guitar), SFX, Riser, หรือ Ambience ตามตำแหน่งเวลา พร้อมการคุมแบบมิกเซอร์ DAW:
   - `offset_sec` (ตำแหน่งเริ่มเป็นวินาที), `gain_db` (ความดัง dB), `pan` (`-1.0` ซ้ายสุด ถึง `+1.0` ขวาสุด), `mute` (`true`/`false`), `solo` (`true`/`false`), และ `highpass_hz`
3. **Free DAW MCP Handoff (ทางเลือกเสริม):** หากผู้ใช้เชื่อมต่อ **Audionaut**, **Audacity 4** หรือ **Ardour (OSC)** ผ่าน MCP ไว้แล้ว (ตั้งค่าด้วย `free-daw-mcp-setup`) สามารถส่งไฟล์จาก `stocks/<slug>/` เข้าไปแก้ไขแบบ Interactive พร้อม Undo Step และปลั๊กอิน VST/LV2 ได้โดยตรง
4. **Auto-Ducking (สำหรับเพลงคลอเสียงพูด / พอดแคสต์ / เสียงร้องทับบีต):** เปิด `ducking.enabled = true` เพื่อกดดนตรีลงอัตโนมัติด้วย `sidechaincompress` เมื่อเสียงพูดหรือเสียงร้องทำงาน
5. **EQ & Dynamics Polish (อ้างอิงตารางแก้ปัญหาเสียงจาก `media-use/mixing.md`):**

| อาการของเสียงดิบที่พบ | การตั้งค่าแก้ปัญหาใน `polish` / Layer |
| :--- | :--- |
| เสียงฮัม / ลม / เสียงต่ำกวนเบส | `highpass_hz: 80` (สำหรับเสียงร้อง/SFX) หรือ `35` (สำหรับ Master Bus) |
| เสียงขุ่น บวม อู้อี้ (Boomy/Muddy) | `de_mud_250hz_db: -2.0` ถึง `-3.0` |
| เสียงร้องจม ฟังคำไม่ชัด | `presence_3khz_db: +1.5` ถึง `+2.5` หรือเปิด Auto-Ducking |
| ไดนามิกแกว่ง ไม่แน่น | `gentle_compress: true` |

5. **Mastering Target (EBU R128 `loudnorm`):**
   - `streaming` (`-14 LUFS`, `-1.0 dBTP`) — มาตรฐาน Spotify, YouTube, Apple Music, TikTok *(ค่าแนะนำเริ่มต้น)*
   - `broadcast` (`-23 LUFS`, `-1.0 dBTP`) — มาตรฐานงานโทรทัศน์และพอดแคสต์ Broadcast
   - `club` (`-9 LUFS`, `-0.5 dBTP`) — มาตรฐาน EDM / คลับ / เพลงพลังงานสูง
   - `raw` — ไม่ผ่าน `loudnorm` (สำหรับนำไปมาสเตอร์ต่อใน DAW)

### ขั้นตอนที่ 3: สั่งประกอบและมาสเตอร์
หลังผู้ใช้ยืนยันแผน Timeline แล้ว รัน:
```bash
python scripts/audio_assembler.py assemble --plan temp/<slug>-plan.json --out-dir exports/<slug>
```

### ขั้นตอนที่ 4: ยืนยันผลลัพธ์จริง (Iron Law Verification)
สคริปต์จะส่งออก 3 ไฟล์พร้อมผลตรวจ FFprobe จริง:
1. `exports/<slug>/<slug>-master.wav` (48 kHz / 24-bit Lossless Master)
2. `exports/<slug>/<slug>-master.mp3` (320 kbps Distribution Release)
3. `output/<YYYY-MM-DD>-<slug>-assembly-report.md` (รายงานผลตรวจสอบความยาว, LUFS, True Peak จริง)

รายงานค่าที่วัดได้จริงให้ผู้ใช้ และอัปเดตประวัติเวอร์ชันลงใน `tracks/<YYYY-MM-DD>-<slug>.md`
