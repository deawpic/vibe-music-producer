# คู่มือการใช้งาน AI Music Producer & Songwriter Agent Harness

เอกสารนี้สรุปโครงสร้างไฟล์ของ Agent Harness การคัดเลือกทักษะเพิ่มเติมจากคลัง `sickn33/agentic-awesome-skills` และขั้นตอนการเริ่มต้นใช้งานร่วมกับ **Suno MCP (`https://api.suno.com/mcp`)**

---

## 1. โครงสร้างไฟล์ทั้งหมดในโปรเจกต์ (Project Structure)

```text
.
├── AGENTS.md                                      # กฎหลัก บทบาท Approval Gate และระบบบันทึก Workspace
├── MANUAL.md                                      # คู่มือสรุปโครงสร้างและวิธีเริ่มต้นใช้งาน (ไฟล์นี้)
├── README.md                                      # หน้าแนะนำโปรเจกต์และการตั้งค่าเริ่มต้น
├── .gitignore                                     # กฎการละเว้นไฟล์ Secrets, ไฟล์เสียงขนาดใหญ่ และไฟล์ชั่วคราว
├── .agents/
│   └── skills/
│       ├── suno-mcp-setup/
│       │   └── SKILL.md                           # คู่มือตั้งค่า Suno MCP (Desktop / agy CLI / mcp-remote)
│       ├── thai-intl-lyricist/
│       │   └── SKILL.md                           # กฎ Metatags การคุมพยางค์ และฉันทลักษณ์เพลงไทย 5 แนว
│       ├── suno-studio-producer/
│       │   └── SKILL.md                           # สูตร Style Prompt <=200 ตัวอักษร และการใช้ Generate/Extend/Cover
│       ├── creative-brainstorming/
│       │   └── SKILL.md                           # [คัดเลือกเพิ่ม] แตกไอเดียและวางคอนเซปต์เพลง 3 มุมมอง
│       ├── music-lyrics-to-song/
│       │   └── SKILL.md                           # [คัดเลือกเพิ่ม] แปลงบทกวีหรือข้อความดิบให้เป็นโครงสร้างเพลง
│       └── audio-sound-sfx/
│           └── SKILL.md                           # [คัดเลือกเพิ่ม] ออกแบบซาวด์เอฟเฟกต์และบรรยากาศเสียงในเพลง
└── tracks/
    └── _TEMPLATE.md                               # แม่แบบสำหรับบันทึก Title, Prompt, เนื้อเพลง, Track ID และประวัติเวอร์ชัน
```

---

## 2. ทักษะที่คัดเลือกและปรับปรุงจาก `sickn33/agentic-awesome-skills`

จากการสแกนคลังทักษะใน `sickn33/agentic-awesome-skills` (ซึ่งมีทักษะด้าน Media, Audio และ Creative หลายรายการ เช่น `suno-lyrics-to-song`, `music-generation-studio`, `brainstorming`, `sfxmint`, `soundza`) ได้คัดเลือกและปรับแต่ง **3 ทักษะเสริม** เข้ามาใน Harness นี้เพื่อให้ครอบคลุมกระบวนการทำเพลงตั้งแต่ต้นจนจบ:

1. **`creative-brainstorming` (จาก `skills/brainstorming`):** ช่วยระดมสมองและเสนอทางเลือก 3 มุมมองเมื่อผู้ใช้เริ่มต้นจากความรู้สึกหรือหัวข้อกว้างๆ
2. **`music-lyrics-to-song` (จาก `skills/suno-lyrics-to-song`):** ช่วยสกัดประโยคหัวใจจากไดอารี่ บทกวี หรือข้อความดิบ มาจัดโครงสร้าง `[Verse]` / `[Chorus]` พร้อม Production Brief
3. **`audio-sound-sfx` (จาก `sfxmint` และ `soundza`):** ช่วยกำกับเสียงบรรยากาศ (Ambience) และซาวด์เอฟเฟกต์ (SFX) ผ่าน Suno Metatags อย่างแม่นยำ

---

## 3. วิธีเริ่มต้นใช้งาน (Quick Start)

### ขั้นตอนที่ 1: นำไฟล์ไปวางในโปรเจกต์
แตกไฟล์ ZIP นี้ลงในโฟลเดอร์โปรเจกต์ของคุณ เพื่อให้ Agent มองเห็นไฟล์ `AGENTS.md` และโฟลเดอร์ `.agents/skills/` ที่ระดับ Root

### ขั้นตอนที่ 2: ตั้งค่า Suno MCP (`https://api.suno.com/mcp`)
เลือกตั้งค่าตามเครื่องมือที่คุณใช้งาน (ดูรายละเอียดเพิ่มเติมใน `.agents/skills/suno-mcp-setup/SKILL.md`):

- **สำหรับ Antigravity Desktop** — เพิ่มใน `~/.gemini/antigravity/mcp_config.json` (ใช้ key `"serverUrl"`):
  ```json
  {
    "mcpServers": {
      "suno": {
        "serverUrl": "https://api.suno.com/mcp"
      }
    }
  }
  ```

- **สำหรับ `agy` CLI** — เพิ่มใน `~/.gemini/settings.json` (ใช้ key `"httpUrl"`):
  ```json
  {
    "mcpServers": {
      "suno": {
        "httpUrl": "https://api.suno.com/mcp"
      }
    }
  }
  ```

- **กรณีติดปัญหา OAuth** — สลับไปใช้ `mcp-remote`:
  ```json
  {
    "mcpServers": {
      "suno": {
        "command": "npx",
        "args": ["-y", "mcp-remote", "https://api.suno.com/mcp"]
      }
    }
  }
  ```

### ขั้นตอนที่ 3: ล็อกอิน Suno และเริ่มสร้างเพลง
1. Restart Antigravity Desktop หรือเปิด `agy` CLI ใหม่ แล้วกดล็อกอินบัญชี Suno ในหน้าต่างเบราว์เซอร์ที่เปิดขึ้น
2. เริ่มสั่งงาน Agent ด้วยตัวอย่างคำสั่งต่อไปนี้:
   - *"ช่วยแต่งเพลง T-Pop จังหวะสนุกๆ เกี่ยวกับการแอบชอบเพื่อนร่วมงาน"*
   - *"เอาข้อความไดอารี่นี้ไปแต่งเป็นเพลง Thai Indie เหงาๆ หน่อย"*
   - *"ต่อท่อน Bridge และจบเพลงให้ยิ่งใหญ่ขึ้นจาก Track ID เดิมในโปรเจกต์"*
3. Agent จะร่าง **Title**, **Style Prompt (<= 200 ตัวอักษร)** และ **เนื้อเพลงพร้อม Metatags** ให้คุณตรวจยืนยันก่อนสั่ง Generate จริงทุกครั้ง และบันทึกประวัติทั้งหมดลงใน `tracks/<YYYY-MM-DD>-<song-slug>.md` อัตโนมัติ
