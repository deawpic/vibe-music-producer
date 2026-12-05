# 🎵 AI Music Producer & Songwriter Agent Harness

Agent Harness สำหรับเปลี่ยน AI Coding Agent (Antigravity Desktop / `agy` CLI / Claude Code / Codex) ให้ทำงานเป็น **โปรดิวเซอร์เพลงและนักแต่งเพลงมืออาชีพ** ร่วมกับ **Suno MCP (`https://api.suno.com/mcp`)** รองรับการแต่งเพลงทั้ง **ภาษาไทย** และ **ภาษาอังกฤษ**

---

## ✨ ฟีเจอร์หลัก (Key Features)

- **Credit Protection (Approval Gate):** แสดง `Title`, `Style Prompt` (พร้อมนับจำนวนตัวอักษร) และ `Lyrics` ให้คุณตรวจยืนยันทุกครั้งก่อนสั่ง Generate / Extend / Cover ผ่าน Suno MCP เพื่อป้องกันการใช้เครดิตโดยไม่ตั้งใจ
- **Strict Style Prompt Control:** บังคับสูตรเขียน Style Prompt ความยาวไม่เกิน 200 ตัวอักษร และป้องกันการใส่ชื่อศิลปินจริงหรือชื่อวงดนตรีเพื่อหลีกเลี่ยงปัญหาลิขสิทธิ์
- **Thai & International Lyricist:** รองรับการใส่ Suno Metatags (`[Intro]`, `[Verse]`, `[Chorus]`, `[Bridge]`, `[Outro]` ฯลฯ) การคุมพยางค์ลงจังหวะ และการวางสัมผัสสระ/สัมผัสอักษรตามแนวเพลง (T-Pop, Thai Indie, Lo-fi, Rock, ลูกทุ่ง)
- **Track Workspace & Version Control:** บันทึกข้อมูลเพลง เนื้อร้อง Track ID และประวัติการแก้ไขทุกเวอร์ชันลงในโฟลเดอร์ `tracks/<YYYY-MM-DD>-<song-slug>.md` อัตโนมัติ

---

## 📁 โครงสร้างโปรเจกต์ (Project Structure)

```text
.
├── AGENTS.md                                # กฎการทำงานหลัก บทบาท และ Approval Gate
├── MANUAL.md                                # คู่มือการใช้งานฉบับเต็มและรายละเอียดทักษะ
├── README.md                                # เอกสารแนะนำโปรเจกต์ (ไฟล์นี้)
├── .gitignore                               # กฎการละเว้นไฟล์ Secrets, ไฟล์เสียงขนาดใหญ่ และไฟล์ชั่วคราว
├── .agents/
│   └── skills/
│       ├── suno-mcp-setup/SKILL.md          # ตั้งค่า Suno MCP (Desktop / agy CLI / mcp-remote)
│       ├── thai-intl-lyricist/SKILL.md      # กฎแต่งเนื้อเพลง วางสัมผัส และใส่ Metatags
│       ├── suno-studio-producer/SKILL.md    # สูตร Style Prompt <=200 ตัวอักษร และการใช้ Extend/Cover
│       ├── creative-brainstorming/SKILL.md  # แตกไอเดียและวางคอนเซปต์เพลง 3 มุมมอง
│       ├── music-lyrics-to-song/SKILL.md    # แปลงบทกวีหรือข้อความดิบเป็นโครงสร้างเพลง
│       └── audio-sound-sfx/SKILL.md         # ออกแบบบรรยากาศเสียงและซาวด์เอฟเฟกต์
└── tracks/
    └── _TEMPLATE.md                         # แม่แบบสำหรับบันทึกข้อมูลและเวอร์ชันของแต่ละเพลง
```

---

## 🚀 วิธีเริ่มต้นใช้งาน (Quick Start)

### 1. ตั้งค่า Suno MCP (`https://api.suno.com/mcp`)

เลือกเพิ่มการตั้งค่าตามโปรแกรมที่ใช้งาน:

**สำหรับ Antigravity Desktop** (`~/.gemini/antigravity/mcp_config.json`):
```json
{
  "mcpServers": {
    "suno": {
      "serverUrl": "https://api.suno.com/mcp"
    }
  }
}
```

**สำหรับ `agy` CLI** (`~/.gemini/settings.json`):
```json
{
  "mcpServers": {
    "suno": {
      "httpUrl": "https://api.suno.com/mcp"
    }
  }
}
```

> **หมายเหตุกรณีติดปัญหา OAuth:** หากหน้าต่างล็อกอินไม่ทำงาน ให้เปลี่ยนไปใช้ `npx -y mcp-remote https://api.suno.com/mcp` ผ่าน key `"command"` และ `"args"` (ดูวิธีเต็มใน `.agents/skills/suno-mcp-setup/SKILL.md`)

### 2. ล็อกอินและเริ่มสั่งงาน

1. Restart โปรแกรมหรือเปิด Terminal ใหม่ แล้วทำการล็อกอินบัญชี Suno ผ่านหน้าต่าง OAuth ที่เด้งขึ้นมา
2. พิมพ์คำสั่งเริ่มต้นเพื่อแต่งเพลง เช่น:
   - *"ช่วยแต่งเพลง T-Pop สดใส เกี่ยวกับการแอบชอบคนในออฟฟิศ"*
   - *"เอาข้อความนี้ไปแต่งเป็นเพลง Lo-fi ฟังตอนฝนตก"*
   - *"ช่วย Extend เพิ่มท่อน Bridge และจบเพลงให้ซึ้งขึ้นจาก Track ID เดิม"*

---

## 📚 เอกสารเพิ่มเติม

- อ่านรายละเอียดการคัดเลือกทักษะเสริมจาก [sickn33/agentic-awesome-skills](https://github.com/sickn33/agentic-awesome-skills) และขั้นตอนการทำงานทั้งหมดได้ที่ **`MANUAL.md`**
