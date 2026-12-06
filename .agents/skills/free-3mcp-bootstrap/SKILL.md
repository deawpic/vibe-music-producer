---
name: free-3mcp-bootstrap
description: ตรวจสอบและตั้งค่า 3 MCP ฟรีอัตโนมัติหากผู้ใช้ยังไม่มี (ไม่ต้องใช้ API Key หรือบัตรเครดิต) — SFXMint (CC0 SFX), Soundza (Free Commercial Ambience/Loops OAuth) และ Audionaut (Native MCP Multi-Track Editor + Local Stem Separation + Undo)
---

# Skill: Free 3-MCP Auto-Bootstrap (Zero API Key / Zero Credit Card)

ใช้ทักษะนี้เพื่อตรวจสอบว่าเครื่องของผู้ใช้มี **3 MCP ฟรีพื้นฐานสำหรับงานโปรดักชันเพลง** ครบแล้วหรือยัง และตั้งค่าให้อัตโนมัติแบบปลอดภัย (Non-Destructive Merge + Auto Backup `.bak`) เมื่อผู้ใช้ยังไม่มี

## 1. ชุด 3 MCP ฟรีเริ่มต้น (Zero Cost Starter Stack)

| MCP Server | Endpoint / Command | สิ่งที่ปลดล็อกให้ Agent ทันที | ใช้ API Key / บัตรเครดิตหรือไม่ |
| :--- | :--- | :--- | :--- |
| **SFXMint** | `https://sfxmint.com/mcp` | ค้นหาและดาวน์โหลด SFX แบบ **CC0 1.0 Public Domain** ได้ทันที | **ไม่ต้องใช้** (Keyless) |
| **Soundza** | `https://mcp.soundza.com/mcp/oauth` | ค้นหาและโหลด **Ambience, SFX และ Music Loops** ฟรีเชิงพาณิชย์ | **ไม่ต้องใช้ Key** (ล็อกอินฟรีผ่าน OAuth) |
| **Audionaut** | `npx -y audionaut-mcp` | คุม **Multi-Track Editor + แยก Stems ในเครื่อง** พร้อม **Undo Step** ทุกคำสั่ง | **ไม่ต้องใช้** (Free / Open-Source) |

---

## 2. ขั้นตอน Auto-Check & Auto-Configure (เมื่อผู้ใช้เริ่มงานและยังไม่มี MCP)

```mermaid
flowchart LR
    C1["1. รัน bootstrap_free_mcps.py check"] --> C2{"ขาด MCP ฟรี<br/>ใน 3 ตัวนี้หรือไม่?"}
    C2 -- "ครบแล้ว" --> Ready["เริ่มงานโปรดักชันได้ทันที"]
    C2 -- "ยังขาด" --> Ask["2. เสนอตั้งค่าอัตโนมัติ (Dry-Run Preview)<br/>ไม่ทับ MCP เดิม + สำรองไฟล์ .bak"]
    Ask -- "ผู้ใช้ยืนยัน" --> Apply["3. รัน --apply เพิ่มเฉพาะตัวที่ขาด"]
    Apply --> Restart["4. Restart Client + กด OAuth Soundza 1 ครั้ง"]
```

### ขั้นตอนที่ 1: ตรวจสอบสถานะอัตโนมัติ (Read-Only)
```bash
python scripts/bootstrap_free_mcps.py check --client all
```
ดูฟิลด์ `missing_free_mcps` ของ Client ที่ผู้ใช้ใช้งานอยู่ (`antigravity`, `agy`, `claude-desktop`, `cursor`)

### ขั้นตอนที่ 2: พรีวิวการผสาน Config แบบ Dry-Run (ไม่เขียนทับของเดิม)
หากพบว่ายังขาดตัวใดตัวหนึ่งใน `sfxmint`, `soundza`, `audionaut` ให้พรีวิวให้ผู้ใช้ดูก่อน:
```bash
python scripts/bootstrap_free_mcps.py install --client antigravity
```
แจ้งผู้ใช้ให้ชัดเจนว่า:
- สคริปต์จะ **เพิ่มเฉพาะตัวที่ยังขาด** โดย **คง MCP เดิมของผู้ใช้ไว้ครบ 100%**
- สคริปต์จะสร้างไฟล์สำรอง `*.bak` อัตโนมัติก่อนบันทึก
- ทั้ง 3 ตัวฟรี ไม่ต้องใช้ API Key หรือบัตรเครดิต

### ขั้นตอนที่ 3: บันทึกการตั้งค่าจริงหลังผู้ใช้ยืนยัน (Auto-Apply)
```bash
# สำหรับ Antigravity Desktop
python scripts/bootstrap_free_mcps.py install --client antigravity --apply

# สำหรับ agy CLI
python scripts/bootstrap_free_mcps.py install --client agy --apply

# สำหรับทั้ง Antigravity Desktop และ agy CLI พร้อมกัน
python scripts/bootstrap_free_mcps.py install --client all --apply

# กรณีติดปัญหา OAuth ให้เพิ่ม --use-mcp-remote
python scripts/bootstrap_free_mcps.py install --client antigravity --use-mcp-remote --apply
```

### ขั้นตอนที่ 4: ขั้นตอนหลังติดตั้ง (1 นาทีเสร็จ)
1. **Restart** โปรแกรม AI Client เพื่อให้โหลด MCP Server ใหม่
2. **SFXMint:** พร้อมใช้งานทันที ไม่ต้องล็อกอิน
3. **Soundza:** กดปุ่ม Authorize ฟรีในหน้าต่างเบราว์เซอร์ที่เด้งขึ้นมา 1 ครั้ง
4. **Audionaut:** ติดตั้งและเปิดแอป Audionaut บนเครื่อง เพื่อให้ `audionaut-mcp` เชื่อมต่อคุมไทม์ไลน์และแยก Stems ได้ทันที
