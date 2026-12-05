---
name: suno-studio-producer
description: สูตรเขียน Style Prompt ไม่เกิน 200 ตัวอักษร และขั้นตอนการใช้ Suno MCP เพื่อ Generate, Extend, Cover และสร้างหลายเวอร์ชัน
---

# Skill: Suno Studio Producer

ใช้ทักษะนี้ในการออกแบบเสียง เขียน Style Prompt และควบคุมการทำงานของ Suno MCP

## 1. สูตรการเขียน Style Prompt (ไม่เกิน 200 ตัวอักษร)
จัดเรียงองค์ประกอบตามลำดับความสำคัญ คั่นด้วยเครื่องหมายจุลภาค `,`:

`[Genre], [Sub-genre], [Mood], [BPM], [Vocal Type], [Instruments]`

- **ข้อกำหนดเข้มงวด:**
  1. ความยาวรวมทั้งหมด **ห้ามเกิน 200 ตัวอักษร** (นับรวมช่องว่างและเครื่องหมายจุลภาค)
  2. **ห้ามใส่ชื่อศิลปินจริงหรือชื่อวงดนตรี**
  3. ใช้คำศัพท์ภาษาอังกฤษที่ Suno เข้าใจแม่นยำ

### ตัวอย่าง Style Prompt ที่ดี
- **T-Pop:** `T-Pop, upbeat dance-pop, bright and energetic, 118 BPM, sweet female vocals with catchy harmonies, synth bass, funky electric guitar, crisp drums` (146 chars)
- **Thai Indie:** `Thai Indie Pop, dream pop, nostalgic and melancholic, 88 BPM, warm breathy male vocals, chorus electric guitar, Rhodes piano, soft analog drums` (145 chars)
- **Lo-fi:** `Lo-fi Hip Hop, chillhop, cozy late-night rain mood, 76 BPM, soft soulful female vocals, dusty vinyl crackle, warm Rhodes chords, mellow bass` (141 chars)

---

## 2. ขั้นตอนการเรียกใช้ Suno MCP

### A. สร้างเพลงใหม่ (Generate New Song)
1. ตรวจสอบว่าได้แสดง **Title**, **Style Prompt (พร้อมจำนวนตัวอักษร)** และ **Lyrics** ให้ผู้ใช้ยืนยันแล้ว (ตามกฎใน `AGENTS.md`)
2. เรียกใช้เครื่องมือสร้างเพลงของ Suno MCP ในโหมด Custom (`custom_mode: true`) โดยส่ง `title`, `tags` (Style Prompt) และ `prompt` (Lyrics)
3. เมื่อได้ผลลัพธ์ ให้บันทึก `Track ID / Clip ID` และลิงก์ไฟล์เสียงลงใน `tracks/<YYYY-MM-DD>-<song-slug>.md`

### B. การแก้ไขและต่อเพลงด้วย Extend (Extend from Track ID)
เมื่อผู้ใช้ต้องการปรับแก้เพลงเดิม เช่น *"ช้าลงหน่อย"*, *"เพิ่มท่อนบริดจ์"*, *"ต่อท่อนจบให้ยาวขึ้น"*:
1. อ่าน `Track ID` ล่าสุดจากไฟล์ใน `tracks/`
2. **กรณีเพิ่มท่อนต่อจากเพลงเดิม (เช่น เพิ่ม Bridge + Final Chorus + Outro):**
   - ใช้คำสั่ง `extend` โดยอ้างอิง `clip_id` เดิม กำหนดเวลาเริ่มต้น (`continue_at` ในหน่วยวินาที ณ จุดจบของท่อนก่อนหน้า) และใส่เนื้อเพลงเฉพาะท่อนใหม่ที่ต่อเพิ่ม
3. **กรณีเปลี่ยนจังหวะหรืออารมณ์ทั้งเพลง (เช่น "ช้าลงหน่อย"):**
   - แนะนำให้ใช้ `cover` / `remix` หรือสร้างเวอร์ชันใหม่โดยปรับค่า `[BPM]` และ `[Mood]` ใน Style Prompt (เช่น ลดจาก `110 BPM` เป็น `82 BPM`) เพื่อให้จังหวะทั้งเพลงเปลี่ยนอย่างสมบูรณ์

### C. การทำ Cover / Mashup และสร้างหลายเวอร์ชัน (Multi-Version)
- **Cover / เปลี่ยนแนวเพลง:** ใช้เครื่องมือ `cover` ของ Suno MCP อ้างอิง `clip_id` ต้นฉบับ แล้วเปลี่ยน `Style Prompt` เป็นแนวเพลงใหม่ที่ต้องการ
- **ขออีก 3 เวอร์ชัน:** สั่งเรียก `generate` ซ้ำตามจำนวนรอบที่ผู้ใช้ต้องการ (ปกติ 1 การเรียกของ Suno จะได้ 2 คลิป ดังนั้นการขอ 3-4 เวอร์ชันให้เรียก 2 ครั้ง) พร้อมปรับแต่ง `Style Prompt` เล็กน้อยในแต่ละรอบเพื่อให้ได้ตัวเลือกที่หลากหลาย แล้วบันทึกทุก `Track ID` ลงในตารางเวอร์ชัน
