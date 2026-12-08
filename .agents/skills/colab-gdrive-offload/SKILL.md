---
name: colab-gdrive-offload
description: คู่มือส่งงานประมวลผลเสียงหนักๆ (Demucs 6-Stems, MusicGen-Large, Stable Audio Open, Basic Pitch Audio-to-MIDI, Matchering AI Mastering) ไปรันบน Google Colab GPU ผ่าน Google Drive Folder Sync (File-Based RPC) พร้อมคำเตือน TOS เรื่อง Remote SSH และคำแนะนำติดตั้ง Google Drive for Desktop
---

# Skill: Google Colab GPU Offload via Google Drive Folder Sync

ใช้ทักษะนี้เมื่อผู้ใช้มีโควตา **Google Colab GPU (T4 / L4 / A100)** และต้องการส่งงานประมวลผลเสียงหนักๆ ออกจากเครื่อง Local ไปรันบนคลาวด์ให้เร็วขึ้น 10–30 เท่า โดยไม่ต้องลงไลบรารี PyTorch/CUDA ขนาด 10–20 GB บนเครื่องส่วนตัว

> [!CAUTION]
> **คำเตือนสำคัญด้าน Terms of Service (TOS) ของ Google Colab (ต้องแจ้งผู้ใช้เสมอ):**
> 1. **ห้ามเปิด Remote SSH บน Google Colab Free Tier โดยเด็ดขาด** เพราะผิด Terms of Service ของ Google และเสี่ยงถูกระงับบัญชี การเปิด Remote SSH อนุญาตเฉพาะแพ็กเกจแบบเสียเงิน (**Colab Pro / Pro+ / Google AI Pro / Ultra**) เท่านั้น
> 2. **ทางเลือกที่ปลอดภัยตาม TOS 100%:** โปรเจกต์นี้ใช้ระบบ **Google Drive Folder Sync (File-Based Watch-Folder RPC)** ซึ่งไม่ต้องเปิด SSH, ไม่ต้องทำ Tunnel และมีระบบ Auto-Checkpoint ลง Google Drive ในตัว
> 3. **สิ่งที่ต้องติดตั้งบนเครื่อง Local:** แนะนำให้ผู้ใช้ติดตั้ง **Google Drive for Desktop** ก่อนเริ่มใช้งาน เพื่อให้โฟลเดอร์ `MyDrive/vibe-music-producer-bridge` ซิงก์ระหว่างเครื่องกับ Colab อัตโนมัติ

---

## 1. สถาปัตยกรรม Watch-Folder Queue ผ่าน Google Drive

```mermaid
flowchart LR
    Local["Local Agent<br/>scripts/colab_gdrive_worker.py"] -- "1. ตรวจ heartbeat.json" --> Check{"Colab Online?"}
    Check -- "No / Stale (>60s)" --> Fallback["Local CPU Fallback<br/>(FFmpeg / Local Demucs)"]
    Check -- "Yes (T4 / L4 / A100)" --> Stage["2. Atomic Stage -> Drive/queue/"]
    Stage --> Daemon["3. Colab Daemon ย้ายไป processing/"]
    Daemon --> GPU["4. รัน GPU Task<br/>(Demucs / MusicGen / MIDI / Master)"]
    GPU --> Done["5. เขียนผลลัพธ์ + result.json -> completed/"]
    Done --> Collect["6. Local Worker คัดลอกลง tracks/ หรือ exports/"]
    Collect --> Verify["7. ตรวจไฟล์จริงด้วย FFprobe (Iron Law)"]
```

### โครงสร้างโฟลเดอร์สะพานเชื่อม (`<COLAB_GDRIVE_BRIDGE_DIR>`)

| โฟลเดอร์ย่อย | บทบาทหน้าที่ |
| :--- | :--- |
| `status/heartbeat.json` | อัปเดตทุก 15 วินาทีโดย Colab Daemon (ระบุ `gpu_name`, `vram_free_mb`, `state`, `timestamp`) |
| `queue/<job_id>/` | Local Worker เขียนแบบ Atomic (`.staging_<job_id>` $\rightarrow$ rename) พร้อม `job.json` และไฟล์อินพุต |
| `processing/<job_id>/` | โฟลเดอร์งานที่ Colab GPU กำลังประมวลผลอยู่ |
| `completed/<job_id>/` | ผลลัพธ์ (`.wav` / Stems / `.mid`) พร้อม `result.json` ที่เขียนแบบ Atomic |
| `archive/<job_id>/` | เก็บประวัติงานที่ประมวลผลแล้วเพื่อกู้คืนกรณีเซสชันหลุด |
| `daemon/colab_gdrive_daemon.py` | ไฟล์สคริปต์ Daemon ที่วางไว้ให้ Notebook เรียกรันได้ทันที |

---

## 2. ขั้นตอนตั้งค่าเริ่มต้นสำหรับผู้ใช้

1. **ติดตั้ง Google Drive for Desktop** บนเครื่อง (Windows/macOS) และล็อกอินบัญชีเดียวกับที่ใช้ Google Colab
2. **ตั้งค่าไฟล์ `.env`:** คัดลอกจาก `.env.example` แล้วกำหนด:
   - `COLAB_GDRIVE_ENABLED=true`
   - `COLAB_GDRIVE_BRIDGE_DIR=<ตำแหน่งโฟลเดอร์ MyDrive/vibe-music-producer-bridge ที่ Mount บนเครื่อง>`
3. **เปิด Colab Notebook:** อัปโหลด `colab/Vibe_Producer_GDrive_Worker.ipynb` ไปยัง Google Colab, เลือก Runtime แบบ **GPU (T4 / L4 / A100)**, อัปโหลด `colab/colab_gdrive_daemon.py` ลงใน `MyDrive/vibe-music-producer-bridge/daemon/` แล้วกดรัน Cell 1 $\rightarrow$ 2 $\rightarrow$ 3
4. **ตรวจสถานะการเชื่อมต่อจากเครื่อง Local:**
   ```bash
   python scripts/colab_gdrive_worker.py status
   ```

---

## 3. งาน GPU ทั้ง 5 ประเภทและคำสั่งใช้งาน

| งาน (Task) | โมเดลบน Colab GPU | คำสั่งเรียกใช้งานจาก Local |
| :--- | :--- | :--- |
| **1. แยก Stems ระดับสตูดิโอ** | Demucs (`htdemucs_6s` / `htdemucs_ft`) | `python scripts/stem_splitter.py split stocks/<slug>/song.mp3 --slug <slug> --model htdemucs_6s --compute auto --confirm-compute` |
| **2. สร้างเพลง Open-Source (Mode 1)** | Meta `MusicGen-Large` | `python scripts/api_connectors.py colab-musicgen --prompt "..." --duration 30 --out exports/<slug>/mg.wav` |
| **3. สร้าง BGM/SFX Open-Weight** | `Stable Audio Open 1.0` | `python scripts/api_connectors.py colab-stable-audio --prompt "..." --duration 30 --out exports/<slug>/sa.wav` |
| **4. แปลงเสียงเป็น MIDI** | Spotify `Basic Pitch` | `python scripts/colab_gdrive_worker.py run --task midi --input tracks/<slug>/stems/piano.wav --output tracks/<slug>/midi` |
| **5. Reference AI Mastering** | `Matchering` | `python scripts/colab_gdrive_worker.py run --task master --input exports/<slug>/mix.wav --reference stocks/<slug>/ref.wav --output exports/<slug>/ai_master` |

---

## 4. กฎความปลอดภัย, FinOps และ Crash Recovery
1. **FinOps Compute Unit Approval Gate:** ก่อนส่งงานหนัก (เช่น `MusicGen-Large` นานกว่า 30 วินาที หรือ `htdemucs_6s`/`htdemucs_ft` หลายเพลง) ต้องแจ้งผู้ใช้ว่าจะใช้ **Colab Compute Units** และขอการยืนยันก่อนใส่ธง `--confirm-compute`
2. **Read-Only `stocks/` Protection:** ห้ามสั่งเขียนผลลัพธ์กลับเข้าโฟลเดอร์ `stocks/` โดยเด็ดขาด ให้บันทึกเฉพาะใน `tracks/<slug>/stems/`, `tracks/<slug>/midi/` หรือ `exports/<slug>/`
3. **Graceful Fallback & Crash Recovery:** หาก `heartbeat.json` ค้างเกิน 60 วินาทีระหว่างรันงาน (Colab ตัดการเชื่อมต่อ) ให้รายงานอย่างชัดเจนและเสนอ 2 ทางเลือก: (ก) กดรัน Cell 3 ใน Colab ใหม่ หรือ (ข) สลับกลับมารัน Local CPU ด้วย `--compute local`
4. **Verified Evidence Only (Iron Law):** สคริปต์จะตรวจสอบทุกไฟล์เสียงที่ซิงก์กลับมาด้วย `ffprobe` ก่อนรายงานผลสำเร็จเสมอ
