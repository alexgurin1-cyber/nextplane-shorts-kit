# How to Buy a Mooney M20J — Episode 13 — DATA PACK

- Slot: Wednesday 2026-12-09 16:00:00Z (11:00 Eastern). Built 2026-12-07 (scheduled cloud run, no Mac).
- Model choice: TARGET SEGMENT (single-engine piston) + CIRRUS FIRST order complete (SR22T Ep10, SR22 Ep11, SR20 Ep12) → next in rotation **Mooney M20J / M20K**. Chose the **M20J (Mooney 201)**: the larger, more liquid group and a hero with the clearest offer story.
- Comparison group: the report's valuation group, **Mooney M20J 201, model years up to 1981** (the report says 1975–1981; the M20J itself starts in 1977). Every market statistic on air is for this group only and the episode says so.
- Format: PRODUCT DEMONSTRATION FIRST. Report/site frames on screen ≈ 319 s of 476 s (≈ 67%).
- Opening doubt (price; Ep12 used engine, Ep11 price): "You found this 1978 Mooney M20J at $169,900. Is that the right price?"
- Supabase project `uiprgookspqnvyumkyse`. Latest listing scan: last_seen 2026-12-07 05:37Z. Listing sources stay out of every customer-facing surface.

## Why this airplane
Screen: active, priced, N-registered M20J and M20K ads seen in the last 6 days, ranked by real price cuts and days listed; the top five were opened in the live report (text scan) and compared.
- N468S 1994 M20J MSE — 237 days, 2 cuts, but value close to the ask; fewer findings.
- N201WS 1977 M20J — 2 cuts, ask $2,600 below value.
- N292MP 1994 MSE — ask $2,300 above value; one-day jitter in price history.
- N9156X 1992 MSE — ask $25,900 below value ("usually means something is not in the ad"), only 39 days.
- **N33YZ 1978 M20J 201 — chosen.** Ask **18.4% above** the report's value ($169,900 vs $143,500, +$26,400), above the report's ceiling ($161,000); 158 days for sale vs a typical 39; dealer that usually lists +14.3% above market; ad flags damage history (hangar rash); current owner held it under a year and the one before 7 months. The report changes the offer the most.
- N11615 excluded (appears as sold in an earlier Shorts data pack while still advertised — ambiguous).

## Hero aircraft (verified row by row)
| Field | Value | Source |
|---|---|---|
| Tail | **N33YZ** | `aircraft_listings` 257801623 (priced ad) and tap_2457752 (second ad, no price) — same serial 24-0631 |
| Model / year / serial | Mooney M20J (201), **1978**, s/n 24-0631 | listing; registry year_mfr 1978, airworthiness 1978-07-08 |
| Ask | **$169,900** (listing 257801623, last seen 2026-12-07) | `asking_price_usd` |
| First ask | **$179,000** (2026-07-02) | `original_asking_price_usd`, `aircraft_price_history` |
| Airframe / engine | **4,354 h** airframe; engine **883 h SMOH** (ad); second ad in July: 4,322 / 851 | listings |
| Engine | Lycoming IO-360-A3B6D, 200 hp, TBO 2,000 h → **1,117 h left** | report specs, cost per mile |
| Panel | Aspen EFD 1000 Pro PFD + EFD 1000/500 MFDs, Avidyne IFD440, GTX 345 (ADS-B in/out), S-TEC 30 autopilot, JPI EDM 830 | ad avionics list |
| Annual | "Fresh Annual Completed (09/2026)" | ad |
| Damage (ad) | damage_history = true. Notes: "LH wingtip outer rib replaced in Jun 2002 due to hangar rash; LH flap replaced with new in Dec 2011 due to hangar rash. NO MAJOR DAMAGE HISTORY" | listing damage_notes |
| Accident record by tail | **0** | `ntsb_accidents` |
| Service-difficulty reports on this tail | **0** | `sdr_reports` |
| Seller | **Dealer** (name masked), ad located Lakeland, FL | listing seller_type dealer |
| Registered owner | an **individual** (name masked), type_registrant 1, certificate **2025-12-21**, status V, Lakeland FL | `aircraft_master` |
| Prior owners (verified recent) | LLC 2018-03-28 → 2025-05-16; co-owned 2025-05-16 → 2025-12-21; individual 2025-12-21 → today | `faa_owner_spans` (mfr_mdl_code 5870219, serial 240631). Earlier owners (7 on record since 2000, tail N4116H at the time) shown as the report states them |
| Liens | **0** conveyance documents in window | `conveyance_event` (0 rows) |
| Days listed | first seen 2026-07-02, last seen 2026-12-07 → **158 days** | listing row |
| Share / partnership / pending | No | description checked |

## Price history (`aircraft_price_history`, listing 257801623)
| Date | From | To | Note |
|---|---|---|---|
| 2026-07-25 | $179,000 | $169,900 | −$9,100 (−5.1%) — real cut |
| 2026-07-29 | $169,900 | $159,900 | −$10,000 |
| 2026-08-03 | $159,900 | $169,900 | +$10,000 — reversed within 7 days; the report treats the pair as noise |
- On air: one real cut; the five-day $159,900 price is shown as "worth asking about", not as a cut.

## Report figures used on air (captured live 2026-12-07, capture exit 0, standing access)
| Section | Figure | Cross-check |
|---|---|---|
| Summary | Ask $169,900; value $143,500; "$26,400 above value"; accident record none; owner individual since Dec 21, 2025; no security conveyance; grade B ("Against: Registry warning (1), Short ownership tenure, Critical maintenance item") | listing ✓, registry ✓, ntsb 0 ✓, conveyance 0 ✓ |
| Valuation | As advertised **$143,500**; low opening offer **$132,000**; most a buyer should pay **$161,000**; if everything right $195,900; if it needs work $93,700; 55 comparables | report-computed |
| Built from (sold, last 6 months) | 30 aircraft; $144,100; **39 days** typical; **1 in 3** cut first; **5.4%** average cut | our ended-ad check (1975–1981 M20J 201, merged by tail): 34 ended ads, median 42.5 days listed (lower bound) ✓ close |
| Line by line | typical 1978 $140,600; engine +$1,000; airframe +$300; avionics +$9,100; autopilot −$1,900; damage −$6,000; location $0 → $143,500 | report-computed |
| Selling vs sitting | selling: 4.6% above value, 36 days; sitting: 3.4% below, 163 days; this one 18.4% above, 158 days | report-computed |
| For sale now (our check) | **24** 1977–1981 M20J 201 tails for sale; typical ask **$129,700**; only **3** ask more than $169,900 (N201WS $170,000, N11615 $199,995, N4064H $219,000) | `aircraft_listings` merged by tail, last seen within 4 days. Report: 25 others / 26 for sale ✓ |
| Listing history | first seen Jul 2 at $179,000; one cut Jul 25 (−$9,100, −5.1%); 158 days | price history ✓ |
| Flight activity | **73 flights, 68.6 h**, 3 a month, 1.0 h average, 18% local, 75% cross-country; "Moderate (Weekend Flyer)"; last 3 months 3 flights / ~3.0 h; last 12 months 23 / ~30.1 h | `aircraft_flight_intel` fetched 2026-12-07 18:02Z: flights 73, 68.6 h, xc 75% ✓; monthly series Dec 2025–Nov 2026 = 23 flights ✓ |
| Ownership | 7 owners on record; current since Dec 21, 2025; previous 7 months (May 16 → Dec 21, 2025) | `faa_owner_spans` ✓ (recent three) |
| Before You Call | "Current owner for only 12 months — ask why it is being sold this soon"; "They list above the same-model market — expect negotiating room"; "This unit has sat longer than their typical sale — ask why" | shown as captured |
| Seller | usually +14.3% vs market (n=10); this listing +18.4%, 4.0 pts above their usual; typical sale 47 days (all aircraft) | report-computed dealer stats (as of 2026-12-01). Stock count "26" masked (our data: 13 active tails under this name) |
| Airworthiness | 12 ADs matched by serial; 95-26-16 R1 alternate air door cotter pin every 10 h | report schedule model (one AD does not apply, see REPORT_ISSUES) |
| Operating cost (120 h/yr) | **$23,672/yr, $197/h** | shown as captured |
| Cost per mile | $1.23/nm, same as the market average; 883 h SMOH, 1,117 h to TBO | 2,000 − 883 = 1,117 ✓ |
| Service problems | this aircraft: 0 | `sdr_reports` ✓ |

## Offer logic (on air, grounded only in report figures; never called advice)
Value $143,500 → ask $169,900 (+18.4%) → report ceiling $161,000 → report's low opening offer **$132,000** → 158 days vs a typical 39 (4×), dealer usually lists ~14% above the market → an opening near **$132,000** is supported by the report, subject to the repair records for the damage history, complete logbooks and a clean title.

## Queries (Supabase, 2026-12-07)
```sql
-- candidates
with l as (select * from aircraft_listings where make ilike '%mooney%' and (model ilike '%M20J%' or model ilike '%M20K%' ...) and registration ~ '^N[0-9]'
  and asking_price_usd>30000 and last_seen_at > now()-interval '6 days' and is_active),
h as (select listing_id, count(*) filter (where new_price < old_price and change_pct>-40) cuts, count(*) filter (where new_price>old_price) ups
  from aircraft_price_history group by listing_id)
select ... from l left join h using(listing_id) order by h.cuts desc nulls last, days desc;
-- 1975-1981 M20J 201 group, merged by tail (MSE, Missile, Bullet, 205 excluded)
with g as (select * from aircraft_listings where make ilike '%mooney%' and model ilike 'M20J%' and model not ilike '%MSE%' and model not ilike '%missile%'
  and model not ilike '%bullet%' and model not ilike '%205%' and year between 1975 and 1981 and registration ~ '^N[0-9]' and asking_price_usd>40000)
select upper(registration), max(year), max(total_time_airframe), min(created_at)::date, max(last_seen_at)::date,
  (array_agg(asking_price_usd order by last_seen_at desc))[1] cur, (array_agg(coalesce(original_asking_price_usd::numeric,asking_price_usd) order by created_at))[1] first_ask
from g group by upper(registration);
-- ownership spans
select n_number, registrant_type, state, cert_issue_date from faa_owner_spans where mfr_mdl_code='5870219' and serial_norm='240631';
```
