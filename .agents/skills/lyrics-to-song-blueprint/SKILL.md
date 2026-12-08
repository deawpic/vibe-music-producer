---
name: lyrics-to-song-blueprint
description: แปลงข้อความดิบ บทกวี ไดอารี่ หรือบรีฟสั้นๆ เป็น Music Production Blueprint พร้อม Energy Map และสูตรคำนวณห้องดนตรี (คัดเลือกและปรับปรุงจาก antigravity-awesome-skills: suno-lyrics-to-song + pro-motion)
---

# Skill: Raw Idea & Lyrics to Music Production Blueprint
*(Adapted from `antigravity-awesome-skills`: `suno-lyrics-to-song` & `pro-motion/assets/template/audio-plan.md`)*

ใช้ทักษะนี้เมื่อผู้ใช้ส่งข้อความดิบ บทความ ไดอารี่ บทกวี สคริปต์วิดีโอ หรือบรีฟสั้นๆ มาให้ เพื่อแปลงเป็น **พิมพ์เขียวโปรดักชันเพลง (Music Production Blueprint)** ที่ใช้ได้ทั้งใน Mode 1, Mode 2 และ Mode 3

## 1. ขั้นตอนแปลงข้อความดิบเป็นโครงสร้างเพลง
1. **สกัดแก่นอารมณ์ (Extract Core Hook):** ค้นหา 1–2 ประโยคที่ทรงพลังที่สุดเพื่อปั้นเป็นท่อน `[Chorus]` (หรือ Main Motif หากเป็นเพลงบรรเลง)
2. **จัดวางเส้นเรื่องตามโครงสร้าง (Narrative Arc):**
   - `[Intro]` $\rightarrow$ ตั้งบรรยากาศและเสียงจำ (Sonic Hook)
   - `[Verse 1]` $\rightarrow$ ฉากเริ่มต้นและบริบทเรื่องราว
   - `[Pre-Chorus]` $\rightarrow$ จุดเปลี่ยนอารมณ์และแรงส่งทางดนตรี
   - `[Chorus]` $\rightarrow$ จุดพีคของความรู้สึกและเมโลดี้ติดหู
   - `[Verse 2]` $\rightarrow$ ขยายเรื่องราวหรือมุมมองใหม่
   - `[Bridge]` $\rightarrow$ จุดหักมุม / เบรกดนตรี / เปลี่ยนคอร์ด
   - `[Final Chorus & Outro]` $\rightarrow$ จุดไคลแมกซ์สูงสุดและท่อนจบที่สมบูรณ์
3. **เกลาคำลงจังหวะ:** ส่งผ่านหลักคุมพยางค์และฉันทลักษณ์ใน `universal-lyricist` — และหากต้นฉบับเป็น **ข้อความร้อยแก้วภาษาไทย** ให้ปฏิบัติตามเวิร์กโฟลว์ 4 ขั้นตอน (กลอนเพลง 6–9 พยางค์/วรรค + ตารางตรวจความครบถ้วนของความหมายท้ายเพลง) ใน `.agents/skills/thai-prose-songwriter/SKILL.md` โดยคงความหมายต้นฉบับของผู้ใช้ไว้ครบถ้วน

## 2. การวาง Energy Map & Bar Timing (เทคนิคจาก `pro-motion`)
คำนวณความยาวต่อ 1 ห้องดนตรี (4/4) เพื่อวางจุดตัดต่อและจุดดรอปให้แม่นยำ:

$$T_{\text{bar}} = \frac{240}{\text{BPM}} \text{ วินาที}$$

*(ตัวอย่าง: ที่ 120 BPM 1 ห้องดนตรี = 2.0 วินาที, 8 ห้อง = 16.0 วินาที ทำให้ตัดต่อคลิป 15s / 30s / 60s ลงจังหวะเป๊ะ)*

สร้างตาราง **Energy Map** เสมอสำหรับงานโปรดักชันที่ต้องการความแม่นยำ (เช่น Soundraw, Beatoven.ai, Stable Audio, Udio, หรือ Mode 3 Hybrid Assembly):

| ช่วงเวลา (Time) | ท่อนเพลง (Section) | ระดับพลังงาน (Energy 1–5) | เครื่องดนตรี & ซาวด์เด่น | บทบาทต่อผู้ฟัง / วิดีโอ |
| :--- | :--- | :--- | :--- | :--- |
| `0:00–0:12` | Intro | `2/5` | Pad + Foley / Soft Motif | ดึงเข้าสู่บรรยากาศ |
| `0:12–0:36` | Verse 1 | `3/5` | Bass + Groove + Lead Vocal | เล่าเรื่องชัดเจน |
| `0:36–0:48` | Pre-Chorus | `4/5` | Riser + Snare Build + Silence 0.5 beat | สร้างแรงส่งก่อนดรอป |
| `0:48–1:12` | Chorus / Drop | `5/5` | Full Arrangement + Wide Harmonies | จุดพีคและท่อนจำ |
| `1:12–1:40` | Bridge / Solo | `3/5` $\rightarrow$ `5/5` | Half-time Break / Instrumental Solo | เปลี่ยนอารมณ์ไม่ให้ซ้ำซาก |
| `1:40–2:10` | Final Chorus & Outro | `5/5` $\rightarrow$ `1/5` | Climax + Clean Button / Fade Out | ปิดงานอย่างน่าจดจำ |

## 3. ส่งต่อเข้าสู่โหมดการทำงานที่เลือก
- **Mode 1 (Automatic):** ตรวจสอบการเชื่อมต่อด้วย `multi-platform-connectors` $\rightarrow$ ขอ Approval Gate $\rightarrow$ สร้างเพลงจริง
- **Mode 2 (Manual Master Prompt):** แปลง Blueprint เป็น Master Prompt เฉพาะแพลตฟอร์มด้วย `master-prompt-architect` และบันทึกใน `./output/`
- **Mode 3 (Hybrid Assembly):** ใช้ Energy Map นี้เป็น Timeline Plan สำหรับประกอบ Stock Files ใน `hybrid-audio-assembly`
