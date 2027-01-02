# NextPlane 15-Second Vertical (TikTok + Instagram Reels) — daily cloud runbook

> **Positioning (Alex, 2026-11-16):** read `brand/POSITIONING.md` before writing any script, title, caption or description. The line is "Know what to offer before you call the seller." Never call the product a history report. The closing line "Don't buy the story, buy the data." is unchanged.

Procedure for the "Daily NextPlane 15-second Short" scheduled task. Runs entirely in a Claude cloud session; never request access to Alex's computer or use Claude in Chrome. The library backfill top-up is STOPPED (Alex, 2026-11-15; see §5).

Approved format (Alex, 2026-10-09): `templates/shorts15/PILOTS.md` (spec + the three pilots: SR20 price jump, A36 same-price twins, Malibu Mirage "what the ad left out"). Code: `templates/shorts15/` (`gen_vo.py`, `gen_music.py`, `render15.py`, `mux15.py`). Market-number clips (added 2026-11-03): `campaign/numbers/` + `scene_num()`, pilot `num_dmg_single`.

## 0. Bootstrap
1. Clone the kit to `~/kit` (attach with `add_repo` owner `alexgurin1-cyber`, repo `nextplane-shorts-kit`, access `push` if needed).
2. Write `~/.nextplane.env` (chmod 600) from memory — never print or commit:
   - `ELEVENLABS_API_KEY` ← `reference-elevenlabs-key`
   - `BUFFER_API_KEY`, `NP_SOCIAL_SECRET` ← `reference-buffer-api`
3. `set -a; . ~/.nextplane.env; set +a; export KIT=~/kit WORK=/tmp/s15_<slug>; mkdir -p $WORK/photos`.

## 1. Pick today's finding (one finding, one or two tails)
Read memory `feedback-plain-language-videos`, `feedback-no-source-sites`, `feedback-real-visuals-only`, `feedback-shorts-report-first`. Then query Supabase project `uiprgookspqnvyumkyse`:
- `select * from social_shorts15 order by run_date desc limit 30` — never reuse a tail number or the same format two days running.
- **SLOT FIRST, THEN TOPIC (Alex, 2026-11-15 — standing).** Run `python3 $KIT/lib/np_buffer.py freeday` first. It returns the
  POST DAY: the first Pacific day (from tomorrow) whose 9:00 AM Pacific slot (16:00Z PDT / 17:00Z PST; a post due 15:00–18:59Z
  counts as that morning's clip) is free on BOTH TikTok and Instagram. Both channels get the clip on that day at
  `np_buffer.py slot <day>`. The topic lane is the lane of the POST DAY's weekday, not of today. If the POST DAY is more than
  seven days ahead, or a channel already holds 10 scheduled posts (Buffer free plan), produce nothing and send the ACTION NEEDED
  email (§6). Never move, edit or delete posts this run did not create.
  The seven-day limit is checked on the day actually used, after a skipped Saturday: on 2026-12-05 the first free day was
  Sat 12-12 (skipped, not today/tomorrow), so the POST DAY became Sun 12-13, eight days out, and the run stopped with the
  ACTION NEEDED email. The next day's run picks that Sunday up inside the limit. Check with `np_buffer.py freeday <day after the Saturday>`.
- **Topic lanes by weekday of the POST DAY (Alex approved 2026-11-15; changed 2026-11-16 to put product demonstrations first):**

  | POST DAY | Lane | Formats |
  |---|---|---|
  | Mon | REPORT DEMO | §1d — live report on one Cirrus (until 2026-11-30) for sale now |
  | Tue | ONE AIRPLANE, ONE FINDING | always SELLER STRATEGY (§1b), alternating DEALER / OWNER |
  | Wed | BUYER EDUCATION | NUMBER — DAMAGE / TRAINING / SELLER OWNERSHIP / PRICED HIGHER (§4c) or NUMBER — LIQUIDITY (§1c), LIQUIDITY every other Wednesday |
  | Thu | REPORT DEMO | §1d; WHAT THE AD LEFT OUT, SAME PRICE TWINS or PRICE HISTORY may be the demo's angle, but the report must be on screen |
  | Fri | REPORT DEMO | §1d |
  | Sat | DIRECTOR ON CAMERA | produced separately in Google Vids — skip to the next free day, unless Saturday is today/tomorrow and empty (then ONE DOLLAR FIGURE) |
  | Sun | ONE DOLLAR FIGURE | §4c number template with a dollar figure (`dollar=True` in `NUM`), pilot `num_dol_c182cut` |

  COST OF OWNING is no longer in the rotation (fallback only). Fallback order: REPORT DEMO → ONE DOLLAR FIGURE → BUYER EDUCATION → COST OF OWNING.
  Evening STAND CONVERSATION clips (Tue/Thu 22:00Z) are produced separately and do not occupy the morning slot.
  If a lane has no candidate that verifies, use the next lane in the list and record `fallback=` in notes.
- **Target segment (Alex, 2026-11-03):** single-engine pistons only (Cirrus SR20/SR22/SR22T; Cessna 172/182, 150/152, 177, 206,
  210; Bonanza A36/G36/F33A/V35; Piper PA-46 piston, PA-28, PA-32; Mooney M20; Diamond DA40/DA20). Never twins, turboprops
  (incl. M500/M600/M700, TBM, PC-12, Caravan), jets or helicopters, not even in a comparison or count. No family leads more than
  two clips in a week (count the 22:00Z stand clips too); favour Cirrus, Cessna 182/172, Bonanza, PA-46.
- **ONE DOLLAR FIGURE:** one verified dollar amount about one popular model (typical price cut in dollars, depreciation per day,
  top vs bottom ask for the same model and year). Exact figure on screen, plain dollars in the VO, basis on screen in a few words
  ("ASKING PRICES · US · <date>"); asking prices are never called sale prices. Kinds so far: typical cut (`num_dol_c182cut`, `num_dol_pa46cut`;
  `dollar=True`) and same model + same year, lowest vs highest ask (`num_dol_g36gap`, `range=[asks]` + `axis=` in `NUM`: price
  axis with one dot per airplane, bracket, the gap); check FAA year/serial and every ad of each tail before using a range
  (second edition `num_dol_c182qgap`, 1978 182Q, 8 dots: end labels now sit above the tallest dot stack; filter one variant, e.g. `^182Q`, not `^182`, which mixes in the 182RG).
  Third edition `num_dol_c172mgap` (2026-12-06, 1974 172M, six, $100,000 apart): also drop ads whose text says "under contract",
  "SOLD" or "AUCTION", and any end point whose N-number is registered to a different airplane (FAA year/serial mismatch). With a
  ~4.8 s model-year opening, keep b2 to about 12 words ("Six for sale, one hundred thousand dollars apart. See what's behind yours.").
  Typical-cut third edition `num_dol_a36cut` (2026-11-27, A36 Bonanza, 38 of 77, $25,000; word anchors as c182cut). If
  Fourth typical-cut edition `num_dol_sr22tcut` (2026-12-11 run for Sat 12-12, Director slot empty and tomorrow): Cirrus SR22
  Turbo, 80 of 200, $30,000; also drop ads with "SOLD" text, placeholder asks far below the model's range and managed-ownership /
  program ads from the denominator. Word anchors: b1 (0,5)/(6,10), b2 (0,6)/(7,12)/(13,17), money_at=10, ask_at=13. If
  Fourth range edition `num_dol_sr22gap` (2026-12-13 run for Sun 12-20; Sat 12-19 skipped): 2005 Cirrus SR22 (non-turbo), 16 for
  sale, $274,100 apart; `ask_at=10`, `money_at=3` ("almost"). With many dots the end labels now clear only their local stacks.
  Scan model years first (count and gap per family/year, n >= 5) and prefer a large count; drop ads with "SOLD!" text.
  Fifth range edition `num_dol_v35gap` (2026-12-20 run for Sun 12-27; Sat 12-26 skipped): 1966 Beechcraft V35 Bonanza, 8 for
  sale, $170,000 apart, 13.7 s. Drop tails whose FAA year differs from the ad year even when the serial matches (N9050S, FAA 1965);
  ad model labels can be wrong (a 1966 ad titled "V35B") — trust FAA year + serial. Spares from the scan: 1981 M20J (10, $165,500),
  1975 182P (9, $101,000), 1978 172N (11, $110,000).
  Fifth typical-cut edition `num_dol_c172cut` (2026-12-25 run for Sat 12-26, Director slot empty and tomorrow): Cessna 172
  family, 71 of 181, $15,000 (median 10% of first ask), 14.4 s at SPEED 1.1, word anchors as c182cut. Ad text drops matter on
  172s: 12 of 193 ads read SOLD / UNDER CONTRACT / AUCTION at the start of the text (keep "sold as is", "sold with fresh annual").
  `substring(... from '...(sold|...)...')` returns only the capture group: use `(?:...)` to read the context.
  Sixth range edition `num_dol_a36gap` (2026-12-27 run for Sun 2027-01-03; Sat 01-02 skipped): 1981 A36 Bonanza (A36TC excluded),
  six for sale, $160,100 apart, 14.4 s; b2 "Six for sale, over one hundred sixty thousand dollars apart." (money_at=3, ask_at=10).
  Reject a year whose end point is a heavy conversion with conflicting ads (1976 182P: Kenai/IO-550 top, "Pending Sale" ad). When a
  tail has two live ads, use the ad with the recorded cut history (current ask) and note the stale one. Spare: 1975 182P (6, $99,000).
  `lib/photos.py fetch` hangs (an Openverse 429 "throttled" makes it back off for minutes), call `photos.flickr_page("<query>")` directly, or take the Flickr page → `live.staticflickr.com/..._b.jpg` URL with a browser User-Agent.
  Keep `grid_note` and `subject` short (about 45 / 38 characters) or they run past the panel edge; drop parts planes and
  odd currency-converted first asks (count the cut from the next recorded price).
  Sixth typical-cut edition `num_dol_m20cut` (2027-01-02 run for Sat 01-02, Director slot empty and TODAY — `freeday` starts from
  tomorrow, so check today's Saturday by hand with `scheduled()`): Mooney M20 family, 70 of 181, $13,750 median (7.8%), 14.6 s;
  anchors b1 (0,3)/(4,8), b2 (0,7)/(8,14)/(15,19), money_at=11, ask_at=15. scene_num now shows the exact `money` when the count-up
  lands (it used to round to the nearest $100). Range spare 1981 M20J is not usable (FAA year mismatches, Missile conversions).
  **Buffer media upload: the 2026-11-07 key lacks `assets:write` (HTTP 403) — posts go by URL until Alex adds a key with that scope.**
  If the VO runs over 15.0 s, set a per-slug `SPEED` (≤ 1.1) in gen_vo.py rather than cutting the opening question. Opening: the buyer's question about that model,
  then the number; end on why the report matters for that airplane (stamp e.g. "SEE EVERY CUT ON YOURS"), not "Is yours one of them?".
- **Single-airplane angles (now only as the angle of a Thursday REPORT DEMO):** PRICE HISTORY: prefer an airplane now priced **higher** than before (relisted higher, or raised in the same ad —
  Alex 2026-11-03 liked the SR20 N881PF case, $279,900 → $354,900) when one verifies row by row (both ads, dates and
  prices, not a reverted cut); otherwise a cut sequence. Older log rows use format "PRICE JUMP"; treat them as PRICE HISTORY.
  Never reuse a tail from `social_shorts15`.
- **Opening rule (Alex, 2026-11-15, memory feedback_plain_language_videos):** the first two seconds state the buyer's situation
  and one doubt as a direct question; never "you want to make sure". SELLER STRATEGY keeps its own opening and CTA.
- The aircraft must be **currently listed** (verify in the latest scan), piston (never quote jet prices), US, not a share/partnership ad, and the finding must be verifiable row by row (ad ids, dates, prices, NTSB number + serial match). Write `$WORK/DATA.md` with the exact queries and rows.
- Never name Controller or any source marketplace.

## 1b. SELLER STRATEGY (Tuesday; lane ONE AIRPLANE, ONE FINDING — Alex approved 2026-11-15)
Pilots and reasoning: project doc `claude/seller-side-samples-dealer-and-llc-2026-11-15.md`. The clip is about the SELLER, with one
airplane as the example. Alternate (check the last `subformat=` in `social_shorts15.notes`):
- **DEALER** — `dealer_stats_monthly` latest snapshot: avg_pct_vs_market (scored_listings >= 5), pct_with_price_cut, median_dom_sold
  (sold_total >= 5), listings and sales since first_listing_seen, vs the median US dealer meeting the same thresholds (2026-11-01:
  about +3% vs market, about 27% cut, about 58 days). Types: HOLDS FIRM (>= +10%, cuts <= 20%), STARTS HIGH THEN CUTS (>= +10%,
  cuts >= 40%), PRICES TO SELL (at/below market, sells <= 45 days), VOLUME DEALER (50+ listings). Example: one of its listed
  single-engine airplanes (days for sale, cut or not, from aircraft_listings / aircraft_price_history) — never its asking price.
- **OWNER** (for sale by owner) — all three must hold: ad seller_type private; registered owner (aircraft_master, LLC or
  individual) holds exactly 1 aircraft; the ad seller_name appears on exactly 1 tail in aircraft_listings this year. Say "an LLC
  [a private owner] with no other airplane for sale this year" (data starts April 2026: "this year", never "in the last year").
  Screen: chips FOR SALE BY OWNER / AN LLC / NO OTHER AIRPLANE FOR SALE IN <year>, the price step chart from the start of beat 2,
  a stamp such as "3 CUTS SINCE JUNE".
- Script (~30–38 words): b1 "Do you know the selling strategy of the dealer [owner] behind this airplane?"; b2 measured behaviour
  only (model: "This one asks a quarter above market and rarely cuts. This Skylane: seven months, no cut."); b3 own CTA
  "Before you call the broker, find out their strategy at NextPlane dot U S." (owner: "Before you call, find out their strategy at
  NextPlane dot U S."). Never voice a motive or a prediction.
- Anonymity: never show or say the dealer's/owner's name, city, state, the tail, or anything identifying; model photos only (not
  the ad's), every registration blurred; lookup card "YOUR N-NUMBER". Same dealer or tail not within eight weeks (store dealer_id
  and tail in `basis=`; also check `social_campaign_posts` campaign = seller_strategy_pilot: dealer of N735AB, and N9020G).
- Production (daily clips, from 2026-11-22): DEALER clips use slug `sdl_<x>` → generic `scene_sdl()` driven by `DLR[slug]`
  (hook/back photos, header line, three rows (value, label, beat-2 word, typical-dealer value), stamp); add `CAPS[slug]`,
  `S[slug]`, `P[slug]` and nothing else — the `STRAT` flag (slugs `sdl_`/`sow_`, pilots dlr5/llc6) switches on the strategy CTA,
  lookup title and 2.6 s end card. First clip `sdl_f33a` (14.7 s; b2 at SPEED 1.1). OWNER clips: slug `sow_<x>` → generic
  `scene_sow()` driven by `SOW[slug]` (hook/back photos, chip rows with beat-2 words, step-chart points, total-off box, stamp); add
  `CAPS`, `S`, `P` only. First clip `sow_v35b` (2026-11-28, 1977 V35B, private owner, 2 cuts in November, −$22,000; 14.4 s at SPEED
  1.1 — "twenty-two thousand off"; with "dollars" it ran 15.07 s). Candidate SQL: active private ads with >= 2 cuts joined to
  aircraft_master (registrant name count = 1) and seller_name tail count = 1; reject tails with a second ad whose seller or serial differs. Pilots: `hook_question()`, `scene_dlr5()` (dealer), `scene_llc6()` (owner) in render15.py (lookup title "FIND OUT THEIR
  STRATEGY", end card from "at NextPlane", 2.6 s). If the kit lacks scene_dlr5, apply Drive file 1zpQZFBY6qHuVVJQtBwiiPSCj68I6L9ye
  ("nextplane-kit-patch-seller-strategy-2026-11-15.patch") with `git am` and push. Copy the scene per clip; change only numbers,
  word anchors, chips, photos.
- Timing: the fixed b1 + b3 take ~7.4 s at SPEED 1.1, so b2 must be <= ~16 words (e.g. "This one asks sixteen percent over
  market, then cuts half. This Bonanza: five months, two cuts."). Typical-dealer medians on 2026-11-01: +2.83%, 25.45% cut
  (n=58, scored_listings >= 5), 58 days (n=229, sold_total >= 5). Listing -> dealer: aircraft_listings.seller_name =
  dealer_aliases.alias. Skip tails already in other clips (e.g. N707FF/N939P were in num_dol_g36gap). Photos: registrations and
  school/operator logos with `blur_reg.py --strong`.
- Second DEALER clip `sdl_arrow` (2026-12-08 run, post day Tue 2026-12-15; snapshot 2026-12-01, typical dealer now +2.84%, 25%,
  60.5 days): Piper Arrow II, three cuts since September, 14.5 s at SPEED 1.1, same word anchors as sdl_f33a. Write stamps that
  stay true on the post day ("3 CUTS SINCE SEPT."), not a month count. `blur_reg.py --strong` goes BEFORE the file names.
  Flickr search via `photos.flickr_page()` directly (the Openverse/Commons path hung > 2 min).
- Second OWNER clip `sow_c172a` (2026-12-15 run, post day Tue 2026-12-22): 1959 Cessna 172A, private individual, 6 cuts since
  September, $130,000 -> $105,000; 14.9 s at SPEED 1.1, same word anchors as sow_v35b. With many cuts, label only the first and
  last step (`False` for the rest); step_chart right-aligns a crowded last price label under the line. Say only the model family in
  the caption ("This Cessna 172"), not year + variant, so the ad cannot be looked up. Spares: N305VP Lance, N6784N M20C.
- Third DEALER clip `sdl_c182t` (2026-12-22 run, post day Tue 2026-12-29; VOLUME DEALER c95bd3be…): **check the table against
  the raw ads before using it.** dealer_stats_monthly counts ADS (202 = 120 airplanes, most on both data sources) and its cut share
  (1.4%) was an artifact: 2 in 3 of the dealer's airplanes never showed a price, so no cut could be recorded. Restate per airplane
  (distinct US N-numbers; query in `campaign/seller/DATA_20261222_sdl_c182t.md`) and compute the typical dealer the same way
  (dealers with >= 5 sold airplanes: 13 airplanes, 64 days, 3.6% no price). A new measurable behaviour, NO PRICE IN THE AD, became
  the clip ("Two in three of its ads show no price. They sell in five weeks. This Skylane: no price since May."; 14.2 s at SPEED
  1.1). UK photos carry the registration under the wing too: blur it. HOLDS FIRM dealer b6501071… is the pilot dealer (N735AB,
  posted 2026-11-15): usable from 2027-01-10.
- Third OWNER clip `sow_lance` (2026-12-29 run, post day Tue 2027-01-05; Sat 01-02 skipped): 1977 Piper Lance, private individual,
  3 cuts in August, $210,000 -> $165,000, flat since; 14.1 s at SPEED 1.1, same word anchors as sow_v35b. A cut-then-hold history
  works: the flat tail to the post day shows the hold. Reject tails whose second ad has a different seller_type (N907WK: one ad
  private, one dealer). Lance photos: search Flickr "PA-32R-300", not "Piper Lance". Spares: N3615L 172G, N6784N M20C, N8420R
  Cherokee 140, N34602 177B. Data pack `campaign/seller/DATA_20261229_sow_lance.md`.
- Caption: the same question, the seller's numbers in one or two sentences, one sentence of buyer meaning inside the data, "plug the
  N-number into nextplane.us before you call", credits, <= 5 hashtags.

## 1c. NUMBER — LIQUIDITY (BUYER EDUCATION, every other Wednesday — Alex approved 2026-11-15)
Question: "How fast does a <model> sell, and how many sellers cut the price?" for ONE single-engine piston model/family, in the
style of the October Piper Dakota clip. Figures: median days on market of sold listings and the share of sold listings with at
least one cut (optionally yearly value change), from the same sold-listing SQL as the October liquidity_check clips
(`campaign/liquidity/` queries and the `liq*` render template) — never run `campaign/liquidity/drain.py`, never rank models, no
twins/turboprops/jets. Needs >= 20 sold airplanes; show the count ("of 66 sold"). No model reused within eight weeks (check
`social_shorts15` notes and the October liquidity_check rows). Log format = BUYER EDUCATION, subformat = NUMBER — LIQUIDITY.
- First edition `liqm20j` (2026-12-02 run, post day Wed 2026-12-09; Mooney M20J, 61 sold, 45 days, 16 of 61 cut; data pack
  `campaign/numbers/DATA_20261202.md`). Count AIRPLANES, not listings: the sold rows carry duplicate ads per tail (M20J: 91
  listings = 63 tails) — dedupe per US N-number (final sale episode = ads sold within 14 days of the tail's last sold_date) and drop
  0–2-day scan artifacts; the query is in the data pack. `LIQ` now takes `chip`, `q2`, `q2size` (question-form hook "HOW FAST?"),
  `vlabel=""` + `verdict="CHECK YOURS"` (closing stamp instead of a LIQUID/AVERAGE verdict, which would need a segment comparison)
  and `basis` (one grey line under the model). Script: b1 the question (~3.8 s), b2 "About six weeks. One in four sellers cut the
  price before it sold.", b3 "Check yours. " + CTA, SPEED 1.1 → 14.2 s. Openverse 429s: `photos.flickr_page()` worked.

- Second edition `liqa36` (2026-12-16 run, post day Wed 2026-12-23): Beechcraft A36 Bonanza (A36 + A36TC), 128 sold airplanes,
  60 days (59.6), 46 of 128 cut; data pack `campaign/numbers/DATA_20261216.md` (includes a per-family scan query for picking the
  next subject). "More than one in three" pushed the clip to 15.4 s; "Over one in three" with SPEED 1.1 gave 14.4 s. TTS beat
  lengths vary ±0.4 s between takes: regenerate b2/b3 (delete `vo/<slug>_b2*`) before shortening the script.

- Third edition `liqc182` (2026-12-30 run, post day Wed 2027-01-06; Sat 01-02 skipped): Cessna 182 Skylane, fixed gear only (model
  family `~ '182'` and `!~ 'R182|RG'` — the Skylane RG is a different airplane), 407 sold airplanes, 58 days, 125 of 407 cut (31%).
  b2 "About two months. Three in ten sellers cut the price before it sold." at SPEED 1.1 -> 14.1 s first take; word anchors as
  liqm20j shifted for the 4-word model name ("Cessna one eighty-two sell," = words 4–7), verdict_at=11. Photos: Flickr "Cessna 182
  Skylane" (Ian Gratton, UK) — blur the underwing registration and neighbouring aircraft too. Data pack `DATA_20261230.md`.

- Non-liquidity Wednesday after a LIQUIDITY one (2026-12-09 run, post day Wed 2026-12-16; Sat 12-12 skipped as the Director
  slot, 13–15 full): `num_dmg_c172` — DAMAGE HISTORY, question-first ("Will the ad mention an accident? Not always."), 17 of 254
  Cessna 172s with a serial-matched federal record, 9 ads silent; 14.7 s at SPEED 1.1 (regenerate only b3 when the total is a
  hair over 15.0 s — its length varies 3.3–3.8 s). Pick the least recently used non-liquidity kind. Flickr image downloads need
  `photos.BROWSER` headers (plain UA → 403).
- Second non-liquidity Wednesday (2026-12-23 run, post day Wed 2026-12-30; Sat 12-26 skipped, 12-27..29 full): `num_trn_da40` —
  TRAINING HISTORY (least recently used kind), Diamond DA40 family (`DA ?-?40`, 40 for sale), question-first ("Buying a Diamond D A
  forty? Was it a trainer?"), 15 of 40, 14 over 250 h/yr; 14.8 s at SPEED 1.1. The negation filter missed "never been used for
  flight training" (fixed in numbers.sql). Data pack `campaign/numbers/DATA_20261223.md`.

## 1d. REPORT DEMO (Mon/Thu/Fri — Alex, 2026-11-16; first edition demo_sr22n656, 2026-11-17)
Positioning: "Know what to offer before you call the seller", $29 per airplane. Show the live report on ONE single-engine piston
for sale right now (status active, last_seen_at within 4 days, US N-number, asking price, not a share ad).
- CIRRUS FIRST: until 2026-11-30 every demo is an SR20/SR22/SR22T, rotating model and generation (G2, G3, G5, G6, G7), never the
  same model in two consecutive demos; from 2026-12-01 at least every other demo is a Cirrus. Never reuse a tail from
  social_shorts15 (check ALL rows, including old SAME PRICE TWINS pairs), social_campaign_posts or a YouTube video.
- Pick the candidate whose report most changes the offer, verified row by row: ask >= 5% off the report's estimated value, 2+ cuts,
  90+ days for sale, an accident record the ad omits, a clear seller pattern, or two live ads that disagree on price.
- Capture: `python3 $KIT/lib/report_capture.py <tail> $WORK/report` (capture login from memory reference-nextplane-capture-login).
  Exit 3 (locked): one other candidate, then the next lane with fallback=REPORT DEMO (capture locked). Never fake a report screen.
- Panels: `python3 demo_crop.py $WORK/report/sec_XX_*.png $WORK/rc/<name>.png x0,y0,x1,y1 --blur ...` — crop NARROW (about
  400–550 px of the 1600 px section, so the text is about 2x on the vertical frame), blur seller/dealer/owner names, phones,
  addresses and source labels/fine print, and look at every crop. Charts with dealer legends: crop the legend out. Leave >= 15 px
  of margin left and right: the gentle push-in (1.035) clips the panel edges. Before choosing a tail also check the How to Buy
  cohort lists (how_to_buy/*/src/cohort.py) — tails in a published YouTube chart count as used. `psize` in DEMO shrinks the hook
  price for 7-figure asks (168 for $1,084,900).
- Panel budget: at most three panels (or two plus the step chart) — with four, the stamp lands on the caption bar
  (demo_sr20n264). Skip tails whose report listing history plots reversed jitter rows (e.g. $199,000 for one day) as cuts.
- Script (30–38 words, ≤ 15.0 s total; the CTA beat alone is ~4.1 s, so b1 + b2 must stay under ~9 s): b1 names the airplane
  and asks one doubt (rotate price, time on market, seller, accident record, usage, engine); b2 "The report: ..." the one answer;
  b3 the verbatim CTA. Further figures (e.g. the estimated value) go on screen only.
- Render: add `DEMO[<slug>]` (hook photo, backdrop, label, price, question, panels with their word anchors, callout boxes in
  940-px panel coordinates, chip, stamp) and `CAPS[<slug>]` in render15.py; slugs start `demo_` → `scene_demo()`, GAP 0.75 s
  before the CTA, lookup card shows the real tail and "$29 PER AIRPLANE".
- Caption: the same question, the report's answer in one or two sentences, "Plug the N-number into nextplane.us before you call —
  $29 per airplane.", credits, <= 5 hashtags. Data pack: `campaign/demo/DATA_<yyyymmdd>_<tail>.md`.
- SELLER doubt (first: demo_sr22tn378, 2026-11-24): the seller section's "This listing vs. their usual" tiles (time on market vs
  the dealer's typical sale, "pts below/above their usual") sit below the first 900 px of sec_22, so crop them from full.png
  (find the y with a downscaled contact sheet; full.png is 1x and the page column is offset). Never show the dealer name, HQ
  city, map or the "Listed by" row. Use the approved opening without the price in the VO ("You found this SR22 Turbo. Do you
  know how this seller negotiates?") — with the price spoken, b1 ran 6.1 s and the clip 16.5 s.
- TWO LIVE ADS price angle (first: demo_sr20n643, 2026-11-26): when one tail has two active ads at different prices (same
  serial), open on the HIGHER ask ("You found this SR20 at $419,000. Is that the right price?") and answer with the listing-history
  banner "Live ads disagree on price" (crop sec_02 from x 36 so the push-in keeps the prices; blur both seller names) plus the cut
  row of the lower ad. Do not put the estimated value on screen when the report's engine time is unknown or its total time comes
  from the other ad.
- NON-CIRRUS demos (from 2026-12-01; first: demo_pa46n6093, 2010 Piper Matrix N6093E, 2026-11-29 run for Thu 2026-12-03): same
  scene_demo(); TIME ON MARKET answer = Listing history tiles (crop "Time on market" and "Price since first seen" separately, about
  360 px wide, y 80-135 / 80-152) + "Value adjusted for this aircraft's hours" from sec_04. Put callout boxes at x0 4-12 (panel px)
  or the box line covers the first letter; three panels with short crops keep the stamp off the caption bar. Before using a
  report's market-speed figure, compare "Time to Sell" (sec_05) with "Days on market" (sec_35); they can disagree (67 vs 106 days).
- ENGINE doubt (first: demo_sr22n188, 2008 SR22 G3 N188MA, 2026-11-30 run for Fri 2026-12-04): the Estimated Market Value
  section continues below the first 900 px of its sec_ PNG — crop the "Value adjustments" engine row ("PAST TBO — OVERHAUL
  REQUIRED") and the "Engine overhaul required — Est cost ..." box from full.png (1x, same 1600 px column; y found with a
  downscaled contact sheet), plus the sec_00 Price tiles ("$X above value"). Opening without the price in the VO (price on screen):
  "You found this SR22. How much engine is left for the money?" Candidate query: active tails sorted by engine_time_smoh desc;
  check the report's group (an ad "TURBO" may be valued as normally aspirated — then say only "SR22").
- VALUATION V2 LAYOUT (first: demo_a36n256, 1998 A36 N256DB, 2026-12-03 run for Thu 2026-12-10): section 01 "Price" now holds four
  tiles in sec_00 (Asking "$X above value", Value, NTSB DAMAGE, Last sold) — crop single tiles about 390 x 110 px (e.g. ask
  19,64,410,176). ACCIDENT RECORD: the damage tile's label reads "NTSB DAMAGE"; remove "NTSB " by pasting the "DAMAGE" glyphs left
  over a background fill, keep "Federal accident database / Matched by serial number". Two tiles + chip + stamp fit; a third
  full tile pushes the chip under the caption bar. Candidate SQL for accident demos: join ntsb_accidents on regis_no with a
  normalized serial match, ad damage_history not true and no accident wording; spares in the data pack.
- NOT-PRICED reports (first: demo_sr22n509, 2004 SR22 N509CE, 2026-12-04 run for Fri 2026-12-11): when the Price tile reads
  "Not priced" (too few comparables), do not claim a value; answer a PRICE doubt with the history instead ("Was it always that
  price?" -> sec_04 "Price since first seen" tile + the cut rows, seller name in the "Listed by" row blurred). Reject tails whose
  price history has one-day reverted jitter rows (N555TT, N322CW) or FX drift (dozens of sub-1% moves). `gen_vo.py` caches beats in
  $WORK/vo: delete `vo/<slug>_b*` before regenerating a changed script.
- TIME ON MARKET with sold-time comparison (demo_sr20n362, 2002 SR20 G1 N362HE, 2026-12-07 run for Mon 2026-12-14): sec_04
  "Time on market" + "Price since first seen" tiles and the sec_15 "TIME TO SELL · 90 days" tile (each ~370 px wide). Three
  panels with two labels pushed the stamp onto the caption bar; keep the crops tight (~75-105 px tall) and label only one panel.
  Use a stamp that stays true on the post day ("LISTED SINCE APRIL"), not a day count captured a week earlier. Reject tails in
  kit files too (`grep -rhoE "\bN[0-9]{1,5}[A-Z]{0,2}\b"` over the kit: How to Buy cohorts, e.g. N657CB in Ep10).
- PRICE with "what to offer" (demo_t182n147, 2006 Cessna Turbo 182T N147AJ, 2026-12-12 run for Fri 2026-12-18): sec_00 Asking and
  Value tiles cropped singly (paint the 8 px neighbour slivers page colour 243,240,236) + the sec_06 line "$X is a low opening offer.
  $Y is the most a buyer should pay." (crop 68,340,598,384). Speaking the offer made b2 6.8 s; keep it on screen. Reject tails whose
  ad location is outside the US even with an N-number (N2439R, Denmark) and values marked "Estimate from limited data" (N9270X).
  Run mux15.py / gen_music.py from $WORK with WORK exported (they write to the cwd).
- USAGE doubt (first: demo_sr22n710, 2024 SR22 G7 N710PG, 2026-12-14 run for Mon 2026-12-21): find an ad that claims "personal
  use" / "privately flown" and compare with the report's sec_18/19 "Recent tracked flights" tiles (tracked flights, annual
  utilization) and the sec_20 "Flight mix" donut. Opening "You found this SR22. The ad says personal use only. Was it?" (price on
  screen only). Voice only measured figures and the report's "heavy" band; never say "commercial" or "training" from the usage label
  (here the mix was 98% cross-country). Paste the two tiles side by side (skip the home-base airport tile); the subtitle "FAA 50nm"
  is cropped off. Two panels + chip + stamp: a third panel (asking tile) put the stamp on the caption bar, so "$X above value" became
  the chip. Spare: N143WW 2018 SR22T, "No flights tracked, none in the last 24 months" (idle-airplane USAGE angle).
- TWO accident records (demo_pa46n345, 1990 Malibu Mirage N345RP, 2026-12-17 run for Thu 2026-12-24): damage tile (relabelled as
  demo_a36n256) + the sec_57 accident section cropped from just under its title ("2 records matched to this airframe by serial
  number" + the date rows, case numbers painted page colour and the row divider redrawn); stamp "$X ABOVE VALUE", chip
  "2 RECORDS · <year> AND <year>". Years on screen only: b2 "The report: yes, two federal accident records. Priced about ... over
  value." gave 13.4 s. Spares: N79EM 2023 SR22 G6 (record Nov 2025), N57GX 2005 M20R (two events, two cuts).
- TIME ON MARKET with the value tile (demo_sr22tn648, 2023 SR22T G6 N648RJ, 2026-12-18 run for Fri 2026-12-25): sec_04 "Time on
  market" + "Price since first seen" tiles and the sec_00 Asking tile ("$X above value"), stamp "$X ABOVE VALUE", chip "1 CUT · $Y OFF";
  price on screen only gives 13.9 s. Also reject N4441V: it is the nextplane.us sample aircraft report (may appear in explainer videos).
- ENGINE with the line-by-line row (demo_sr22n604, 2004 SR22 G2 N604HB, 2026-12-21 run for Mon 2026-12-28; Sat 12-26 skipped):
  the V2 report has no "PAST TBO" adjustments box; use sec_10 "Why $X, line by line" — paste the "Typical <year> <model>" row and
  the "Engine <h> hours against <n> typical" row (label crop x 70-350, value crop x 1420-1528) onto a 560-px white panel with 36 px
  right padding (else the callout clips the last digit), plus the sec_00 Asking tile. Callout boxes at x0 24-28 (panel px). b2
  "The report: over twenty-five hundred engine hours, almost three times typical. Seventy thousand off its value." -> 14.9 s after
  regenerating b3 twice (15.03 s first). Reject values headed "ESTIMATE FROM LIMITED DATA" in sec_06 (N214CD, 3 comps). Candidate
  query: active priority singles sorted by engine_time_smoh desc. Spares: N662DS 2006 DA40 (3,100 h), N289P 2007 Saratoga II TC.
- PRICE on a Bonanza (demo_g36n170, 2008 G36 N170RC, 2026-12-24 run for Thu 2026-12-31; Sat 12-26 skipped, 12-27..30 full): same
  three panels as demo_t182n147 (sec_00 ask + value tiles, sec_06 offer line); 14.8 s at SPEED 1.1 with "about a hundred five
  thousand" spoken and $104,700 on screen. The offer callout must stop at x1 <= ~393 (panel px) or it clips the "$" of the
  second figure: measure word gaps in offer.png first. The report ignores sub-1% moves (a $5,000 step on $685,000): say the
  report's cut count, not the DB's. Candidate filter: single active ad, >= 3 cuts, no raises (drops jitter tails). No CC G36
  photo on Flickr ("G36" = rifles), Commons/Openverse 429: A36 photos (same airframe) labelled "representative Bonanza 36s".
- IDLE AIRPLANE (USAGE) (demo_sr20n47, 2010 SR20 G3 N47TP, 2026-12-26 run for Fri 2027-01-01): the sec_00 Records "USE TYPE"
  tile reads "Inactive (Not Flown In N Months)" -> opening "You found this SR20. When did it last fly?" (price on screen only);
  panels = sec_18 "Flight Hours by Period" rows (paste the label column x 52-262 and value column x 1372-1542 onto one panel, y
  758-870 for 3/6/12 months) + the USE TYPE tile cut to its headline (its "2.5 flights a month" line is a 24-month average and
  reads as a contradiction). Value as the stamp. 13.7 s. Screen candidates for this angle by looking at sec_00 USE TYPE after capture.
- TIME ON MARKET repeat on an older SR22 (demo_sr22n956, 2002 SR22 G1 N956C, 2026-12-28 run for Mon 2027-01-04; Sat 01-02 skipped): same
  three panels and coordinates as demo_sr22tn648; 14.5 s. Ask-tile callout at x0 14 (28 touched the "$"). If `np_buffer.py post` raises
  "operation was aborted due to timeout", the post may still exist: list the queue (`scheduled()` / dueAt) before retrying.
- ACCIDENT RECORD with "NOT IN THE AD" (demo_pa28n686, 2022 Piper Pilot 100i N686JA, 2026-12-31 run for Thu 2027-01-07; Sat 01-02
  skipped): same two panels as demo_pa46n345 (relabelled damage tile + accident section, now sec_60); the ask was below value, so the
  stamp is "NOT IN THE AD" instead of a value gap. b2 "...two federal accident records since twenty twenty-four. The ad doesn't say."
  -> 13.3 s (both years spoken: 15.4 s; no year: 12.3 s, too short for two panels). Reject dots of earlier number clips (N118V was in
  num_dol_v35gap). Spares: N130GH Cherokee Six, N829PA T206H, N79EM SR22 G6.
- Log format = REPORT DEMO, subformat = PRICE | TIME ON MARKET | SELLER | ACCIDENT RECORD | USAGE | ENGINE.

## 2. Script (≈30–36 words, three beats)
- b1 hook: asking price + model; b2 the one finding; b3 the verbatim CTA "Before you call the broker, check the data at NextPlane dot U S."
- Plain-language standard: speak prices in plain dollars ("about three hundred fifty-five thousand dollars", never "three fifty-four nine"); exact figures go on screen; ≤20-word sentences; no jargon (say "federal accident record", not "NTSB" alone).
- Instagram caption: plain takeaway first, then "Plug the N-number into nextplane.us before you call.", then credits line, then **at most 5 hashtags** (Instagram rejects more): `#aviation #generalaviation #aircraftforsale #<make> #nextplane`. TikTok uses the same text.
- **LINK RULE (Alex, 2026-10-26, every post on every channel):** each caption carries the tracked report link `https://nextplane.us/aircraft-report?utm_source=<platform>&utm_medium=social` (platform = tiktok | instagram | linkedin | youtube). On Instagram and TikTok, where caption URLs are not tappable, the caption also carries the line "Run any N-number — link in bio." directly above the URL (the bio link on both profiles points at the same page). `lib/np_buffer.py post` and `lib/yt.py upload` add the block automatically through `lib/np_link.py` when it is missing, placing it after the body and before the hashtags; do not write your own link line, and confirm the URL is present in the Buffer post text returned by `np_buffer.py queue`. Report the URL used per channel in the summary email.

## 3. Produce
- Copy `templates/shorts15/*` into `$WORK`, `cd $WORK`. Edit `gen_vo.py` (add today's slug to dict `S`; keep earlier entries, the slug argument selects one), `gen_music.py` (add one prompt to `P`, not monotone), and `render15.py`: add `CAPS[<slug>]`, a `scene_<slug>()` modeled on the closest pilot scene, and the `SCENE` / `TAILS` maps. Keep the platform safe zones (text in x 64–940, y 210–1440), `lookup()` beat and `draw_endcard` untouched.
- Landscape-only photos (common for older models): use `blur_backdrop()` + `photo_card()` as in `scene_pa32()` instead of a full-bleed crop, which upscales ~5x and looks soft. Blur other aircraft's registrations with a feathered mask.
- Photos: `python3 $KIT/lib/photos.py fetch <slug> "<make model>" $WORK/photos` — real photos of the exact model only; blur other aircraft's registrations with `python3 $KIT/lib/blur_reg.py in.jpg out.jpg x0,y0,x1,y1` (check a crop of the result); record CC credits.
- `python3 gen_vo.py <slug>` (check no SMEAR; total must stay ≤15.0 s — check `python3 render15.py <slug> info`, trim beat 2 if over) → `python3 gen_music.py <slug>` (retries 429s on its own) → render frames in 4 workers: `for w in 0 1 2 3; do timeout 500 python3 render15.py <slug> $w 4 & done; wait` → `python3 mux15.py <slug>` → `nextplane15_<slug>.mp4`.
- QA: 12–15 s, 1080×1920, audio 48 kHz, -13.5 LUFS ±1; extract frames at 1 s, hook, finding, lookup, end card and **look at them** (numbers match DATA.md, nothing cropped by safe zones, captions legible). Fix and re-render on any failure.

## 4. Publish
- `url=$(python3 $KIT/lib/social_upload.py s15_<slug>_<yyyymmdd> nextplane15_<slug>.mp4)`.
- Both channels on the POST DAY from §1: `due=$(python3 $KIT/lib/np_buffer.py slot <POST_DAY>)`, then
  `python3 $KIT/lib/np_buffer.py post tt "$url" $due caption.txt` and the same with `ig` (never different days per channel).
  Confirm the link block with `np_buffer.py queue <tt_id> <ig_id>`.
  **Media upload (2027-01-01):** `np_buffer.py post` now uploads the clip to Buffer and attaches it by asset id, because Buffer
  stops accepting media by URL on 2027-04-14. If stderr shows `NOTE: sent by URL`, the post still went out, but the key lacks the
  `assets:write` / `assets:read` scopes or the upload failed: repeat that NOTE in the day's summary email. Test a key without
  posting: `np_buffer.py uploadtest <public file URL>`.
- Insert a row into `social_shorts15` (run_date, slug, format, tails, hook, video_url, tt_post_id, ig_post_id, due_at, notes) — see §6 for format and notes.

## 4b. First-of-the-month PRICE CUTS set (Alex, 2026-10-30 — standing)
**Segment update (Alex, 2026-11-03, standing): all three clips are single-engine piston — (1) all single-engine pistons, (2) Cirrus
SR20/SR22/SR22T, (3) Cessna 172/182 (swap for Bonanza, Piper singles, Mooney or Diamond when that family had more airplanes cut);
no twin or turboprop clip any more; add a make/model filter to price_cuts.sql for the family clips. First automatic edition Dec 1.**
Original 2026-10-30 set (superseded): `cuts_single`, `cuts_twin`,
`cuts_turboprop` ("So you want to buy a <category>? <N> got a price cut in <last month>. <M> in <month before>...").
- Numbers: run `campaign/price_cuts/price_cuts.sql` with m0 = first day of the month three months back, m1 = first day of
  this month. Count airplanes, not cuts. Claim a rise only when the month-over-month change is large (≥25%); otherwise state
  the two counts. Record the table in `campaign/price_cuts/DATA_<yyyymm>.md` (template: DATA.md).
- Production: same template; edit the three `CUTS[...]` entries in `render15.py` (months, share chip, word indices), the
  three `S[...]` scripts in `gen_vo.py` (month names and spoken counts) and the captions in `campaign/price_cuts/cap_*.txt`
  (month names, counts, share, photo credits). Keep the hook photos (registration blurred) or fetch new ones for variety.
- Schedule: TikTok and Instagram at 16:00Z on the next three free consecutive days, single → twin → turboprop
  (`np_buffer.py queue` first). Log the six post ids in `public.social_campaign_posts` with campaign = `price_cuts_monthly`
  (key `cuts_<cat>_<yyyymm>_<tt|ig>`); do **not** insert into `social_shorts15` (run_date is its primary key).
- **Family counts (2026-12-01):** use `campaign/price_cuts/price_cuts_families.sql` (ALL single-engine pistons + Cirrus, Cessna
  172/182, Piper singles, Bonanza, Mooney, Diamond; excludes jet/turboprop rows mis-filed as piston_single). Slugs
  `cuts_<single|cirrus|c172...>_<yymm>` with `chip="<MONTH> PRICE CUTS"` in `CUTS`; captions `cap_<fam>_<yyyymm>.txt`.
  Edition 1 (Nov 2026): `DATA_202611.md`.
- **Slot (2026-12-01):** post at the 9:00 AM Pacific slot (`np_buffer.py slot`, 17:00Z in winter), not a fixed 16:00Z, on the
  next three consecutive days whose slot is free on both channels (`np_buffer.py freeday <day>` for each); skip a Saturday
  (DIRECTOR ON CAMERA slot).
- **Edition 2 (Dec 2026, run 2027-01-01): count NET cuts with `campaign/price_cuts/price_cuts_net.sql`.** From mid-December
  many ads' price history flips between two prices (same listing, down and up within days), so the raw row count over-counts
  (Dec raw 689 / Cirrus 174 vs net 579 / 121). Net cut = last price in the month >= 1% below the price at the month start. Also
  run the rise check both ways (drop ads with any raise in the month; drop the largest dealers) before claiming a rise. Clip 3
  was swapped to Piper singles (net 122 vs Cessna 172/182 92): slug `cuts_piper_2612`, title "PIPER PA-28 / PA-32 / PA-46",
  VO "So you want to buy a Piper single?". Piper photos: many Flickr "PA-46 Malibu" shots are JetPROP turbine conversions
  (four-blade prop, "JetPROP" on the cowl) — reject them; PA-28 Archers are safe. Queue was full Jan 3-7, so the set went to
  Fri 01-08, Sun 01-10, Mon 01-11 (Sat 01-09 skipped). Data pack `DATA_202612.md`.
- The daily rotation resumes on the 2nd. No backfill (stopped 2026-11-15).
- Idempotency: before producing, check `select key from social_campaign_posts where campaign='price_cuts_monthly' and key like 'cuts_%_<yyyymm>_%'`
  (yyyymm = the month just ended). If the six rows already exist (e.g. the Oct 2026 edition, produced manually on 2026-10-30 and
  queued Nov 2–4), skip production entirely: no rotation clip and no cuts clips that day — only the backfill top-up and the email.

## 4c. NUMBER clips (BUYER EDUCATION Wednesdays and the ONE DOLLAR FIGURE template — Alex, 2026-11-03, lanes 2026-11-15)
Spec, kinds, subject rotation and wording rules: `campaign/numbers/README.md`. SQL: `campaign/numbers/numbers.sql`
(replace `{category}` / `{model_re}`, one kind per call). Pilot: slug `num_dmg_single` (`NUM`, `CAPS`, `S`, `P` entries).
- Pick the next subject for the day's kind from the README rotation that has not run in the last 8 weeks
  (`select slug, run_date from social_shorts15 where slug like 'num_<kind>%' order by run_date desc`, plus
  `select key from social_campaign_posts where campaign='numbers_pilot'` — the pilot num_dmg_single used dmg / all singles).
- Run the kind's query, write `campaign/numbers/DATA_<yyyymmdd>.md` (query, output row, the plain fraction and how it
  was rounded) and commit it. Row-check: open 5 counted tails and confirm each one meets the definition (for `dmg`, the
  NTSB number and serial; for `trn`, the reason it counted; for `up`, both prices and dates). Drop the clip and use the
  next kind if the rows do not hold up.
- Script per the README (b2 always ends "Is yours one of them?"; exact counts on screen, plain fraction spoken).
- Production as §3 with `scene_num()`; `TAILS` is automatically `YOUR N-NUMBER`. Blur every visible registration in the
  photos so no real airplane is tied to the number.
- Caption: plain takeaway first ("One in six single-engine airplanes for sale has a damage history. 113 ads don't
  mention a federal accident record."), then "Is yours one of them? Plug the N-number into nextplane.us before you
  call.", credits, ≤ 5 hashtags. Link rule as §2.
- Publish as §4; log to `social_shorts15` with format `NUMBER — <KIND>`, tails `{MODEL:<subject>}`, hook = the count line.

## 5. Library backfill top-up — STOPPED (Alex, 2026-11-15)
Do not run it: queue no older long Shorts to Instagram and none to LinkedIn, and leave `social_backfill` untouched. Reason: too
many posts of the same type; the evening backfill repeated the single-airplane lane and LinkedIn consumer clips were not watched.
The October liquidity campaign is also over (no campaign posts, no `drain.py`); only §1c LIQUIDITY clips are allowed.

## 6. Report (Alex, 2026-11-15 — standing)
No routine summary email. The "NextPlane morning social brief" task reads `social_shorts15`, so the row is the report:
- format = the lane name exactly: REPORT DEMO, ONE DOLLAR FIGURE, ONE AIRPLANE, ONE FINDING, BUYER EDUCATION, COST OF OWNING.
- notes = `lane=<lane>; subformat=<PRICE | TIME ON MARKET | SELLER | ACCIDENT RECORD | USAGE | ENGINE (REPORT DEMO) | WHAT THE AD LEFT OUT | SELLER STRATEGY — DEALER | SELLER STRATEGY — OWNER | NUMBER — DAMAGE HISTORY | NUMBER — LIQUIDITY | ... | none>; source=NextPlane render pipeline (real photos, synthetic voice); length_s=<s>; post_day=<YYYY-MM-DD>; basis=<table/view, filter and date behind the on-screen figure; dealer_id/tail for seller clips>; title=<= 60 chars>; fallback=<planned lane or none>`
- hook, tails, video_url, tt_post_id, ig_post_id, due_at as before.
Email only when the run fails or needs a decision: to avg@nextplane.us only, subject "ACTION NEEDED — NextPlane daily clip …",
formal register, stating what failed and where it stopped (also when the POST DAY is > 7 days out or a channel holds 10 posts).
Commit improvements to the template back to the kit with a clear message.
