---
name: master-prompt-architect
description: โหมด 2 (Manual Master Prompt) — สร้าง Master Prompt แบบ Copy-Paste ที่ปรับจูนให้ตรงโครงสร้างและข้อจำกัดตัวอักษรของทุกแพลตฟอร์มใน config/platforms_registry.json พร้อมส่งออกไฟล์ Markdown สะอาดลง ./output/ (คัดเลือกและปรับปรุงจาก antigravity-awesome-skills: prompt-engineering-patterns, enhance-prompt, pro-motion + suno-studio-producer)
---

# Skill: Master Prompt Architect (Mode 2 — Any Platform)
*(Synthesized from `antigravity-awesome-skills`: `prompt-engineering-patterns`, `enhance-prompt`, `pro-motion/references/audio-first.md` §4 & `suno-studio-producer`)*

ใช้ทักษะนี้ใน **Mode 2 (Manual Master Prompt)** หรือเมื่อผู้ใช้ต้องการนำ Prompt ไปสร้างเพลง/แยกสเต็ม/ทดลองหลายแพลตฟอร์มด้วยตนเอง โดยไม่ต้องตั้งค่า API Key หรือ MCP

## 1. หลักการออกแบบ Master Prompt ระดับโปรดิวเซอร์
1. **Instrument-First Beats Generic Labels:** ระบุเครื่องดนตรีจริงและเนื้อเสียง (เช่น *"warm analog Juno synth, punchy live acoustic snare, deep Rhodes chords, fingerstyle slap bass"*) ดีกว่ายัดชื่อแนวเพลงอิเล็กทรอนิกส์ซ้อนกันหลายคำ
2. **Describe the Recording, Not Artist Names:** ห้ามใส่ชื่อศิลปินจริงหรือชื่อวงดนตรีโดยเด็ดขาด ให้บรรยายบุคลิกการอัดเสียงแทน (เช่น *"close-mic breathy female vocal, warm chest voice, natural room reverb, subtle doubled chorus harmonies"*)
3. **Define the Musical Arc:** บอกพัฒนาการพลังงานตั้งแต่วินาทีแรกจนจบ (เช่น *"starts sparse with rain and Rhodes, builds tension into wide anthemic chorus, half-time emotional bridge, clean fade out"*)
4. **Strict Char & Syntax Compliance:** ปรับรูปประโยคและนับจำนวนตัวอักษรให้ตรงตามข้อจำกัดของแต่ละแพลตฟอร์มใน `config/platforms_registry.json` เสมอ

## 2. สูตรแปล Master Prompt สำหรับทุกกลุ่มแพลตฟอร์ม

| แพลตฟอร์ม | ข้อจำกัด / โครงสร้าง | รูปแบบ Master Prompt ที่ต้องส่งมอบ |
| :--- | :--- | :--- |
| **Suno** | Style `<= 200` chars + Custom Lyrics | `[Genre], [Sub-genre], [Mood], [BPM], [Vocal Type], [Instruments]` + เนื้อเพลงพร้อม `[Metatags]` และ `(ad-libs)` |
| **Udio** | Style `<= 350` chars + Section Timeline (32s) | แท็กสไตล์ + ยุคซาวด์ + เนื้อเสียงร้อง + แผนต่อท่อนทีละ 32 วินาที (Intro $\rightarrow$ Verse $\rightarrow$ Chorus $\rightarrow$ Bridge $\rightarrow$ Outro) |
| **ElevenLabs Music** | Natural Brief `<= 1000` chars | บรีฟโปรดักชันภาษาธรรมชาติแบบละเอียด (การอัดเสียงร้อง, พื้นที่ห้อง, ไดนามิกแต่ละท่อน, BPM, Key) + Lyrics |
| **MiniMax Music / Mureka / Sonauto** | Style `<= 300–500` chars + Lyrics | แนวเพลง, อารมณ์, ความแน่นของดนตรี, ลีลาเสียงร้อง + เนื้อเพลงแบ่งท่อนชัดเจน (Mureka ระบุ Reference Mood เพิ่มได้) |
| **Google Flow Music / Tunee** | Conversational Vibe Script (Multi-Turn) | ชุดคำสั่งแชต 3–4 รอบ: Turn 1 ตั้งโครงสร้างและอารมณ์ $\rightarrow$ Turn 2 เพิ่ม/ลดเครื่องดนตรี $\rightarrow$ Turn 3 ปรับจุดพีคและตอนจบ |
| **Freebeat** | Audio Vibe + Beat-Synced MV Brief | Audio Prompt คู่กับ Visual Storyboard ที่ระบุจังหวะตัดภาพตรงกับ Beat/Drop |
| **Stable Audio / MusicGen / Google Lyria** | Pure Instrumental `<= 300–600` chars + Duration | บรรยายเครื่องดนตรี, BPM, Key, ความสะอาดของมิกซ์, **Negative Prompt** (สิ่งที่ไม่อยากได้ เช่น *no vocals, no muddy bass*) และความยาวเป็นวินาที |
| **Soundraw / Beatoven.ai / Mubert / Loudly / Boomy** | Parameter & Energy Blueprint | ตารางตั้งค่าสำเร็จรูป: Mood, Genre, Theme, Tempo, Key, Length + แผนพลังงานรายท่อน (Bar-by-Bar / Scene-by-Scene) |
| **AIVA** | Orchestral / Game MIDI Spec | Ensemble Instrumentation, Scale/Key, BPM, Dynamic Articulation และคำแนะนำส่งออกไฟล์ `.mid` เข้า DAW |

## 3. ขั้นตอนส่งมอบ Master Prompt Pack (Mode 2)
0. **ถามเรื่องเนื้อเพลงก่อนเสมอ:** หากผู้ใช้ยังไม่ได้ระบุว่าต้องการให้แต่งเนื้อเพลงให้ มีเนื้อเพลงมาเอง หรือต้องการดนตรีบรรเลงล้วน ให้ถามยืนยันก่อนสร้าง Master Prompt Pack ทุกครั้ง
1. **สร้างชุด Master Prompt:**
   - หากผู้ใช้ระบุแพลตฟอร์มชัดเจน $\rightarrow$ สร้าง Prompt เฉพาะแพลตฟอร์มนั้นพร้อมตัวเลือก 2 สไตล์ (Safe Signature vs Bold Fusion)
   - หากผู้ใช้ไม่ระบุ $\rightarrow$ คัดเลือก **Top 3 แพลตฟอร์มที่เหมาะที่สุด** (เช่น 1 ตัวเลือกมีเสียงร้อง + 1 ตัวเลือกบรรเลง/BGM + 1 ตัวเลือกฟรี/Open-Source)
2. **ตรวจสอบด้วย Guardrails:**
   - นับจำนวนตัวอักษรทุก Prompt (เช่น Suno `148/200 chars`)
   - ตรวจว่าไม่มีชื่อศิลปินจริง ไม่มีข้อความการันตีลิขสิทธิ์ 100%
3. **บันทึกเป็นไฟล์ Markdown สะอาดลง `./output/`:**
   - รัน `python scripts/platform_router.py export-prompt-pack --spec-json <spec.json>` หรือเขียนไฟล์ลง `./output/<YYYY-MM-DD>-<slug>-master-prompt.md` ด้วย UTF-8 (ปราศจาก ASCII art และปราศจากคำแนะนำแปลง PDF ภายในไฟล์)
4. **เชื่อมต่อไปยัง Mode 3 (Hybrid Assembly):**
   - แจ้งผู้ใช้อย่างชัดเจนว่า: *"เมื่อสร้างและดาวน์โหลดไฟล์เสียงจากแพลตฟอร์มที่เลือกแล้ว สามารถนำไฟล์ `.wav` หรือ `.mp3` มาวางใน `stocks/<slug>/` เพื่อให้ Agent ช่วยประกอบ มิกซ์ SFX และมาสเตอร์เป็นไฟล์สมบูรณ์ใน Mode 3 ได้ทันที"*
