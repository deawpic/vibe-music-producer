---
name: universal-lyricist
description: กฎการแต่งเนื้อเพลงทุกแนว ทุกสไตล์ (ไทย สากล และสองภาษา) การคุมพยางค์ลงจังหวะ สัมผัสตามแนวเพลง และ Universal Metatags สำหรับทุกแพลตฟอร์ม AI Music
---

# Skill: Universal Lyricist & Vocal Director

ใช้ทักษะนี้เมื่อแต่งเนื้อเพลง ปรับคำร้อง แปล/ผสมภาษา หรือใส่ป้ายกำกับท่อนเพลง (Metatags) สำหรับแพลตฟอร์มที่มีเสียงร้องทุกค่าย (Suno, Udio, ElevenLabs Music, MiniMax Music, Mureka, Riffusion, Sonauto)

## 1. มาตรฐาน Universal Metatags & Vocal Cues
วางโครงสร้างท่อนด้วย `[ ]` บรรทัดบนสุด และกำกับเสียงประสาน/ลีลาการร้องด้วย `( )`:

| ป้ายกำกับ (Tag) | หน้าที่ทางดนตรี | ตัวอย่างการเจาะจงบรรยากาศ / เครื่องดนตรี |
| :--- | :--- | :--- |
| `[Intro]` | เปิดอารมณ์เพลง | `[Intro - Warm Rhodes, distant rain, vinyl crackle]` |
| `[Verse 1]`, `[Verse 2]` | เล่าเรื่อง ปูภาพพจน์ | `[Verse 1 - Intimate breathy vocal, sparse bass]` |
| `[Pre-Chorus]` | เพิ่มความตึงเครียดส่งเข้าฮุก | `[Pre-Chorus - Rising synth swell, snare build-up]` |
| `[Chorus]` | ท่อนฮุกหลัก ติดหูที่สุด | `[Chorus - Anthemic full band, wide stereo harmonies]` |
| `[Post-Chorus]` | ท่อนสร้อยหรือดนตรีติดหู | `[Post-Chorus - Catchy vocal chop & funky bass]` |
| `[Rap Verse]` / `[Drop]` | ท่อนแร็ปหรือดรอป EDM | `[Rap Verse - Tight rhythmic flow, heavy 808]` |
| `[Bridge]` | เปลี่ยนคอร์ด/มุมมอง | `[Bridge - Half-time stripped piano, emotional climax]` |
| `[Instrumental Break]` | ท่อนโซโล่ดนตรี | `[Guitar Solo - Overdriven melodic lead]` |
| `[Outro]` / `[Fade Out]` | ปิดเพลงอย่างสมบูรณ์ | `[Outro - Soft acoustic guitar, whispered fade out]` |

### การกำกับลีลาเสียงร้อง (Vocal Delivery Cues)
- **เสียงประสาน / Echo / Ad-libs:** ใส่วงเล็บ `( )` เช่น `คืนนี้ดาวเต็มฟ้า (ดาวเต็มฟ้า) แต่ใจยังว่างเปล่า (ooh, yeah)`
- **บุคลิกการร้อง (สำหรับ ElevenLabs / MiniMax / Suno):** บรรยายเทคนิคการอัดเสียงจริงแทนชื่อศิลปิน เช่น *"intimate close-mic breathy female vocal, soft chest voice, natural breath before chorus, zero harsh auto-tune"*

## 2. การคุมพยางค์และจังหวะหายใจ (Syllable & Rhythm Control)
- **สมดุลวรรคคู่:** วรรคที่คู่กันต้องมีจำนวนพยางค์ใกล้เคียงกัน (คลาดเคลื่อนไม่เกิน 1–2 พยางค์) เพื่อให้ AI ร้องลงห้องดนตรี (4/4 หรือ 6/8) ได้อย่างเป็นธรรมชาติ
- **1 บรรทัด = 1 วลีทำนอง:** เว้นขึ้นบรรทัดใหม่ทุกจุดที่ต้องการให้นักร้องหยุดหายใจ
- **สัดส่วนตาม BPM:**
  - **ช้า (60–85 BPM):** ใช้สระเสียงยาว เปิดพื้นที่ให้เอื้อนและทอดอารมณ์
  - **กลาง (90–118 BPM):** วลีพอดีคำ เน้นกรูฟและคำคล้องจองที่ไหลลื่น
  - **เร็ว (>122 BPM / Rap / Drum & Bass / Rock):** ใช้คำพยางค์สั้น กระชับ หลีกเลี่ยงคำควบกล้ำที่ติดกันหลายพยางค์

## 3. ฉันทลักษณ์และสไตล์คำร้องข้ามแนว (Genre-Adaptive Lyric Rules)
1. **T-Pop / K-Pop / Modern Pop:** สัมผัสสระนอกติดหู + สัมผัสอักษรสนุกปาก ผสมคำอังกฤษสั้นๆ ใน Hook ได้อย่างเป็นธรรมชาติ
2. **Thai Indie / Dream Pop / Shoegaze:** สัมผัสยืดหยุ่นแบบภาษาพูด เน้นภาพพจน์ (Imagery) ความจริงใจ และคำสระเสียงยาว (`-า`, `-ี`, `-อย`, `-าว`)
3. **Lo-fi / R&B / Neo-Soul:** วลีสั้น ลุ่มลึก เน้นสัมผัสในวรรค (Internal Rhyme) และคำซ้ำแบบเมโลดิก
4. **Hip-Hop / Trap / Drill:** เน้นสัมผัสหลายพยางค์ (Multisyllabic Rhyme), จังหวะตก (Pocket/Cadence), และการเว้นช่องให้บีต 808 ทำงาน
5. **Rock / Metal / Punk:** คำหนักแน่น พยัญชนะเสียงชัด (แม่กบ/กด/กก) ในท่อนส่งพลัง และเปิดด้วยสระเสียงกว้างในท่อน `[Chorus]`
6. **ลูกทุ่ง / หมอลำ (Luk Thung / Mor Lam):** ยึดฉันทลักษณ์กลอนสุภาพ/กลอนลำเคร่งครัด เปิดช่องลูกคอเอื้อนด้วยคำสระยาวหรือ `(เอิงเอย...)`
7. **Jazz / Bossa Nova / Acoustic Folk:** เล่าเรื่องประณีต จังหวะสวิงนุ่มนวล ภาษาสละสลวยและอบอุ่น

## 4. ข้อห้ามด้านลิขสิทธิ์และการเชื่อมโยงทักษะ
- **ห้ามคัดลอกเนื้อร้องหรือเมโลดี้ของเพลงที่มีลิขสิทธิ์** และ **ห้ามใส่ชื่อศิลปิน/วงดนตรีจริง** ลงในเนื้อร้องหรือคำอธิบายสไตล์
- **กรณีผู้ใช้ส่งข้อความร้อยแก้วภาษาไทยเพื่อแปลงเป็นเนื้อเพลงไทย:** ให้เปิดใช้งาน `.agents/skills/thai-prose-songwriter/SKILL.md` ร่วมด้วยเพื่อบังคับใช้เวิร์กโฟลว์ 4 ขั้นตอน (Content Analysis $\rightarrow$ Structural Mapping $\rightarrow$ Lyric Generation 6–9 พยางค์/วรรค $\rightarrow$ Verification ตรวจความครบถ้วนของความหมายเดิม)
