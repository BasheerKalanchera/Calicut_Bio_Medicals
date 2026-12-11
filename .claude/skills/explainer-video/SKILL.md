---
name: explainer-video
description: Produce a ~2-minute Cabio Sales OS onboarding explainer MP4 from a User Manual section and live Dev screens using scripts/build_explainer_video.py. Load when Basheer asks to create, remake, or update an explainer video from docs/Explainer-Videos-Implementation-Plan.md.
---

# Explainer Video Production

Produce mobile-first onboarding MP4s for Cabio Sales OS following:
- Roadmap, build order, demo-data rules and folders: `docs/Explainer-Videos-Implementation-Plan.md` (D1–D16).
- Full step-by-step production details, prerequisites, and TTS quirks: `docs/Explainer-Video-Production-Workflow.md`.
- Reference storyboard: `docs/explainer-storyboards/01-my-work-rep/storyboard.json`.

## 1. Check prerequisites and demo state
1. Confirm `docs/Explainer-Video-Production-Workflow.md` prerequisites are ready (`ffmpeg`/`ffprobe`, global Python `Pillow`, `opencv-python`, `edge-tts`, and Chrome remote debugging at `127.0.0.1:9222`).
2. Confirm the local frontend (`localhost`) and Dev backend are running with the clean demo account/customer specified in `docs/Explainer-Videos-Implementation-Plan.md` (D3, D10–D12, D15). Basheer signs in himself for each capture (D12).
3. **Show the Dev records first.** Before any capture step that saves on Dev, list every record it will create or change (name and fields) and wait for Basheer's yes (D3). Activities can't be deleted, so they stay on Dev for good.
4. **UAT only.** The video shows what the team has on UAT (User Manual plan D20). Before capturing, check what changed in the video's screens since the last UAT move (`docs/Deployment-Topology.md`, git log of the screen files); if Dev shows something UAT doesn't, tell Basheer and agree how to capture around it.

## 2. Draft `storyboard.json` from the manual and screen code
1. Read the matching Part A section of `docs/UAT-User-Manual.md` (the script follows its steps in the same order, D14; Why and Outcome cards per User Manual plan D19) and the target React screen(s) in `sales-os-app/src/screens/` so every button label, tab, and business rule matches the live UI. Say "Opportunity", never "deal"; made-up examples use SonoScape.
2. Create `docs/explainer-storyboards/<slug>/storyboard.json` following the `01-my-work-rep/storyboard.json` schema:
   - `intro` (`Cabio Sales OS` + title + `For <Role> · about 2 minutes`)
   - `why` (`THE IDEA` + 1 hook + 3 bullets)
   - Numbered `app` scenes (1 scene per screen/modal state, concise action-focused `body`, and `timed_boxes` / `tap` placeholders)
   - `outcome` (`YOUR DAILY HABIT` + numbered checklist + closing takeaway)
3. Write TTS-safe `voiceover` lines per `docs/Explainer-Video-Production-Workflow.md` (write `follow ups` with no hyphen, spell out symbols naturally, target ~250–300 words total at `+12%` rate).
4. Review the draft script with Basheer before capturing if it is a new video.

## 3. Capture mobile screenshots and measure coordinates
1. **One "Allow" click, then no more.** Chrome asks Basheer "Allow remote debugging?" for every new connection, so never connect per screenshot (Basheer, 7 Dec: approving each one was "painful"). Use `scripts/explainer_capture.py`, with `--jobs <scratchpad>/capture-jobs` (full path, never the repo):
   - `start` — tell Basheer to watch for Chrome's **Allow** prompt and end the reply; once he says he's ready, run `start` in the background (it waits up to 3 minutes for the click) and wait for `connected`. It makes the `localhost:5173` tab a `390×844` @ `2x` phone (`780×1688` screenshots; change `source_size` in `storyboard.json` if capturing otherwise, Plan D4).
   - Write each step as a small JS file in the scratchpad (helpers in `scripts/explainer_capture_lib.js`: `sleep`, `setVal`, `rect`, `btn`, `pick`), then `run STEP.js --shot <screenshots path> --wait 0.5`. Run all the steps in one go once Basheer has agreed the Dev records (section 1).
   - `stop` at the end — puts the tab back to normal size.
   - If Chrome asks again partway, or a step returns `error`, stop and tell Basheer; don't retry in a loop.
2. Capture each scene's screenshot into `Desktop\Cabio\Explainers\screenshots\<slug>\` (`01_...png`, `02_...png`, etc.) — never into the repo (D16). When demonstrating a modal (such as `Close Next Action`), screenshot the modal and click **Cancel** afterwards so demo state stays clean.
3. Measure `getBoundingClientRect()` (multiplied by `deviceScaleFactor`) for every highlighted region and tap target, and fill in `timed_boxes` (`[x1, y1, x2, y2]` synced to voiceover `start_frac`/`end_frac`) and `tap` (`start_pt`, `end_pt`) in `storyboard.json`.

## 4. Build the MP4
Run the generic builder (`edge-tts` needs network access). Only `storyboard.json` stays in the repo; voice clips, working files and the draft MP4 go to `Desktop\Cabio\Explainers\drafts\<slug>\`. Move a video up to `Desktop\Cabio\Explainers` only once Basheer is happy with it (D16).
```bash
python scripts/build_explainer_video.py docs/explainer-storyboards/<slug>
```
For wording, highlight, or timing tweaks, rebuild only the changed scenes:
```bash
python scripts/build_explainer_video.py docs/explainer-storyboards/<slug> --only <scene_id_1> <scene_id_2>
```

## 5. Check the rendered MP4 before handing over
Watch the generated MP4 end-to-end (frames and audio) and verify:
- Every spoken phrase pronounces cleanly with no TTS artifacts and runtime matches ~2 minutes.
- Every orange `timed_boxes` ring frames the exact metric, field, or button being described (one group at a time).
- Every `tap` pulse lands on the control that opens the next screen.
- Zero leftover QA/E2E test text appears anywhere on screen.
If anything is off, fix `storyboard.json` and re-run with `--only <scene_id>`.

## 6. Lessons learned (Basheer's feedback, videos 4–6, Dec 2026)
- **Rings clear the field name.** A field's small name sits above its box; grow every ring at least 24 px (screenshot pixels) at the top and 12 px at the sides and bottom, so the ring never cuts through it. *(10 Dec)*
- **Time highlights from the voice, not by guesswork.** Take each word's start time from the voice service's word timings and set `start_frac`/`end_frac` from them, so a ring appears when its word is spoken. *(10 Dec)*
- **Pronunciation by spelling.** The voice service takes no pronunciation settings; respell in `voiceover` only (screen text keeps normal spelling): "Lead" stage → "the Leed stage", "lakhs" → "lakh rupees", "follow-ups" → "follow ups". Unsure? Make a short sample with options and let Basheer pick by ear. *(10 Dec)*
- **Show the search step** when a step picks from a long list (products, customers): one screen with a few letters typed and the matching list open, then the filled screen. *(10 Dec)*
- **End on everything that was saved**, not only the main record — e.g. after a new Opportunity, show its Opportunities, Activity and Next Actions tabs. *(10 Dec)*
- **One screen per scene.** When the voice moves to another screen, split the scene at that sentence; keep Basheer's words, only split them. *(10 Dec)*
- **Titles fit one line** on the phone card (about 28 characters); check the frame. *(10 Dec)*
- **Capture trap:** with two pop-ups open, a page-wide button search finds the hidden pop-up's button first; look for the button inside the top pop-up. *(10 Dec)*
- **Wording is Basheer's.** Draft, then let him edit the storyboard; flag a line that doesn't match the app instead of changing it. Cover only the common path (Explainer plan D17). *(10 Dec)*
- **Check what a save needs from the rules, not the manual.** Before planning the Dev records, take each stage's or form's required fields from `docs/Business-Rules.md` and the server's checks (e.g. `backend/app/domains/opportunity/validators.py`); the manual may lag. Video 8's first Save was refused for a missing Lead Source that the manual's table left out. *(11 Dec)*
