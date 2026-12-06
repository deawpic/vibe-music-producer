# <Song Title>

- **Date:** `<YYYY-MM-DD>`
- **Slug:** `<song-slug>`
- **Track Architecture:** `Single-Track` | `Vibe + Multi-Track`
- **Active Mode:** `Mode 1: Automatic` | `Mode 2: Manual Master Prompt` | `Mode 3: Hybrid Assembly`
- **DAW / Editor Used:** `None` | `Suno Studio` | `Soundverse` | `Veena` | `ACE Studio` | `MusicCreator` | `Audionaut MCP` | `Audacity 4 MCP` | `Ardour MCP` | `FFmpeg Assembler`
- **Status:** `Concept` | `Approved` | `Prompt Exported` | `Generated` | `Assembled & Mastered`
- **Language:** `Thai` | `English` | `Thai-English` | `Instrumental` | `Other`
- **Genre / Fusion:** `<Primary Genre> x <Sub-Genre / Fusion>`
- **Tempo / Key / Target Duration:** `<BPM> BPM` | `<Key>` | `<Seconds>s`
- **Target Platforms:** `<e.g. Suno, ElevenLabs Music, Stable Audio, Soundza>`

---

## 1. Music Production Blueprint & Energy Map

| Time | Section | Energy (1–5) | Instrumentation & Sonic Notes | Purpose / Cue |
| :--- | :--- | :--- | :--- | :--- |
| `0:00–0:12` | Intro | `2/5` | `<Intro ambience & hook>` | Opening hook |
| `0:12–0:40` | Verse 1 | `3/5` | `<Groove & lead>` | Narrative setup |
| `0:40–1:10` | Chorus | `5/5` | `<Full band / peak>` | Main hook |
| `1:10–1:40` | Bridge / Break | `3/5` | `<Contrast / solo>` | Dynamic shift |
| `1:40–2:15` | Final Chorus & Outro | `5/5 -> 1/5` | `<Climax & clean ending>` | Resolution |

---

## 2. Platform Master Prompts

### Primary Platform (`<Platform Name>` — `<char_count>/<max_chars>` chars)
```text
<Platform-optimized style prompt without real artist names>
```

### Secondary / Instrumental Platform (`<Platform Name>` — `<char_count>/<max_chars>` chars)
```text
<Optional second platform prompt or negative prompt>
```

- **Exported Master Prompt Pack:** `./output/<YYYY-MM-DD>-<song-slug>-master-prompt.md`

---

## 3. Lyrics & Universal Metatags (Skip if Instrumental)
```text
[Intro]

[Verse 1]

[Pre-Chorus]

[Chorus]

[Verse 2]

[Pre-Chorus]

[Chorus]

[Bridge]

[Chorus]

[Outro]
```

---

## 4. Mode 1 Automatic Generation Records (Verified IDs Only)

| Version | Platform | Action (`Generate`/`Extend`/`Cover`) | Verified Track / Job ID | Output URL / Local File | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| v1.0 | `<Platform>` | Generate | `<verified-id-or-n/a>` | `<url-or-path>` | Initial take |

---

## 5. Mode 3 Hybrid Assembly Inventory & Master Outputs

### Stock & Multi-Track Stem Cue Sheet (`stocks/<song-slug>/` — Read-Only)
| Track # | File | Stem Role | Source Platform / DAW | Status (`Active`/`Mute`/`Solo`) | Pan (`-1`..`+1`) | Gain (dB) | License | Verified Duration (s) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `T01` | `01_lead_vocal.wav` | Lead Vocal | `<Platform / DAW>` | `Active` | `0.0` | `+1.0` | `<Plan / CC0>` | `<sec>` |
| `T02` | `02_instrumental_bed.wav` | Music Bed | `<Platform / DAW>` | `Active` | `0.0` | `0.0` | `<Plan / CC0>` | `<sec>` |

### Master Deliverables (`exports/<song-slug>/`)
| Deliverable | Preset | Duration (s) | Integrated LUFS | True Peak (dBTP) | Report Path |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `<song-slug>-master.wav` | `streaming (-14 LUFS)` | `<sec>` | `<lufs>` | `<dbtp>` | `./output/<YYYY-MM-DD>-<song-slug>-assembly-report.md` |

---

## 6. Version History & Revision Log
- **v1.0 (`<YYYY-MM-DD>`):** สร้าง Blueprint, Master Prompts และโครงสร้างเพลงเริ่มต้น
