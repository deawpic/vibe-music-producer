---
name: multi-platform-connectors
description: คู่มือเชื่อมต่อแพลตฟอร์มสร้างเพลงและซาวด์เอฟเฟกต์ทั้ง 7 กลุ่ม (อ้างอิง config/platforms_registry.json) ผ่าน MCP, OAuth, REST API, CLI และ Local Open-Source พร้อมการตรวจความปลอดภัย Config (คัดเลือกจาก antigravity-awesome-skills: mmx-cli, gemini-api-dev, hf-mcp, soundza, sfxmint, mcp-config-guard, mcp-wire-check)
---

# Skill: Multi-Platform Music Connectors (MCP, OAuth, API, CLI & Local)
*(Synthesized from `config/platforms_registry.json` + `antigravity-awesome-skills`: `mmx-cli`, `gemini-api-dev`, `hf-mcp`, `soundza`, `sfxmint`, `muapi-media`, `mcp-config-guard`, `mcp-wire-check`)*

ใช้ทักษะนี้เพื่อตรวจสอบสถานะการเชื่อมต่อ ตั้งค่า MCP/OAuth/API/CLI เลือกแพลตฟอร์มให้เหมาะกับงาน หรือแก้ปัญหา Authentication ของทุกแพลตฟอร์ม

## 1. ตรวจสถานะการเชื่อมต่ออย่างรวดเร็ว (Read-Only Doctor)
ก่อนสั่งงาน Mode 1 ให้รันสคริปต์ตรวจสอบความพร้อม (ไม่เสียเครดิต และไม่พิมพ์ค่า Secret):
```bash
python scripts/platform_router.py status
```
และหาแพลตฟอร์มที่เหมาะที่สุดกับบรีฟของผู้ใช้:
```bash
python scripts/platform_router.py recommend --genre "Thai Indie Synthwave" --vocals --thai
```

## 2. แผนที่การเชื่อมต่อทุกแพลตฟอร์ม (อ้างอิง `config/platforms_registry.json`)

| กลุ่มแพลตฟอร์ม | แพลตฟอร์ม | ช่องทางเชื่อมต่อหลัก | โหมดที่รองรับ | จุดเด่นสำคัญ |
| :--- | :--- | :--- | :--- | :--- |
| **1. All-in-One (มีเสียงร้อง)** | **Suno** | Streamable HTTP MCP + OAuth (`https://api.suno.com/mcp`) / `mcp-remote` | Mode 1, 2, 3 | ภาษาไทยเด่น แก้ท่อนเพลงและแยก Stems ได้ |
| **1. All-in-One** | **ElevenLabs Music** | Official MCP (`uvx elevenlabs-mcp`) + REST API (`ELEVENLABS_API_KEY`) | Mode 1, 2, 3 | เสียงร้องคมชัดระดับสตูดิโอ จัดการลิขสิทธิ์พาณิชย์ได้ |
| **1. All-in-One** | **MiniMax Music** | `mmx` CLI (`mmx music generate --model music-3.0`) + API (`MINIMAX_API_KEY`) | Mode 1, 2, 3 | เพลงยาวหลายนาที เสียงร้องและดนตรีแน่น (ตรวจสิทธิ์ API ก่อนใช้) |
| **1. All-in-One** | **Mureka / Sonauto** | REST API (`MUREKA_API_KEY` / `SONAUTO_API_KEY`) + Web Studio | Mode 1, 2, 3 | Mureka เด่นอ้างอิงเมโลดี้; Sonauto ฟรีและไวเหมาะกับเกม/คลิปสั้น |
| **1. All-in-One** | **Udio / Riffusion** | Web Studio (ไม่มี Official Public MCP) | Mode 2, 3 | Udio ละเอียดระดับไทม์ไลน์ (ระวังเงื่อนไขดาวน์โหลด); Riffusion ปั่นไอเดียไว |
| **2. Creative Vibe & Media** | **Google Flow Music** | Web OAuth + Gemini API (`GEMINI_API_KEY` / Lyria) | Mode 1, 2, 3 | แชตปรับฟีลและเพิ่มเครื่องดนตรีแบบโต้ตอบ + เชื่อมงานภาพ |
| **2. Creative Vibe & Media** | **MusicGPT** | REST API (`MUSICGPT_API_KEY`) + Web Studio | Mode 1, 2, 3 | สร้างเพลง รีมิกซ์ และแยก Stems ในที่เดียว |
| **2. Creative Vibe & Media** | **Tunee / Freebeat / Boomy** | Web Studio | Mode 2, 3 | Tunee แชตทำบีต; Freebeat ทำ MV ซิงก์จังหวะ; Boomy ออกอัลบั้มสตรีมมิง |
| **3. Instrumental & BGM** | **Stable Audio** | Stability REST API (`STABILITY_API_KEY`) + Open-Weight Local / HF MCP | Mode 1, 2, 3 | คุมความยาวเป๊ะระดับวินาที เก่งบรรเลงและ SFX |
| **3. Instrumental & BGM** | **Beatoven.ai / Mubert** | REST API (`BEATOVEN_API_KEY` / `MUBERT_API_KEY`) + Web | Mode 1, 2, 3 | Beatoven ปรับอารมณ์ตามช่วงวิดีโอ; Mubert สตรีมเพลงคลอไร้รอยต่อ |
| **3. Instrumental & BGM** | **Soundraw / AIVA / Loudly / Soundful** | Web Studio / Partner API (AIVA ส่งออก MIDI ได้) | Mode 2, 3 | ปลอดภัยเรื่องลิขสิทธิ์; Soundraw ปรับ Bar-by-bar; AIVA ส่ง MIDI เข้า DAW |
| **4. Dev & Open-Source** | **MusicGen (Meta)** | Local Python (`transformers`) / Hugging Face MCP (`https://huggingface.co/mcp`) | Mode 1, 2, 3 | ฟรี รันบนเครื่องตัวเองได้ แปลงข้อความ/เมโลดี้เป็นเพลงบรรเลง |
| **4. Dev & Open-Source** | **Google Lyria API** | `google-genai` SDK (`GEMINI_API_KEY`) / Vertex AI OAuth | Mode 1, 2, 3 | เชื่อม API ในแอป Vibe Coding โดยตรง |
| **5. SFX & Ambience MCP** | **Soundza MCP** | Streamable HTTP MCP + Free OAuth (`https://mcp.soundza.com/mcp/oauth`) | Mode 1, 3 | SFX, Ambience และ Music Loops ฟรีใช้เชิงพาณิชย์ได้ |
| **5. SFX & Ambience MCP** | **SFXMint MCP** | Keyless Streamable HTTP MCP (`https://sfxmint.com/mcp`) + REST API | Mode 1, 3 | CC0 Public Domain SFX ค้นหาและโหลดได้โดยไม่ต้องใช้ API Key |
| **6. AI DAW Multi-Track** | **Suno Studio / Soundverse / Veena / ACE Studio / MusicCreator** | Web AI DAW / ACE Bridge Plugin (ดู `multitrack-vibe-composer`) | Mode 1, 2, 3 | แต่งเพลงแบบ Vibe + Multi-Track แยก Stems / แก้ MIDI / Automation |
| **7. Free / Open-Source DAW MCP** | **Audionaut / Audacity 4 / Ardour (OSC) / `audio-studio-mcp`** | Local Free MCP (`npx`/`uvx` — ตั้งค่าผ่าน `scripts/daw_mcp_setup.py` และ `free-daw-mcp-setup`) | Mode 1, 3 | คุมตัดต่อ แยก Stems, Mute/Solo/Gain, 140+ คำสั่ง และเจน Stable Audio ฟรีบนเครื่อง |

## 3. การตั้งค่า MCP & OAuth (คัดลอกจาก `config/mcp_templates/`)
- **Antigravity Desktop:** แก้ไข `~/.gemini/antigravity/mcp_config.json` (ใช้ key `"serverUrl"` ตามแม่แบบ `config/mcp_templates/antigravity_desktop_mcp.json`)
- **`agy` CLI:** แก้ไข `~/.gemini/settings.json` (ใช้ key `"httpUrl"` ตามแม่แบบ `config/mcp_templates/agy_cli_settings.json`)
- **กรณีติดปัญหา OAuth บน Suno หรือ Soundza:** ใช้ `mcp-remote` แทน:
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

## 4. การตั้งค่า REST API, CLI และ Local Models
1. คัดลอก `.env.example` เป็น `.env` แล้วใส่เฉพาะ API Key ของแพลตฟอร์มที่ต้องการใช้ (ห้าม commit `.env` และห้ามส่ง key ในแชท)
2. **MiniMax `mmx` CLI:** ล็อกอินผ่าน `mmx auth login` และตรวจสอบสิทธิ์ด้วย `mmx auth status` ก่อนเรียก `python scripts/api_connectors.py minimax ...`
3. **Google Lyria / Gemini API:** ใช้ SDK ปัจจุบัน `google-genai` (`pip install google-genai`) ห้ามใช้ legacy `google-generativeai` (ตามกฎ `gemini-api-dev`)
4. **ElevenLabs / Stable Audio / SFXMint / Local MusicGen:** เรียกใช้งานผ่าน `python scripts/api_connectors.py <subcommand>` พร้อม `--confirm-spend` หลังผู้ใช้กดอนุมัติแล้วเท่านั้น

## 5. กฎความปลอดภัยการเชื่อมต่อ (จาก `mcp-config-guard`, `mcp-wire-check` & `muapi-media`)
- ใช้ HTTPS เท่านั้น และไม่ส่ง Header API Key ต่อไปยัง URL ดาวน์โหลดไฟล์เสียง CDN ภายนอก
- หากแพลตฟอร์มใดไม่มี API/MCP หรือผู้ใช้ยังไม่ได้ล็อกอิน ให้รายงานอย่างโปร่งใสและเสนอสลับไปยัง **Mode 2 (Manual Master Prompt)** ทันที ห้ามเดา Endpoint ขึ้นมาเอง
- ก่อนสั่งสร้างเพลงแบบเสียเครดิตทุกครั้ง ต้องผ่าน **Approval Gate** และส่งคำขอ POST เพียงครั้งเดียวต่อ 1 งาน (ห้ามวนลูป retry คำขอเสียเงินอัตโนมัติหากสถานะไม่ชัดเจน)
