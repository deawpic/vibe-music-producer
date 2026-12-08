---
name: vibe-brainstorming
description: แตกไอเดียเพลงแบบ Vibe Producing รองรับทุกแนวเพลงทั่วโลกและไทย พร้อม Sound Palette, Fusion Engine และคอนเซปต์ 3 มุมมอง (คัดเลือกและปรับปรุงจาก antigravity-awesome-skills: brainstorming + pro-motion)
---

# Skill: Vibe Producing & Sound Brainstorming
*(Synthesized & adapted from `antigravity-awesome-skills`: `brainstorming` & `pro-motion/references/audio-first.md`)*

ใช้ทักษะนี้เมื่อผู้ใช้เริ่มต้นจากความรู้สึกสั้นๆ ไอเดียคร่าวๆ ฉากในหัว หรือสไตล์เพลงแบบ **Vibe Coding** (เช่น *"อยากได้เพลงขับรถกลางคืน ฟีลเหงาๆ เท่ๆ"*, *"บีตเกมไซเบอร์พังก์มันส์ๆ 60 วิ"*)

## 1. Vibe Intake (ถามน้อยที่สุด ตัดสินใจให้ฉลาดที่สุด)
ก่อนเริ่มสร้างเพลงทุกครั้ง ให้ถามคำถามคัดกรองสั้นๆ เฉพาะจุดที่ผู้ใช้ยังไม่ได้ระบุ (สูงสุด **3 ข้อ**):
1. **เนื้อเพลง (ต้องถามเสมอหากผู้ใช้ยังไม่ระบุ):** *"ต้องการให้ Agent **แต่งเนื้อเพลงให้** (จากไอเดียหรือจากข้อความร้อยแก้ว), คุณ**มีเนื้อเพลงอยู่แล้ว**, หรือต้องการเป็น **ดนตรีบรรเลงล้วน (Instrumental)** ครับ?"* *(หากให้แต่งเนื้อเพลงไทยจากร้อยแก้ว ให้เปิดใช้ `thai-prose-songwriter` ทันที)*
2. **รูปแบบการแต่ง (Single-Track vs Vibe + Multi-Track):** อยากได้แบบ **Single-Track (เพลงรวมก้อนเดียว จบเร็ว)** หรือแบบ **Vibe + Multi-Track (เลียนแบบมนุษย์ — แยกแทร็ก Stems/MIDI แก้เฉพาะชิ้น เติมไลน์ และมิกซ์แยกแทร็ก)**? *(หากเลือก Multi-Track ให้โหลด `multitrack-vibe-composer` ต่อทันที)*
3. **โหมดเป้าหมาย & การใช้งาน:** อยากให้สร้างอัตโนมัติ (Mode 1), ขอ Master Prompt ไปรันเอง (Mode 2), หรือประกอบไฟล์ดิบ/Stems (Mode 3 / Free DAW MCP) และจะใช้ฟังส่วนตัว คลิป หรือเชิงพาณิชย์?

## 2. Universal Genre & Fusion Engine (รองรับทุกแนว ทุกสไตล์)
ไม่ต้องจำกัดกรอบแนวเพลงเดิมๆ สามารถผสมผสานแนวเพลง (Genre Fusion) เพื่อสร้างซาวด์ที่เป็นเอกลักษณ์ได้:

| กลุ่มแนวเพลง (Genre Family) | ตัวอย่างสไตล์ย่อย (Sub-Genres) | ช่วง BPM แนะนำ | เครื่องดนตรีและซาวด์เด่น |
| :--- | :--- | :--- | :--- |
| **Thai & Asian Pop** | T-Pop, Thai Indie, Luk Thung, Mor Lam Fusion, K-Pop, J-Pop, City Pop, C-Pop | 82–132 BPM | Rhodes, Funk Guitar, Synth Bass, ขลุ่ย/พิณ/แคน (Fusion), Crisp Pop Drums |
| **Electronic & Club** | Synthwave, House, Techno, Liquid DnB, UK Garage 2-Step, Phonk, Amapiano, Future Bass | 112–174 BPM | Analog Juno/Prophet Synths, 808/Reese Bass, Sidechain Pads, Crisp Breakbeats |
| **Hip-Hop & R&B** | Lo-fi Chillhop, Boom Bap, Trap, Drill, Neo-Soul, Alternative R&B, Jersey Club | 70–145 BPM | Dusty Vinyl Crackle, Rhodes/Wurlitzer, Deep 808 Sub, Snappy Hi-Hat Rolls |
| **Rock, Metal & Band** | Alternative Rock, Shoegaze, Math Rock, Pop Punk, Metalcore, Post-Rock, Acoustic Folk | 85–185 BPM | Overdriven Tube Guitars, Live Acoustic Drums, Fuzz Bass, Lush Reverb |
| **Jazz, Funk & World** | Jazz Fusion, Bossa Nova, Ethio-Jazz, Neo-Soul Funk, Afrobeats, Reggaeton, Latin | 85–128 BPM | Brass Section, Upright/Slap Bass, Brush Drums, Percussion, Kalimba/Gamelan |
| **Cinematic, Game & Ambient** | Orchestral OST, Cyberpunk Score, 8-bit Chiptune, Dark Ambient, Meditation Drone | 60–140 BPM | String Ensemble, Taiko/Sub-Hits, Foley Textures, Analog Tape, Granular Pads |

### Sound Palette & Found-Sound Fusion (เทคนิคจาก `pro-motion`)
- **Collision Rule:** ผสมแนวหลัก + เครื่องดนตรีเฉพาะทางหรือเสียง Foley (เช่น *Thai Indie × Synthwave + เสียงฝนกระทบกระจก*, *Mor Lam × UK Garage*, *Bossa Nova × 8-bit Chiptune*)
- **Sonic Hook 3–5 วินาทีแรก:** สำหรับเพลงโซเชียล/โฆษณา ให้มีซาวด์จำหรือบีตที่ดึงความสนใจตั้งแต่ต้น ไม่ปล่อย Intro จืดชืด

## 3. เสนอ 3 ทิศทางที่แตกต่างชัดเจน (3 Distinct Vibe Directions)
ทุกครั้งที่ผู้ใช้ยังเปิดกว้าง ให้เสนอ 3 มุมมองพร้อมระบุ **แนวเพลง, BPM, Key, อารมณ์, แพลตฟอร์มที่เหมาะสุด**:
1. **Direction A (Signature & Catchy):** ตรงใจผู้ฟัง ติดหูง่าย โครงสร้างชัดเจน
2. **Direction B (Cinematic & Atmospheric):** เน้นภาพพจน์ บรรยากาศลึก ซาวด์ดีไซน์โดดเด่น
3. **Direction C (Bold Fusion / Plot Twist):** ผสมข้ามแนวอย่างคาดไม่ถึง (เช่น ดนตรีเต้นรำแต่เนื้อหาอกหัก, ออร์เคสตราผสมแทร็ป)

เมื่อผู้ใช้เลือกทิศทาง (หรือสั่งปรับเพิ่มเติมแบบ Vibe Coding เช่น *"เอาแบบ B แต่เพิ่มจังหวะให้เร็วขึ้นอีกหน่อย"*) ให้ส่งต่อไปยัง `universal-lyricist` (ถ้ามีเนื้อร้อง) หรือ `lyrics-to-song-blueprint` และ `master-prompt-architect` ทันที
