---
name: multitrack-vibe-composer
description: คู่มือการแต่งเพลงแบบ Vibe + Multi-Track (เลียนแบบโปรดิวเซอร์มนุษย์) พร้อมระบบถามคัดกรองผู้ใช้, เวิร์กโฟลว์ 4 ขั้นตอน (Ideation -> Stem Split -> Overdub/MIDI -> Mix & Master) และคู่มือ 5 แพลตฟอร์ม AI DAW (อ้างอิง Vibe _Multi-Track.txt)
---

# Skill: Vibe + Multi-Track Composer (Human-Like Production)
*(Synthesized from `Vibe _Multi-Track.txt` + HarnessMaster Production Standards)*

ใช้ทักษะนี้เมื่อผู้ใช้ต้องการควบคุมงานเพลงละเอียดเหมือนโปรดิวเซอร์มนุษย์ (แยกแทร็ก Stems / MIDI, แก้เฉพาะจุด, Mute/Solo/Overdub, Layer เครื่องดนตรีทีละชิ้น และมิกซ์มาสเตอร์แยกแทร็ก) แทนการเจนไฟล์เสียงรวมก้อนเดียว

## 1. กฎการถามคัดกรองผู้ใช้ (Proactive Multi-Track Intake)
เมื่อผู้ใช้เริ่มโปรเจกต์เพลงใหม่และยังไม่ได้ระบุรูปแบบแทร็ก **ให้ Agent ถามคำถามนี้เสมออย่างกระชับ**:
> *"โปรเจกต์นี้ต้องการแต่งแบบ **Single-Track (เพลงรวมก้อนเดียว จบเร็ว)** หรือแบบ **Vibe + Multi-Track (เลียนแบบมนุษย์ — แยกแทร็ก Stems/MIDI แก้เฉพาะชิ้น เติมไลน์ และมิกซ์แยกแทร็ก)** ครับ?"*

หากผู้ใช้ตอบว่าต้องการ **Multi-Track** ให้ถามต่อ 1 ข้อสั้นๆ เพื่อเลือกเครื่องมือที่ลื่นไหลที่สุด:
> *"สะดวกทำแบบ **เว็บ AI DAW (ไม่ต้องลงโปรแกรม)** หรือเชื่อมต่อ **DAW ฟรี/Open-source บนเครื่องผ่าน MCP** (เช่น Audionaut, Ardour, Audacity 4) หรือใช้ **Mode 3 Hybrid Assembly (FFmpeg)** ครับ?"*

---

## 2. แผนที่ 5 แพลตฟอร์ม AI DAW สำหรับ Vibe + Multi-Track

| แพลตฟอร์ม AI DAW | จุดเด่นสำคัญแบบ Multi-Track | MIDI / Stems | หมายเหตุแพ็กเกจ (Anti-Sycophancy) |
| :--- | :--- | :--- | :--- |
| **Suno Studio (Premier)** | Browser DAW สูงสุด **16 แทร็ก** (ร้อง, กลอง, เบส, ซินธ์ ฯลฯ), แก้ MIDI, วาด Automation, เจนซ่อมเฉพาะท่อน/เฉพาะชิ้น และแชตสร้าง Custom Plugins ใส่แต่ละแทร็ก | 16 Stems + MIDI | หน้าต่าง DAW เต็มรูปแบบอยู่ในแพ็กเกจ **Premier (เสียเงิน)** แผนฟรีจำกัด |
| **Soundverse AI Studio** | Multi-track Timeline + ผู้ช่วย **Agent One** สั่งพิมพ์ให้เขียนไลน์ MIDI, เพิ่มแทร็กใหม่, ตัดต่อคลิป, ปรับ EQ หรือเจนเครื่องดนตรีทีละชิ้นวาง Layering | Stems + MIDI | ฟีเจอร์ Multi-track เต็มรูปแบบอยู่ในแพ็กเกจเสียเงิน |
| **Veena Studio** | ออกแบบเป็น **AI Co-Producer** เริ่มจากบรีฟแล้วค่อยๆ สร้างทีละองค์ประกอบ (Beat $\rightarrow$ Chords $\rightarrow$ Melody $\rightarrow$ Arrangement) เป็นแทร็กแยกบนเบราว์เซอร์ | แทร็กแยก + MIDI | ตรวจสิทธิ์ส่งออก Stems ตามแพ็กเกจที่ใช้งาน |
| **ACE Studio (+ ACE Bridge)** | เน้นงานโปรดักชันละเอียดระดับสตูดิโอ: สร้างไลน์ AI Instruments และเสียงร้องสังเคราะห์จากโน้ต MIDI พร้อมปลั๊กอิน **ACE Bridge** เชื่อม Logic Pro / Cubase / FL Studio | MIDI Vocals + AI Instruments | แอป/ปลั๊กอินแบบมีค่าบริการ เหมาะกับสายทำเพลงจริงจัง |
| **MusicCreator AI DAW** | เด่นด้าน **AI MIDI Editor (Piano Roll)** และ Stem Splitter ปรับน้ำหนักโน้ต (Velocity) และส่งออก MIDI / WAV เข้า DAW อื่นได้ทันที | Piano Roll MIDI + Stems | ตรวจเงื่อนไขแพ็กเกจก่อนส่งออกเชิงพาณิชย์ |

> [!TIP]
> **ทางเลือก Multi-Track ฟรี 100% บนเครื่อง:** หากผู้ใช้ไม่อยากเสียค่าแพ็กเกจ AI DAW บนเว็บ ให้แนะนำเวิร์กโฟลว์ผสม **โหมด 2 (สร้างเดโม) $\rightarrow$ Audionaut MCP (แยก Stems ฟรีในเครื่อง + แก้ไขแบบ Undo ได้) / Ardour MCP / Audacity 4 MCP** หรือประกอบ Stems ด้วย `scripts/audio_assembler.py` ใน Mode 3 (รองรับ `pan`, `gain_db`, `mute`, `solo`, `highpass_hz`, `ducking`)!

---

## 3. เวิร์กโฟลว์ 4 ขั้นตอน "Vibe + Multi-Track" (เลียนแบบมนุษย์)

```mermaid
flowchart LR
    S1["<b>1. Ideation</b><br/>บรีฟ Vibe + เนื้อร้อง<br/>เจนเดโมตั้งต้น 1-2 เวอร์ชัน"] --> S2["<b>2. Stem Separation</b><br/>แยก Vocal / Drums / Bass<br/>Guitar / Keys / Synth"]
    S2 --> S3["<b>3. Overdub & MIDI</b><br/>Mute ชิ้นที่ไม่ชอบ<br/>เจนซ่อมเฉพาะแทร็ก / แก้ MIDI"]
    S3 --> S4["<b>4. Mix & Master</b><br/>Volume / Pan / Automation<br/>Reverb / EQ / -14 LUFS"]
```

### ขั้นตอนที่ 1: Ideation (ขึ้นโครงสร้างและเดโมตั้งต้น)
- รวบรวม Vibe, แนวเพลง, BPM, Key, Energy Map และเนื้อร้อง (ผ่าน `vibe-brainstorming` + `universal-lyricist`)
- เจนเดโมตั้งต้น 1–2 เวอร์ชัน (ผ่าน Mode 1 หรือ Mode 2) เพื่อล็อกโครงสร้างและเมโลดี้หลักก่อน

### ขั้นตอนที่ 2: Stem Separation (แยกชิ้นดนตรีเป็นแทร็กอิสระ)
- แยกเดโมออกเป็นกลุ่มแทร็กมาตรฐาน (**Vocals, Backing Vocals, Drums/Percussion, Bass, Harmony/Chords, Lead/Melody, SFX/Ambience**)
- ช่องทางแยก Stems ที่เลือกได้:
  - **บนเว็บ:** Suno Studio (สูงสุด 16 แทร็ก), MusicGPT, MusicCreator AI DAW
  - **ฟรีบนเครื่องผ่าน MCP:** **Audionaut (`audionaut-mcp`)** รองรับ Local Stem Separation ในตัว

### ขั้นตอนที่ 3: Selective Overdub, Layering & MIDI Editing (แก้เฉพาะจุด & เติมไลน์)
- **Mute & Replace:** ปิดเสียง (Mute) ชิ้นดนตรีที่ยังไม่โดนใจ แล้วสร้างเฉพาะแทร็กนั้นใหม่ (เช่น ขอไลน์เบสใหม่ที่กรูฟแน่นขึ้น หรือเติมเสียงเครื่องสายเฉพาะท่อน Bridge ด้วย Stable Audio / AIVA / Soundverse / `audio-studio-mcp`)
- **MIDI Refinement:** แปลงท่อนเมโลดี้หรือคอร์ดเป็น MIDI เพื่อขยับโน้ต ปรับ Velocity เปลี่ยนเสียงเครื่องดนตรี หรือเติมเสียงประสาน (Suno Studio / ACE Studio / MusicCreator / Ardour)
- **จัดทำ Stem Track Sheet** ลงใน `tracks/<YYYY-MM-DD>-<slug>.md` เพื่อให้คุมทุกแทร็กได้อย่างเป็นระบบ:

| Track # | Stem Role | แหล่งที่มา / เครื่องมือ | สถานะ (`Active`/`Mute`/`Solo`) | Pan (`-1.0`..`+1.0`) | Gain (dB) | เป้าหมายการปรับแก้ |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `T01` | Lead Vocal | Suno / ElevenLabs / ACE | `Active` | `0.0` (Center) | `+1.0` | High-pass 80Hz + Presence 3kHz |
| `T02` | Backing Harmonies | Suno Studio / ACE Studio | `Active` | `-0.35` / `+0.35` | `-5.0` | Stereo widen + Soft Reverb |
| `T03` | Drums & Groove | Suno / Soundverse / Local | `Active` | `0.0` (Center) | `0.0` | Punchy compression |
| `T04` | Bass / 808 | Suno / Stable Audio | `Active` | `0.0` (Mono <120Hz) | `-0.5` | Sidechain subtle to kick |
| `T05` | Keys / Guitar / Synth | Veena / Udio / AIVA | `Active` | `-0.25` / `+0.25` | `-2.5` | De-mud 250Hz |
| `T06` | Ambience & SFX | SFXMint / Soundza / `audio-studio-mcp` | `Active` | Wide | `-8.0` | High-pass 120Hz + sync drops |

### ขั้นตอนที่ 4: Multi-Track Mix & Master (จบงานระดับโปรดักชัน)
- **ทางเลือก A (Free DAW MCP):** สั่งควบคุม **Audionaut**, **Ardour (OSC)** หรือ **Audacity 4** ผ่าน MCP เพื่อปรับ Volume/Pan, ใส่ Reverb/Compression, ลดเสียงรบกวน และส่งออก Master (ดู `.agents/skills/free-daw-mcp-setup/SKILL.md`)
- **ทางเลือก B (Mode 3 FFmpeg Stem Mixer):** วางไฟล์ Stems ทั้งหมดลง `stocks/<slug>/` แล้วสั่ง `scripts/audio_assembler.py assemble` พร้อมกำหนด `pan`, `gain_db`, `mute`, `solo`, `ducking`, `polish` และ `master_preset: "streaming"` (`-14 LUFS`)
- **ทางเลือก C (Pro DAW Handoff):** ส่งออก Stems WAV 48kHz/24-bit และไฟล์ MIDI ไปจบงานต่อใน Logic Pro, Ableton Live, Cubase หรือ FL Studio
