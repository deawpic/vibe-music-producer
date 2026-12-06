---
name: sfx-ambience-library
description: ออกแบบเสียงบรรยากาศ (Ambience), ซาวด์เอฟเฟกต์ (SFX) และลูปดนตรี ทั้งแบบใส่ใน Prompt และแบบค้นหา/ดาวน์โหลดไฟล์จริงฟรีลิขสิทธิ์ผ่าน SFXMint (CC0) และ Soundza MCP (คัดเลือกและปรับปรุงจาก C:\ai_skills: sfxmint & soundza)
---

# Skill: SFX, Ambience & Loop Library Producer
*(Synthesized & upgraded from `C:\ai_skills\antigravity-awesome-skills\skills\sfxmint` & `soundza`)*

ใช้ทักษะนี้เมื่อต้องการเพิ่มมิติเสียงประกอบฉาก (Ambience), เอฟเฟกต์เปลี่ยนผ่านท่อนเพลง (Risers, Impacts, Whooshes, Tape Stops) หรือหาวัตถุดิบ SFX ฟรีเชิงพาณิชย์มาประกอบใน **Mode 3: Hybrid Assembly**

## 1. ช่องทางหาวัตถุดิบเสียงจริง (Real Audio Assets — ใช้ร่วมกับ Mode 3)

| แหล่งเสียง | ใบอนุญาต (License) | วิธีเชื่อมต่อ | เหมาะสำหรับ |
| :--- | :--- | :--- | :--- |
| **SFXMint** | **CC0 1.0 (Public Domain)** | MCP (`https://sfxmint.com/mcp`) หรือ Keyless REST API (`scripts/api_connectors.py sfxmint-search`) | SFX เปลี่ยนผ่าน, UI, เสียงวัตถุ, Foley, Impacts (ค้นหาและโหลดได้ฟรีไม่ต้องมี Key) |
| **Soundza** | **Free Commercial (ไม่ต้องใส่เครดิต)** | MCP OAuth (`https://mcp.soundza.com/mcp/oauth`) หรือ REST API (`SOUNDZA_API_KEY`) | SFX, เสียงบรรยากาศ Ambience ยาว 30s+, และ Music Loops แบบไร้รอยต่อ (`loop_seamless`) |

### ขั้นตอนดึงไฟล์ SFX อย่างปลอดภัย (จาก `sfxmint` & `soundza`)
1. **วางรายการจุดที่ต้องใช้เสียง (SFX Cue List):** ระบุช่วงเวลาและบทบาท เช่น `0:00 Rain Ambience`, `0:15.5 Vinyl Riser`, `0:32.0 Sub Impact`
2. **ค้นหาแบบไม่เสียเครดิตก่อน:**
   - ผ่าน MCP (`search_sounds` บน Soundza หรือ SFXMint) หรือรัน:
     ```bash
     python scripts/api_connectors.py sfxmint-search --query "cinematic riser" --format wav --limit 3
     ```
3. **ให้ผู้ใช้ฟัง/เลือกก่อนดาวน์โหลด:** แสดงชื่อเสียง ความยาว และ `page_url` / `listen_url` เพื่อให้ผู้ใช้เลือกตัวที่ถูกใจ (ไม่ bulk download มั่ว)
4. **ดาวน์โหลดลง `stocks/<project-slug>/` และบันทึกแหล่งที่มา:**
   ```bash
   python scripts/api_connectors.py sfxmint-download --url "<verified_api_url>" --out "stocks/<slug>/sfx_riser.wav"
   ```
   บันทึก `page_url`, License (`CC0-1.0` หรือ `Soundza Free Commercial`) และ `SHA256` ลงในบันทึกโปรเจกต์ `tracks/` เสมอ (หากนำไปใช้ในสโตร์ที่ต้องเปิดเผยการใช้ AI ให้ระบุว่าเป็นเสียง AI-generated)

## 2. การกำกับ SFX และ Ambience ใน Prompt / Metatags (Mode 1 & Mode 2)
ใช้คำบรรยายสั้นกระชับ (4–6 คำต่อ Tag) เพื่อไม่ให้แย่งพื้นที่เมโลดี้หลัก:
- **เปิดฉาก (`[Intro]`):**
  - `[Intro - Rain on window, distant thunder, warm Rhodes]`
  - `[Intro - Dusty vinyl crackle, tape hiss, muted lo-fi beat]`
  - `[Intro - Stadium crowd cheering, deep taiko build-up]`
- **จุดเปลี่ยนท่อน (`[Pre-Chorus]` / `[Bridge]` / `[Drop]`):**
  - `[Pre-Chorus - Reverse cymbal swell, half-beat silence]`
  - `[Bridge - Music drops out, heartbeat pulse, whispered vocal]`
  - `[Instrumental Break - Tape stop effect, gritty synth bass drop]`
- **ปิดเพลง (`[Outro]`):**
  - `[Outro - Footsteps fading away, soft acoustic chord ring-out]`

## 3. กฎระดับเสียง SFX ในงานมิกซ์ (Mixing Rule)
- วาง SFX Transition ให้จุดพีค (`sync_ms`) ตกตรงหัวห้องดนตรีพอดี
- กดระดับเสียง Ambience Bed ไว้ที่ `-18 dB` ถึง `-12 dB` ใต้เพลงหลัก และตัดความถี่ย่านต่ำด้วย High-Pass Filter (`100–150 Hz`) เพื่อไม่ให้เสียงบรรยากาศกวนเบสและกระเดื่องของเพลง
