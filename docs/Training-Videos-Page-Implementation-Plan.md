# Training Videos Page — Implementation Plan

**Status:** Approved by Basheer, 2026-12-25. Step 1 (Dev trial) built, `8a1cae1`: access rule (0075) on Dev, two videos uploaded, played on an Android phone (Basheer, 26 Dec); Supabase allowed the rule and the browser fetch. iPhone not yet tried (E2E, step 5). Reviewed up to `8a1cae1`. Step 2 built: video list, and 0076 applied to Dev (26 Dec). Step 3 done: the other four videos uploaded to Dev (26 Dec). Reviewed up to `98ba3ad`. Step 4 built (`6a37745`): page, menu entry, trial page removed; its review fixes follow it (`8f1192a`, `39728fb`). Reviewed up to `8f1192a`. The D17 UAT move also takes 0077 (`docs/Direct-Login-Function-Rights-Implementation-Plan.md`). Last fix `d31f009`, reviewed, no findings. E2E on Dev, 26 Dec: 20 of 21 steps pass; step 15 (iPhone) pending, to be tried on UAT before the team is told. On UAT since 27 Dec (`docs/UAT-Promotion-2026-12-27-Plan.md`), iPhone check pending; the team was told first. D18 built `cc15fab`; video uploaded to UAT and UAT moved to `cc15fab` 27 Dec; played on UAT (Basheer).
**Plan review:** 2026-12-25, architect-reviewer: 5 findings, all checked and corrected here (UAT timing, leaving the page mid-video, the training plan's opposite rule, names shown, lengths), plus its 2 minor points. Second run the same day on the changed playback design (D13, D16): 5 findings, all corrected here (table rights, build order, UAT rehearsal, restores, records), plus 1 minor point.
**Traceability rows:** no new row; adds to 17.5 (Training & enablement), already Done through product links.
**Design / discussion:** chat with Basheer, 25 Dec 2026 (Plan & Chore 2); the videos themselves: `docs/Explainer-Videos-Implementation-Plan.md`.

## Decisions

- D1. A "Training Videos" page, opened from the sidebar menu — Basheer, 2026-12-25
- D2. The videos play inside the app from the app's own private storage (Supabase), not Google Drive: no Google player, no cookie message. Replaces the Explainer plan's D2. Google Drive stays Basheer's private master copy — Basheer, 2026-12-25
- D3. What a person sees depends on their login: Sales Staff see Sales Staff videos; managers' videos are for managers; the General Manager's videos are for the General Manager — Basheer, 2026-12-25
- D4. Managers (Area Manager, SBU Manager) also see the Sales Staff videos — Basheer, 2026-12-25
- D5. New videos are uploaded by Claude on Basheer's yes; no upload screen — Basheer, 2026-12-25
- D6. Nothing is shared with the team until the page is built; the Drive folder stays private — Basheer, 2026-12-25
- D7. Admin logins (Basheer, Latheef Bhai) see every video on the page. This matters once the General Manager's two (14, 15c) are added; until then nothing on the page is for the General Manager only — Basheer, 2026-12-25
- D8. The page opens with only the six videos shown at the Bangalore and Kozhikode trainings: 1, 2, 14b, 15, 16 and 16b. The others are added after the team has used these six and Basheer is comfortable with how it works — Basheer, 2026-12-25
- D9. The six go in as they are now, though the Explainer plan's D21 calls them trial runs until Phase 1 settles; they are replaced as they are refreshed — Basheer, 2026-12-25
- D10. One line on the page: "Names and figures in these videos are examples only." All six show colleagues' names, and all but 14b show real-looking customer names (list in Figures and sources). Later remakes use Demo names only — Basheer, 2026-12-25
- D11. The Marketing User login doesn't get the page: no video covers their work — Basheer, 2026-12-25. Changes with `docs/How-Do-I-Page-Implementation-Plan.md` (approved 2026-12-31, built on Dev 2027-01): they get the renamed page, without its Videos tab (its D5)
- D12. The menu entry is the last item under Sales Execution, for every role that gets the page — Basheer, 2026-12-25. Changes with `docs/How-Do-I-Page-Implementation-Plan.md` (built on Dev 2027-01): the entry becomes "How do I…?", and this page becomes its Videos tab (its D1)
- D13. Each video is stored once (per environment) and fetched straight from Supabase with the person's own login; Supabase checks their role before sending it. The app makes no shareable link, and the videos don't pass through Render. Replaces the first draft's one-hour link, which anyone could have used while it lasted — Basheer, 2026-12-25
- D16. This way of fetching is tried on Dev first, before the page is built. If it doesn't work, the build stops and comes back to Basheer — Basheer, 2026-12-25
- D14. The app doesn't record who watched what in this version — Basheer, 2026-12-25
- D15. This page goes to UAT as soon as its E2E passes, as a second exception to "UAT moves wait for adoption" (`docs/Deployment-Topology.md`), because it helps the team use what they already have. Later title additions may go the same way — Basheer, 2026-12-25
- D17. The same UAT move also removes the rights that direct Supabase logins hold on UAT's tables, and stops new tables from getting them, to match Dev; done before the videos are uploaded — Basheer, 2026-12-25
- D18. "Plan your quarter for Managers" (video 15b) is added ahead of the others held back by D8, and goes to UAT under D15. The quarter videos are titled "... for Sales Staff" and "... for Managers", with a capital "M" everywhere — Basheer, 2026-12-27

## Figures and sources

- The six videos: 29,607,089 bytes (about 30 MB), largest 5,430,652 bytes (video 1) — counted in `Desktop\Cabio\Explainers\For Training`, 25 Dec 2026. All 15 finished videos: about 73 MB
- Video lengths in section 1 — `ffprobe` on the same files, 25 Dec 2026, rounded to the second
- Storage 0.01 of 1 GB, egress 0.22 of 5 GB, Dev and UAT combined — Supabase usage page, Basheer, 25 Dec 2026
- Free plan limits (1 GB storage, 50 MB a file, 5 GB egress a month, all per organisation) — supabase.com pricing and docs pages, read 25 Dec 2026
- About 1,000 full views a month in 5 GB — estimate: 5 GB divided by the average video, about 4.9 MB
- Colleagues' names in videos 14 to 16b — Explainer plan D25. In videos 1 and 2 — frames checked 25 Dec 2026, one every 12 seconds: Vivek's login in 1, Arun Adarsh's in 2, where the voice also names Vivek
- Customer names — same check, plus the scripts: "aster medicity", "Aster DM" and "Dr Ajmal" in video 1; "KIMS Hospital Trivandrum" in 1, 2, 15, 16 and 16b. Not checked frame by frame: the other videos
- Nothing else waits for UAT: no commit under `backend` or `sales-os-app` on `main` since the UAT version 676c2b0 — git, 25 Dec 2026
- Videos 4 to 8 (for later) match their latest scripts — each MP4 was built 1 to 2 minutes after its storyboard was last saved (file times, 19 Dec 2026)
- Render free plan: 5 GB sent out a month for the whole account, services stopped for the rest of the month if exceeded with no card on file — render.com pricing, free and outbound-bandwidth pages, read 25 Dec 2026. The app's current use of it isn't known; Basheer asked to check
- Direct Supabase logins (`anon`, `authenticated`) have no read or change right on any of Dev's 44 public tables, `user_profile` and `role` included; no storage policies exist; the only bucket, `documents`, is private — read-only Dev query, 25 Dec 2026
- 26 Dec: before 0076 they also held TRUNCATE, REFERENCES, TRIGGER and MAINTAIN on Dev's tables; after it, none (read-only query)
- On UAT the same logins can read and change all 44 tables, and 19 of them have no row-level security, `user_profile` and `role` included — read-only UAT query, 25 Dec 2026. UAT's Data API is off, so this can't be used through it now — Basheer, Supabase dashboard, 25 Dec 2026
- 4 MB upload limit in the app — `backend/app/domains/document/service.py:15`

## 1. In plain terms

The sidebar gets a new entry, **Training Videos**. It opens a page listing the training videos under three headings. Tapping a title loads the video; a second tap on Play starts it full screen, in the phone's or computer's normal player. Leaving the page stops the video. There is no Google sign-in and no cookie message.

What each person sees depends on their login. The server makes this check, both when it sends the list, and Supabase checks again when a video is played, so a Sales Staff login can't open a manager's video even with its address.

| Heading | Video | Length | Who sees it |
|---|---|---|---|
| Targets and planning | 14b Your target for the quarter | 2:11 | Everyone |
| | 15 Plan your quarter for Sales Staff | 2:18 | Everyone |
| | 15b Plan your quarter for Managers (D18) | — | Managers |
| My Work | 1 My Work for Sales Staff | 2:24 | Everyone |
| | 2 My Work for Managers | 2:27 | Managers |
| Quarter review | 16b Review your quarter for Sales Staff | 2:05 | Everyone |
| | 16 Review your quarter for Managers | 2:28 | Managers |

"Everyone" means Sales Staff, managers, the General Manager and Admin. "Managers" means Area Managers, SBU Managers, the General Manager and Admin. So Sales Staff see 4 videos and everyone else on the page sees 7.

**Later:** the other eight finished videos (4 to 9, 14, 15c), then 3 and 10 once approved. 14 and 15c will be for the General Manager and Admin only.

**How private it is.** Each video is one file in private storage; everyone allowed to see it plays that same file. Opening its web address without a login is refused, and a login whose role isn't allowed is refused too. The app makes no link that could be passed on. What can't be prevented: recording the screen, sharing a password, or a technical person saving a video they are allowed to see (or making a link to it with their own login).

**Changing videos.** Replacing a video with a better version needs only an upload; the page doesn't list lengths (the player shows them), so nothing goes out of date. Adding a new title also needs a small app update, because the list of titles is part of the app.

**Loading.** The whole video (about 5 MB) is fetched before it plays, so a tap first shows "Loading video…": by calculation about 4 seconds at 10 Mbps and 20 seconds at 2 Mbps. After that it plays without stopping, even if the signal drops.

**Space and cost.** Dev and UAT each need their own copy, about 59 MB together out of the shared 1 GB. No cost is expected. The figure to watch is data sent out: about 1,000 full views a month fit in the free limit, shared with the app's own use.

### On a phone

One column. Each video is a full-width block: title and a small "Managers" label where it applies. Tapping it covers the screen with the player, with the title and a Close button. Once the video has loaded, a large Play button starts it in full screen (two taps; Basheer, 2026-12-26). On a computer the list keeps the same blocks in a wider column.

If the video can't load, the page says "This video couldn't be loaded. Check your connection and try again." with a Try again button. Videos need an internet connection.

## 2. Build order

Built by Build & Test. Two small database changes: the rule for who may open which video, and removing direct logins' rights on UAT's tables (D17). No table or record changes. Nothing stops working on Dev at any step.

1. **Trial on Dev (D16):** each change on Basheer's yes.
   - Write the access rule as a migration and apply it to Dev through Alembic, never by hand in the dashboard. Write the bucket-and-upload script and upload one manager's video and one for everyone.
   - Check who can open which: Sales Staff, a manager, the Marketing User, an inactive login and no login.
   - Play a video on a real iPhone and a real Android phone, using a small temporary test page that is removed in step 4.
   - Show Basheer the result before step 2. If accepted: regenerate `Physical-Schema.sql`, checkpoint commit. If not: downgrade the migration, delete the bucket, stop.
2. **Server:** the list of videos with who may see each, and the request for it. Tests for every role. Also the migration that removes direct logins' rights (D17), applied to Dev on Basheer's yes; Dev's logins held no read or change rights, only lesser ones, which this removes too. Checkpoint commit.
3. **Upload** the rest of the six videos to Dev on Basheer's yes (no videos in the repo).
4. **Screen and menu entry.** Checkpoint commit.
5. **Code review, then E2E on Dev:** one Sales Staff, one Area Manager, the General Manager, an Admin and the Marketing User login (no page, menu unchanged), at desktop and phone width, plus a real Android phone and a real iPhone (does the Play tap start the video full screen, with sound?). Includes leaving the page while a video plays, and trying a manager's video with a Sales Staff login. The test plan is written after this plan is approved.
6. **UAT (D15):** the move needs Basheer's own yes, and so does the video upload. In this order: UAT backup; read-only look at UAT's setting for new tables; both migrations; check that direct logins have no rights on any table, that new tables won't get them, and that the rule exists; code; upload the six videos; one allowed and one refused login. Only then is the team told. By git on 25 Dec this page would be the only feature in the move.

## 3. What could be affected

- (a) Screens that request it directly: only the new page.
- (b) Reports or links that open it: none; only the menu entry.
- (c) Shared parts it touches:
  - **The sidebar menu** (`getNavSections`, `DemoApp.tsx`): check the other entries still open, for Sales Staff and Admin, and that the Marketing User menu is unchanged.
  - **Supabase file storage**, also used by Opportunity documents: the new rule covers only the `training-videos` folder. Check that upload, open and delete of an Opportunity document still work, and that a login still can't read the `documents` folder directly.

## 4. Not in this plan (with reasons)

- The other finished videos: D8; added after the first six have been used.
- An upload screen: D5; revisit if videos change often.
- "Watch the video" links in the "?" help and inside forms: My Work and Target & Coverage Planning have no "?" help today; the parked Backlog entry "In-app guidance hints and 'Watch the video' pop-up" stays parked.
- Who watched what: D14.
- Watching offline: the files would fill phones, and copies would stay on them.
- Other languages: Explainer plan, section 4.

## 5. Business rules and records to update

On approval, in the same commit:
- `docs/Business-Rules.md`: a new rule for who sees which training video (D3, D4, D7, D11).
- `docs/Explainer-Videos-Implementation-Plan.md`: D2 replaced by this plan's D2; section 4's "Showing the videos inside the app" points here; D21 noted (D9).
- `docs/Team-Training-December-Implementation-Plan.md`: D9 and build step 5 say each video is sent to the team as it is finished; replaced by this plan's D2 and D6.
- `docs/Deployment-Topology.md`: the second exception (D15); after any restore, re-run the access rule, recreate the bucket and re-upload the videos; and that the Dev trial (D16) stands in for the throwaway project that file asks for when a risky change touches access rules.
- `docs/ADR.md`: short amendments to ADR-009 and ADR-025, limited to the `training-videos` bucket: its rule reads the Supabase login directly and its files have no database record. Opportunity documents stay on server-made links.
- `docs/Backlog.md`: the parked guidance entry's mention of the Drive player points here.

After the build: User Manual, a short "Training Videos" section.

## 6. Technical addendum

- **Server:** new domain `backend/app/domains/training/` with `videos.py` (key, title, heading, audience, storage path), `schemas.py`, `service.py`, `router.py`. Audience to roles: `EVERYONE` = Sales Staff, Area Manager, SBU Manager, General Manager, Admin; `MANAGERS` = the same without Sales Staff; `GENERAL_MANAGER` = General Manager, Admin, added with videos 14 and 15c, not before. An unknown role gets nothing.
- **Endpoint:** `GET /api/v1/training-videos`: only the caller's videos, each with its storage path. Router registered with `closed` in `main.py`, which refuses Marketing Users (`tests/test_marketing_user_server_check.py` covers it).
- **Storage:** a separate private bucket, `training-videos`, so videos never mix with Opportunity documents. One folder per audience: `everyone/`, `managers/`, `general-manager/` (empty until 14 and 15c), so adding a video needs no database change. ADR-025's database record per stored file is for documents users upload; these fixed app files have none. `storage.py` is not touched.
- **Access rule (migration):** a `FOR SELECT TO authenticated` policy on `storage.objects`, limited to `bucket_id = 'training-videos'`, calling a `SECURITY DEFINER` function with a fixed `search_path`. The function takes only the file path, never a user id; matches `auth.uid()` to `user_profile.id`; requires `is_active`; and returns true only for listed folder and role pairs, so an unknown folder or role is refused. `EXECUTE` is revoked from `PUBLIC` and `anon` and granted to `authenticated`. No insert, update or delete policy. The function is needed because direct logins can't read `user_profile` and `role` (true on Dev; true on UAT once D17 is applied).
- **Removing direct rights (D17, own migration):** revoke all on tables and sequences in `public` from `anon` and `authenticated`, and remove the matching default privileges. Skip where those roles are missing (`postgres:17` rehearsal copy). Read `pg_default_acl` first: default privileges belong to the role that creates the table, so they must be removed for the role that runs our migrations; any held by a role we can't change go to Basheer. Leave `cabio_app`, `service_role` and rights held by `PUBLIC` alone: the app uses them. Don't turn row-level security on instead: that locked the app out in Aug 2026 (Progress-Archive-2026-08). Afterwards check on UAT: sign in, open and save a record, open an Opportunity document. Downgrade does nothing, so an undo can't reopen the tables.
- **Where Supabase's parts are missing:** the UAT rehearsal runs on a plain `postgres:17` copy. The migration skips the function and the policy together when the `storage` or `auth` schema or the `authenticated` role is missing, and prints that it skipped. The rehearsal therefore doesn't test this rule; the Dev trial does.
- **After a restore:** backups cover only the `public` schema and restores drop permissions, so the policy, the function's rights, the bucket and the videos don't come back (nobody can open a video until they do; nothing leaks). Function, rights and policy are kept in one re-runnable SQL block for this. The policy doesn't appear in `Physical-Schema.sql`.
- **To confirm in the trial:** that the migration's login may create policies on `storage.objects`, and that the browser may fetch from Supabase Storage from the app's address.
- **Upload script:** `scripts/upload_training_videos.py --env dev|uat [--only <key>]`: dry run by default, `--apply` to upload; creates the private bucket if missing, refuses if it exists and is public; overwrites the same path; short cache time so a replaced video shows soon after. It uses `SUPABASE_SERVICE_ROLE_KEY` from the matching env file and reads `videos.py`, so titles and files can't drift. The 4 MB limit in the app's upload is not touched.
- **Frontend:** `TrainingVideosScreen.tsx`, `services/trainingVideos.ts`, regenerated `types/api.ts`, entry in `getNavSections`. MUI only. The screen is mounted only while open (`view === "trainingVideos" && …`, as Customer 360 is in `DemoApp.tsx`), not kept hidden like the list screens: leaving it stops playback, and nothing is requested before it is opened. On tapping a title, a full-screen MUI `Dialog` opens and `supabase.storage.from("training-videos").download(path)` runs with the signed-in session; `URL.createObjectURL` becomes the `src` of `<video playsInline controlsList="nodownload">`, with the context menu blocked, and is revoked on close. Keep the fetched video for the visit, so replaying doesn't send it again. A large Play button shows once the file has downloaded; that tap starts playback and full screen (`requestFullscreen`, or `webkitEnterFullscreen` on iPhone), and the player's controls appear.
- **Tests:** the list for each of the six roles plus an unknown role; each video's audience matches its folder. The access rule is checked on Dev for every role, an inactive user and no login, reading only.
