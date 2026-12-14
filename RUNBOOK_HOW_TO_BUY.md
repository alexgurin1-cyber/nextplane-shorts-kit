# NextPlane "How to Buy a…" weekly episode — cloud runbook

> **Positioning (Alex, 2026-11-16):** read `brand/POSITIONING.md` before writing any script, title, caption or description. The line is "Know what to offer before you call the seller." Never call the product a history report. The closing line "Don't buy the story, buy the data." is unchanged.

This runbook is for the scheduled task "Weekly how to buy episode", which runs on Mondays. The whole run happens in a Claude cloud session: **no access to Alex's Mac is required or expected.** Do not request folder access or use Claude in Chrome.

## 0. Bootstrap
1. Clone this repository to `~/kit` (attach it first with `add_repo`, owner `alexgurin1-cyber`, repo `nextplane-shorts-kit`, access `push`, if it is not already attached).
2. Write `~/.nextplane.env` (chmod 600) from memory. It needs the same keys as RUNBOOK.md, plus `NEXTPLANE_CAPTURE_EMAIL` and `NEXTPLANE_CAPTURE_PASSWORD` from memory `reference-nextplane-capture-login`. Never commit the file or print keys.
3. Run `source ~/kit/setup.sh htb_<model_slug>`. Install Playwright if it is missing with `npm i -g playwright@1.56.0`, but do not run `playwright install`; the browser is at `/opt/pw-browsers/chromium`.

## 1. Pick the slot, the class and the model
- Read `how_to_buy/SERIES_LOG.md`. The target slot is the first Wednesday on or after today that has no shipped episode, at 16:00:00Z.
- The class alternates from the last shipped episode, so a piston single is followed by high-performance and vice versa. Take the next unused model of that class from the rotation.
- Read memory: `feedback-video-quality-bar`, `feedback-no-source-sites`, `feedback-real-visuals-only`, `project-buyer-questions-series`, `project-report-data-integrity`, and `areas/video-shorts-pipeline`.

## 2. Pick ONE real aircraft for sale (Supabase `uiprgookspqnvyumkyse`)
The aircraft must meet all of these:
- active in the latest scrape;
- a published asking price, not "call for price";
- a valid N-number;
- enough same-model comparables for the report's valuation and comps sections to populate.

Prefer an aircraft with something to teach, such as a price cut, several owners, an AD item or a damage record.

Check the ask against the raw listing row. Exclude share or partnership ads and price-jitter rows.

For the high-performance class, the jet and turboprop price guardrail still applies to fleet medians. Verify the hero's individual ask on the listing row, and quote only that.

## 3. Capture the live report
- **Report access (updated 2026-11-10).** Scheduled runs cannot write to the database: the per-tail `purchased_reports` grant insert has been refused by the run's permission check every time (Ep8 on 2026-11-02, Ep9 on 2026-11-09). Do not try to create grants or change profiles from the run. Instead:
  - First just run the capture. The capture account (`capture@nextplane.us`, role `user`, never admin) is meant to have standing access through `profiles.subscription_status = 'active'`, which `report_entitled()` honours for every tail. Alex sets this once by hand.
  - If the capture still exits 3, check `select subscription_status from profiles where id = '<capture user id>'` and whether a grant exists for the tail. Then stop production as below and email Alex the exact SQL for him to run (the standing-access update, plus a one-off `purchased_reports` grant for the tail with `amount_cents=0`, `expires_at = now()+30 days`, `email_sent_at = now()`, `report_data = {"internal":"How to Buy episode capture grant (no charge)"}`). The user id is in memory `reference-nextplane-capture-login`. Never change `enforce_admin_role`.
  - Note: the AD/maintenance section's `report_maintenance_program__unlocked` checks `has_purchased_report()`, which honours purchases and admins but not subscriptions. If that one section stays locked under standing access, ask Alex for a one-off grant for the tail as well.
- Run `python3 $KIT/lib/report_capture.py <N-number> $WORK/report`. It signs in, captures one 1600×900 PNG per section, and writes `sections.json` with the text of each section.
- **Exit code 3 means the report is still locked.** Stop production, then:
  - build the data pack and script;
  - commit them under `how_to_buy/ep<N>_<slug>/`;
  - email Alex that the capture login needs attention.

  Never ship an episode without the real report on screen.
- **Lookup frames (2026-12-14):** the home-page N-number field is now `#home-field-single` (the old `#hero-nnumber` no longer exists). See `how_to_buy/ep14_matrix/src/capture_lookup14.py`.
- Mask any private individual's name, for example with a PIL blur box over the owner or seller name when the seller is a person.

## 4. Accuracy cross-check before any section goes on screen
Compare `sections.json` against Supabase:
- price history against `aircraft_price_history`;
- the seller against `seller_name`;
- comps against a per-model IQR gate, flagging share-priced comps;
- flight activity: re-capture once and compare, because it has been nondeterministic.

Known Episode 1 bugs: the price history can show "no price changes"; the seller can be the wrong one; comps can include $65K–$85K share ads.

A section that is wrong is either omitted or replaced by a panel-built card with the correct figure. Every discrepancy goes into `REPORT_ISSUES.md`.

## 5. Script
The script runs 7–9 minutes, about 1,100–1,300 VO words, with numbers written as words and never "...".

| Beat | Content |
|---|---|
| Cold open | The one number from the report a buyer would not expect. |
| Step 1: Where this aircraft sits | Model generations and eras, the price ladder, and where the hero sits on it. |
| Step 2: Section-by-section walkthrough | Ask vs NextPlane estimated value and range, and the verdict. Valuation and comps. Hours vs market. Price history. Ownership and registration: liens, tenure, school or charter use. Flight activity. ADs and maintenance items. Damage or accident records. Cost of ownership and cost per mile. Depreciation. Who is selling (a dealer's business name only if the section is accurate). |
| Step 3: The offer | Grounded in the report plus the panel's cut share, cut size and ≤30-day / >90-day sell shares for the model. Never quote a mean days-on-market. |
| Verdict | Who this aircraft is right for. |
| Close | CTA verbatim: "Before you call the broker, check the data at NextPlane dot U S." |

Pronunciation and data sources (Alex, 2026-10-19 — applies to every episode):
- Write model acronyms as one word in the VO text ("TBM", "TBMs", "FAA") so Tyler says them fluidly. Never write them as spaced letters ("T B M"). The locked CTA "NextPlane dot U S" stays as is.
- Never say or show where NextPlane's data comes from. Say "NextPlane's flight data", "ownership records", "accident record", "maintenance data" or "reported service problems". Do not name ADS-B, the FAA registry or document index, the NTSB or Service Difficulty Reports, and do not explain how the data is collected. On report frames, relabel or blur source labels and fine print (for example "USE TYPE · ADS-B", "FAA DOCUMENT INDEX", "Derived from the FAA…", "NTSB", "SDR"). Regulatory facts (an FAA airworthiness directive, the type certificate) are fine to state.

Tone is transparency, not judgment. Never mock the seller or the aircraft. Every number must trace to a query or to `sections.json`.

## 6. Production (16:9, 1920×1080@30)
- **Slides:** report PNGs, gently zoom-panned, with cyan callout boxes on the figures being discussed. Brand slides in navy/cyan use the kit fonts.
- **Photos:** aircraft identity comes from the listing's photos as they appear inside the report UI, or from `lib/photos.py` (CC0/PD/CC-BY). No AI-generated aircraft or backgrounds.
- **VO and music:** VO with `templates/analyst/gen_vo.py`, using Tyler Cash, `eleven_turbo_v2_5`, 0.62 / 0.85 / 0.25 / speaker boost and word timestamps. Burned phrase captions. Music with `gen_music.py` (for a bed over 5 minutes, generate 2–3 segments and crossfade them), sidechain-ducked, with final loudness -14±1 LUFS.
- **End card:** the locked series end card from `endcard.draw_endcard`, scaled to 16:9.
- **Workspace:** keep it resumable, with separate script, VO, slides, render and assemble steps. Run ffprobe on every segment.

## 7. QA
- Run `python3 $KIT/qa/check_render.py <mp4> --max-duration=600`. Duration and aspect warnings are acceptable for long-form; loudness and stream checks must pass.
- Look at 8–10 spot frames covering every report beat. Every on-screen number must match the data pack, the captions must be in sync, and the end card must be present.

## 8. Deliver
1. Write `POST_COPY.md`:
   - title "How to Buy a <Model>";
   - a description that explains why it matters and what the viewer learns, without restating the narration. LINK RULE (Alex, 2026-10-26, every post on every channel): line 1 is the plain-language takeaway, line 2 is the tracked link `https://nextplane.us/aircraft-report?utm_source=youtube&utm_medium=social`, then the body, then the link again, then #nextplane #buythedata #aviation #aircraftforsale #generalaviation. `lib/yt.py upload` inserts the link through `lib/np_link.py` if it is missing; never publish without it, and state the URL in the summary email;
   - YouTube chapters taken from the beat timestamps.
2. Write `$WORK/meta.json` with `{"title","description","publishAt":"<Wed>T16:00:00Z"}`. Then run:
   - `python3 $KIT/lib/yt.py upload <mp4> $WORK/meta.json $WORK/yt_result.json` (private, with publishAt);
   - `python3 $KIT/lib/yt.py playlist-add <id> "How to Buy a…"`;
   - `python3 $KIT/lib/yt.py thumbnail <id> <strongest report frame, 1280x720 jpg>`.
3. Commit the following to this repository under `how_to_buy/ep<N>_<slug>/`: `DATA_PACK.md`, `SCRIPT.md`, `POST_COPY.md`, `REPORT_ISSUES.md`, `FOOTAGE_CREDITS.md`, `yt_result.json` and the source scripts. Never commit the MP4 or report PNGs.
4. Update the row in `how_to_buy/SERIES_LOG.md`, then commit and push to `main`. Fetch and rebase first, because the weekday Shorts task pushes to the same repository.
5. Upload the same text files to the Google Drive folder "NextPlane Shorts" (id `1wZYvI2CODvCZpSCLSGsy-fe9QXYw5A71`). Do not upload the MP4.
6. Email Alex (alex.gurin1@gmail.com) in a concise, professional tone. The subject is "How to Buy a <Model> — ready for review". The body gives:
   - the aircraft, tail and ask;
   - NextPlane's value verdict;
   - the three most useful findings;
   - the YouTube Studio link and the publish time;
   - the report issues found.
7. Update memory with a `project-how-to-buy-ep<N>-<slug>` file.

## Rules
- Do not run scrapers in the sandbox.
- If a run fails midway, still commit what exists and email Alex what failed and where the run stopped.
