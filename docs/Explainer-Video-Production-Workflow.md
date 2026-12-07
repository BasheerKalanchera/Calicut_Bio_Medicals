# Explainer Video Production Workflow

**Status:** Active production workflow (documented 2026-12-06 from the 3 Dec 2026 trial build).  
**Related plan:** [Explainer-Videos-Implementation-Plan.md](Explainer-Videos-Implementation-Plan.md) (holds the 12-video roadmap, decisions D1–D11, and demo-data rules — not restated here).

---

## 1. Purpose & Output

This workflow produces short (~2-minute), mobile-first onboarding explainer videos (`.mp4`) from live screens of Cabio Sales OS running locally against Dev, paired with:
- A crisp Indian English neural voiceover (`en-IN-NeerjaExpressiveNeural` via `edge-tts`),
- Framed mobile screenshots with timed orange callout boxes and tap-and-pulse animations, and
- Blue intro, framing, and daily-habit closing checklist slides.

**Reference trial build (3 Dec 2026):**
- Video output: `.scratch/01-My-Work-Rep-enIN-v3-neerja.mp4` (`4.89 MB`, `2m 18s`, `780×1688`, 30 fps H.264/AAC)
- Reusable scratch scripts: `build_video_v2.py`, `gen_tts_neerja.py` (stored in the session scratchpad from the 3 Dec build)

---

## 2. Prerequisites (One-Time Setup on Windows)

| Tool / Package | Where Installed | Purpose |
|---|---|---|
| **Google Chrome** with remote debugging enabled | `chrome://inspect/#remote-debugging` (`127.0.0.1:9222`) | Lets `scripts/explainer_capture.py` drive the `localhost:5173` tab and capture screenshots (one "Allow" click per capture run) |
| **FFmpeg & FFprobe** | `C:\ffmpeg-7.1.1-full_build\bin\ffmpeg.exe` & `ffprobe.exe` | Measures `.mp3` durations, muxes H.264/AAC per scene, concatenates final `.mp4` |
| **Python 3.11+ (global, outside `backend/.venv`)** | `Pillow` (`PIL`), `opencv-python` (`cv2`), `numpy`, `edge-tts`, `websocket-client` | Renders slides/overlays and synthesizes Indian English voiceover |
| **Windows UI fonts** | `C:\Windows\Fonts\segoeui.ttf`, `seguisb.ttf`, `segoeuib.ttf` | Typography for title cards and bottom explanation footers |

> [!NOTE]
> Install `edge-tts` into **global Python** (`pip install edge-tts` without `.venv` active) so `backend/.venv` stays clean of video dependencies. Running `edge-tts` requires network access (runs outside the terminal sandbox).

---

## 3. End-to-End Production Steps

### Step 1 — Prepare the App & Demo State
1. Start the local frontend (`http://localhost:5173/demo`) and Dev backend.
2. Confirm clean demo data on Dev per `Explainer-Videos-Implementation-Plan.md` (D3, D10–D11) so no QA/E2E strings (e.g., `zz E2E`, `new customer`, `asdfkasd`) appear on screen.
3. Verify Chrome remote debugging is active (`chrome://inspect/#remote-debugging`).

### Step 2 — Write the Scene Script Before Capturing
Design the storyboard to target **~2 minutes** (~250–300 spoken words at `+12%` rate), structured as:
1. **Intro card** (`Cabio Sales OS` · Video title · `For <Role> · about 2 minutes`)
2. **Framing card (`THE IDEA` / `WHY`)** — 1 memorable hook + 3 bullets explaining why the screen exists without exposing internal architecture (e.g., *"One screen instead of multiple menus"*).
3. **App walkthrough scenes** — 1 scene per screen/state:
   - Short kicker (`YOUR DAILY RADAR`, `1 · COVERAGE`, `2 · CLOSEST TO REVENUE`, etc.)
   - Bold step title + concise 1–2 line footer caption focused on **what the user does and why**
   - Timed orange highlight boxes (`TimedBox`) synced to when the voiceover mentions each metric or button (one group at a time when multiple items exist on one screen)
   - Animated tap-and-pulse indicator (`TapAction`) at the end of a scene right before transitioning to the target tab, button, or modal
4. **Closing card (`YOUR DAILY HABIT` / `OUTCOME`)** — Short title (e.g., *"Your 2-minute morning routine"*) + 3–4 numbered action items + 1-line closing takeaway.

**Voiceover writing rules (learned from 3 Dec iterations):**
- Write **`follow ups`** as two separate words without a hyphen — `"follow-ups"` causes TTS engines to spell out *"follow U-P-S"*.
- Spell out symbols naturally when needed (`"seventy percent plus"`, `"Plus Log"`, `"thirty to forty five or sixty"`).
- Avoid repeating full UI text verbatim; explain the decision or habit the screen supports.

### Step 3 — Capture Mobile Screenshots with `scripts/explainer_capture.py`
1. `python -I scripts/explainer_capture.py start --jobs <scratchpad>/capture-jobs`, run in the background. Chrome asks "Allow remote debugging?" once; after `connected`, the `localhost:5173` tab acts as a `390×844` @ `2x` phone (`780×1688` PNGs; for another width per Plan D4, change `source_size` in `storyboard.json`).
2. Write each step as a small JS file (helpers from `scripts/explainer_capture_lib.js`) and run `... run STEP.js --jobs <same folder> --shot <screenshots>\NN_name.png`. Walk through every screen in sequence this way, saving numbered PNGs (e.g., `01_summary.png`, `02_customers.png`, ..., `07_close_action_modal.png`, `08_opportunity_detail.png`). Finish with `... stop --jobs <same folder>`, which puts the tab back to normal size.
3. Have each step return `window.__x.rect(...)` (already in screenshot pixels) for key buttons/cards when positioning highlight boxes and tap targets.
4. If an action opens a confirmation modal (such as tapping `DONE` on an overdue next action), capture the modal and press `CANCEL` afterwards so demo state isn't mutated during capture.

### Step 4 — Generate Per-Scene Voiceover Clips (`edge-tts`)
Generate one `.mp3` per scene (rather than one long audio track) so each scene holds cleanly until its narration ends with zero audio-visual drift:
- **Voice:** `en-IN-NeerjaExpressiveNeural`
- **Rate:** `+12%` (lively, clear onboarding pace)
- **Fallback (if `edge-tts` is unavailable):** Windows local speech voices or Azure Speech Service (Plan D9).

### Step 5 — Render & Assemble the MP4 (`Pillow` + `OpenCV` + `FFmpeg`)
For each scene in `SCENES`:
1. Measure audio duration with `ffprobe` and set `scene_duration = audio_duration + pad_after` (`0.18s–0.30s` between app steps, `~0.55s` on closing card).
2. Render `30 fps` frames at `780×1688` (even dimensions required by `yuv420p`):
   - **Blue slides (`intro`, `why`, `outcome`):** Royal blue (`#1665D8`) background, `Segoe UI` typography, numbered circles on the closing checklist, and subtle bottom progress bar.
   - **App slides:** Slate backdrop (`#EFF4FB`), scaled screenshot inside a rounded phone frame (`PHONE_X`, `PHONE_Y`, `SCALE`), white bottom explanation card (`FOOTER_Y = 1388`), timed RGBA orange callout boxes (`#EA580C`), and ease-out tap glide + pulse ripple at the end of the scene.
3. Mux each scene's `_raw.mp4` with its `.mp3` (`apad=whole_dur=...`, `libx264`, `yuv420p`, `crf 20`, `aac 192k`, `44100 Hz`).
4. Concatenate all scene `.mp4` files with `ffmpeg -f concat -safe 0 -c copy -movflags +faststart`.
5. For fast wording or highlight tweaks, pass `--only <scene_id> ...` to reuse unchanged scene `.mp4` files and stream-copy the final output in seconds.

### Step 6 — Verify the Rendered Video End-to-End
Inspect the final `.mp4` directly (watch frames and listen to audio) to verify:
1. **Pronunciation & pacing:** No hyphen/abbreviation glitches (like `"follow U-P-S"`), smooth transitions, and total runtime matches the intro card claim (~2 minutes).
2. **Highlight accuracy:** Every orange box frames the exact badge, field, or button referenced by the narration at that moment.
3. **Tap continuity:** Every tap animation lands on the control that opens the very next screen (including modals).
4. **Clean data check:** No leftover `TRIAL`, `E2E`, or placeholder strings on any frame.
