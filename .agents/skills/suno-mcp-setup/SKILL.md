---
name: suno-mcp-setup
description: คู่มือตรวจสอบและตั้งค่าการเชื่อมต่อ Suno MCP (https://api.suno.com/mcp) สำหรับ Antigravity Desktop และ agy CLI พร้อมวิธีแก้ปัญหา OAuth ด้วย mcp-remote
---

# Skill: Suno MCP Setup & Troubleshooting

ใช้ทักษะนี้เมื่อผู้ใช้ต้องการติดตั้ง Suno MCP เป็นครั้งแรก หรือพบปัญหาเชื่อมต่อ / OAuth หมดอายุ

## 1. การตั้งค่าตามสภาพแวดล้อม (Configuration by Client)

### กรณีที่ A: Antigravity Desktop
แก้ไขไฟล์ `~/.gemini/antigravity/mcp_config.json` โดยต้องใช้ key ชื่อ `"serverUrl"`:
```json
{
  "mcpServers": {
    "suno": {
      "serverUrl": "https://api.suno.com/mcp"
    }
  }
}
```

### กรณีที่ B: `agy` CLI (Gemini CLI)
แก้ไขไฟล์ `~/.gemini/settings.json` โดยต้องใช้ key ชื่อ `"httpUrl"`:
```json
{
  "mcpServers": {
    "suno": {
      "httpUrl": "https://api.suno.com/mcp"
    }
  }
}
```

---

## 2. ทางแก้กรณีติดปัญหา OAuth หรือเชื่อมต่อโดยตรงไม่ได้ (`mcp-remote`)
หาก Client ไม่รองรับ Remote Streamable HTTP OAuth โดยตรง หรือหน้าต่างล็อกอินไม่เด้งขึ้นมา ให้สลับไปใช้ `mcp-remote` ผ่าน `npx` แทน:

```json
{
  "mcpServers": {
    "suno": {
      "command": "npx",
      "args": [
        "-y",
        "mcp-remote",
        "https://api.suno.com/mcp"
      ]
    }
  }
}
```
*(หมายเหตุ: การใช้ `mcp-remote` ใช้รูปแบบ `"command"` + `"args"` เหมือนกันทั้งใน Antigravity Desktop และ `agy` CLI)*

---

## 3. ขั้นตอนให้ผู้ใช้ล็อกอิน Suno
1. หลังบันทึกไฟล์ตั้งค่า ให้ **Restart** Antigravity Desktop หรือเริ่มเซสชัน `agy` CLI ใหม่
2. ระบบจะเปิดเบราว์เซอร์ไปยังหน้า **Suno OAuth Authorization** (หรือแสดง URL ให้คลิกใน Terminal)
3. ให้ผู้ใช้ล็อกอินบัญชี Suno และกด **Authorize / Allow** เพื่อให้สิทธิ์เข้าถึง MCP
4. กลับมาที่ Agent และทดสอบเรียกเครื่องมือค้นหาหรือดูรายการเพลงเพื่อยืนยันว่าเชื่อมต่อสำเร็จ
