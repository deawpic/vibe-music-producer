---
name: free-daw-mcp-setup
description: คู่มือติดตั้งและตั้งค่าเชื่อมต่อแอปตัดต่อเสียงและ DAW แบบฟรี/Open-Source ที่รองรับ MCP (Audionaut, Audacity 4 + Audacity4-MCP, Ardour + ardour-mcp via OSC, audio-studio-mcp) สำหรับทุก OS และทุก AI Client (อ้างอิง daw_mcp_free.txt)
---

# Skill: Free & Open-Source DAW / Audio Editor MCP Setup
*(Synthesized from `daw_mcp_free.txt` + `mcp-config-guard` security discipline)*

ใช้ทักษะนี้เมื่อผู้ใช้ต้องการเชื่อมต่อ AI Agent (Antigravity Desktop, `agy` CLI, Claude Desktop, Claude Code, Cursor) เข้ากับโปรแกรมตัดต่อเสียงหรือ DAW แบบ **ฟรี / Open-Source** เพื่อสั่งตัดต่อ แยกแทร็ก คุมไทม์ไลน์ มิกซ์ และมาสเตอร์ด้วยภาษาคนผ่าน **MCP (Model Context Protocol)**

## 1. ตารางเปรียบเทียบ 4 เครื่องมือ Free/Open-Source Audio & DAW MCP

| เครื่องมือ / MCP Server | ประเภท | วิธีเชื่อมต่อหลัก | จุดเด่นสำคัญ | เหมาะสำหรับ |
| :--- | :--- | :--- | :--- | :--- |
| **Audionaut** (`audionaut-mcp`) | Native MCP Multi-Track Editor & Recorder (Win/Mac/Linux) | `npx -y audionaut-mcp` *(คำสั่งเดียว)* | ออกแบบเพื่อ MCP โดยเฉพาะ, รองรับ **Local Stem Separation** ในเครื่อง, ทุกคำสั่งที่ AI แก้บันทึกเป็น **Undo Step** ย้อนกลับได้ | ผู้ที่อยากติดตั้งเร็วที่สุดและให้ Agent คุมงานตัดต่อ/แยกแทร็กได้ลื่นๆ |
| **Audacity 4 + `Audacity4-MCP`** | โปรแกรมตัดต่อเสียงฟรีระดับตำนาน + Community MCP | `uvx audacity4-mcp` | ควบคุมเครื่องมือได้กว่า **140 คำสั่ง**: ตัดต่อ, Effects, Noise Reduction และ Real-Time Mastering | งานตัดต่อละเอียด ลบเสียงรบกวน แต่งเสียงร้อง และมาสเตอร์ฟรี |
| **Ardour + `ardour-mcp`** | Full Open-Source Multi-Track DAW + OSC Bridge | `uvx ardour-mcp` + OSC (`127.0.0.1:3819`) | DAW เต็มรูปแบบ คุม Transport, จัดการแทร็ก, Gain/Trim, Mute/Solo, คำสั่งเมนู และรองรับปลั๊กอิน VST/LV2 | สายทำเพลง Multi-Track จริงจังที่ใช้ปลั๊กอินเสียงเยอะๆ |
| **`audio-studio-mcp`** | Local Open-Source Stable Audio MCP Server | `uvx audio-studio-mcp` | รันโมเดล **Stable Audio บนเครื่องตัวเองฟรี** (ไม่ต้องใช้ API Key) เจน BGM/SFX ลงเครื่องแล้วดึงเข้า DAW ต่อได้ทันที | ผลิตวัตถุดิบ BGM/SFX ฟรีในเครื่องเพื่อป้อนเข้า Audionaut / Ardour / Audacity |

---

## 2. ขั้นตอนตั้งค่าอัตโนมัติและตรวจสอบความพร้อม

### ขั้นตอนที่ 1: ถามข้อมูลสภาพแวดล้อม (หากยังไม่ทราบ)
ถามผู้ใช้ 2 ข้อสั้นๆ:
1. ใช้ระบบปฏิบัติการอะไร? (**Windows / macOS / Linux**)
2. ใช้ AI Client ตัวไหน? (**Antigravity Desktop / `agy` CLI / Claude Desktop / Claude Code / Cursor**) และอยากติดตั้ง DAW ตัวไหนบ้าง?

### ขั้นตอนที่ 2: ตรวจ Runtime และ Config ปัจจุบัน (Read-Only)
```bash
python scripts/daw_mcp_setup.py check
```
คำสั่งนี้จะตรวจว่าเครื่องมี `npx`, `node`, `uvx`, `python`, `ffmpeg`, `audacity`, `ardour` หรือยัง และมี DAW MCP ตัวไหนถูกตั้งค่าไว้แล้วบ้าง

### ขั้นตอนที่ 3: สร้างไฟล์ Config พร้อมใช้งานทันที
ใช้ `scripts/daw_mcp_setup.py generate-config` เพื่อสร้าง JSON Config ที่ตรงกับ OS และ AI Client ของผู้ใช้ (ดูแม่แบบรวมทั้งหมดได้ที่ `config/mcp_templates/free_daw_mcp_bundle.json`):

```bash
# ตัวอย่าง: สร้าง Config สำหรับ Antigravity Desktop เลือก Audionaut + Ardour + audio-studio
python scripts/daw_mcp_setup.py generate-config --client antigravity --daws audionaut,ardour,audio-studio

# ตัวอย่าง: สร้างคำสั่งสำหรับ Claude Code CLI
python scripts/daw_mcp_setup.py generate-config --client claude-code --daws audionaut,audacity4,ardour,audio-studio

# ตัวอย่าง: สร้าง Config สำหรับ Cursor หรือ Claude Desktop
python scripts/daw_mcp_setup.py generate-config --client cursor --daws audionaut,audacity4
python scripts/daw_mcp_setup.py generate-config --client claude-desktop --daws audionaut,ardour
```

---

## 3. เช็กลิสต์เปิดใช้งานในแต่ละโปรแกรม (Prerequisites Checklist)

### A. Audionaut (ติดตั้งง่ายที่สุด — แนะนำเริ่มต้น)
1. ติดตั้งโปรแกรม **Audionaut** (รองรับ Windows, macOS, Linux) และเปิดโปรแกรมค้างไว้
2. เพิ่มบล็อก `audionaut` (`npx -y audionaut-mcp`) ในไฟล์ MCP Config ของ Client แล้ว Restart Client
3. ทดสอบสั่งงาน: *"แยก Stems ของไฟล์ในโปรเจกต์ แล้วลดเสียงกลองลง 2 dB (ถ้าไม่ชอบเดี๋ยวสั่ง Undo)"*

### B. Audacity 4 + `Audacity4-MCP`
1. ติดตั้ง **Audacity 4** และเปิดสิทธิ์ Scripting / MCP Bridge ในการตั้งค่าของโปรแกรม
2. เพิ่มบล็อก `audacity4` ในไฟล์ MCP Config (หรือชี้ไปที่โฟลเดอร์ `Audacity4-MCP` ที่โคลนและตรวจสอบแล้ว)
3. ทดสอบสั่งงาน: *"รัน Noise Reduction กับแทร็กเสียงร้อง แล้วใส่ Compressor + Limiter -1 dBTP"*

### C. Ardour + `ardour-mcp` (ผ่านโปรโตคอล OSC)
1. ติดตั้ง **Ardour** (Open-Source Multi-Track DAW)
2. เปิดใช้งาน OSC ในโปรแกรม Ardour:
   - ไปที่เมนู `Edit` $\rightarrow$ `Preferences` $\rightarrow$ `Control Surfaces`
   - ติ๊กเปิด **Open Sound Control (OSC)** และยืนยันพอร์ตเริ่มต้นเป็น **`3819`** (`127.0.0.1:3819`)
3. เพิ่มบล็อก `ardour` พร้อมตัวแปร `ARDOUR_OSC_HOST=127.0.0.1` และ `ARDOUR_OSC_PORT=3819` ใน MCP Config
4. ทดสอบสั่งงาน: *"Mute แทร็ก Bass, ปรับ Trim แทร็ก Guitar ขึ้น +1.5 dB แล้วกด Play ตั้งแต่ห้องที่ 17"*

### D. `audio-studio-mcp` (เจน BGM/SFX ในเครื่องฟรี ไม่ต้องใช้ API Key)
1. ตรวจสอบว่าเครื่องมี Python 3.10+ / `uvx` (แนะนำให้มี GPU CUDA หรือ Apple Silicon MPS เพื่อความเร็วในการเจน Stable Audio Open)
2. เพิ่มบล็อก `audio-studio` ใน MCP Config
3. เวิร์กโฟลว์ที่แนะนำ: สั่ง `audio-studio` เจนเสียงบรรยากาศ/SFX ลงโฟลเดอร์ `stocks/<project-slug>/` แล้วสั่ง **Audionaut / Ardour / Audacity 4** หรือ `scripts/audio_assembler.py` ดึงเข้าไปวางบนไทม์ไลน์ทันที!

---

## 4. กฎความปลอดภัยการติดตั้ง MCP (Config Security Rules)
- ห้ามเขียนทับไฟล์ Global Config (`~/.gemini/antigravity/mcp_config.json`, `~/.claude/...`, `~/.cursor/mcp.json`) โดยไม่ได้รับอนุญาตจากผู้ใช้ — ให้แสดง JSON Snippet ที่ปลอดภัยเพื่อให้ผู้ใช้ตรวจและยืนยันก่อนเสมอ
- ไม่ต้องใส่ API Key ใดๆ สำหรับ DAW MCP ฟรีทั้ง 4 ตัวนี้ หากมีการเชื่อม Ardour ผ่าน OSC ให้ผูกเฉพาะ `127.0.0.1` (localhost) เท่านั้น ไม่เปิดพอร์ต OSC ออกสู่เครือข่ายภายนอก
- ใช้ประโยชน์จาก **Undo Step** (เช่นใน Audionaut) และเก็บไฟล์ต้นฉบับไว้ในโฟลเดอร์ `stocks/` แบบ Read-Only เสมอ
