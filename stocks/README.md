# Stocks Folder — Mode 3 (Hybrid Assembly) Input Zone

โฟลเดอร์นี้สำหรับวางไฟล์เสียงดิบ (Stock Files) ที่คุณสร้างเองจากแพลตฟอร์มใดก็ได้ (เช่น Suno, Udio, ElevenLabs, Stable Audio, Soundraw, AIVA, Soundza, SFXMint, หรือไฟล์ที่อัดเอง) เพื่อส่งต่อให้ Agent นำมาประกอบ มิกซ์ และมาสเตอร์ใน **Mode 3: Hybrid Assembly**

## กฎสำคัญ (Read-Only Guarantee)
- Agent จะ **ไม่อ่านเขียนทับหรือลบ** ไฟล์ต้นฉบับในโฟลเดอร์ `stocks/` โดยเด็ดขาด
- ผลงานที่มิกซ์และมาสเตอร์เสร็จแล้วจะถูกส่งออกไปยัง `exports/<project-slug>/` เท่านั้น

## วิธีจัดโฟลเดอร์แนะนำ

สร้างโฟลเดอร์ย่อยตามชื่อโปรเจกต์เพลง แล้ววางไฟล์เสียง (`.wav`, `.mp3`, `.flac`, `.m4a`, `.ogg`) พร้อมตั้งชื่อไฟล์ให้สื่อความหมาย เช่น:

| ไฟล์ตัวอย่างใน `stocks/midnight-drive/` | บทบาทในงานโปรดักชัน | แหล่งที่มาตัวอย่าง |
| :--- | :--- | :--- |
| `01_intro_rain_synth.wav` | ท่อน Intro บรรยากาศฝน + Synth | Stable Audio / Soundza |
| `02_main_song_takeA.mp3` | เพลงหลักพร้อมเสียงร้อง (Verse + Chorus) | Suno / ElevenLabs / Udio |
| `03_bridge_solo.wav` | ท่อน Bridge โซโล่กีตาร์ / ออร์เคสตรา | Udio / AIVA |
| `04_sfx_vinyl_riser.wav` | เอฟเฟกต์ Riser / Transition ก่อนเข้าฮุก | SFXMint / Soundza |
| `05_outro_fade.wav` | ท่อน Outro จบเพลง | Stable Audio / MusicGen |

## คำสั่งเริ่มต้นใช้งาน Mode 3
เมื่อวางไฟล์เสร็จแล้ว พิมพ์บอก Agent ได้เลย เช่น:
> *"ช่วยตรวจสอบไฟล์ใน `stocks/midnight-drive/` แล้วประกอบเป็นเพลงเต็ม พร้อมมิกซ์ SFX และมาสเตอร์ระดับ -14 LUFS"*
