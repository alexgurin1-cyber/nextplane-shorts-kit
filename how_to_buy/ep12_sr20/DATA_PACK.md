# How to Buy a Cirrus SR20 — Episode 12 — DATA PACK

- Slot: Wednesday 2026-12-02 16:00:00Z (11:00 Eastern). Built 2026-11-30 (scheduled cloud run, no Mac).
- Model choice: CIRRUS FIRST (Alex 2026-11-16): SR22T (Ep10) → SR22 (Ep11) → **SR20** (this episode). Single-engine piston (target segment 2026-11-03).
- Generation: **G6** (built 2017–2023 per the report's specs card). Every comparison in the episode is G6 SR20 only (the report's valuation: "Cirrus SR20 family, G6 only, 2018-2020 (adjusted to 2019)").
- Format: PRODUCT DEMONSTRATION FIRST. Report/site frames on screen ≈ 343 s of 492 s (≈ 70%).
- Opening doubt (engine, rotated from Ep11's price doubt): "You found this 2019 Cirrus SR20 at $389,000. How much engine is left for the money?"
- Supabase project `uiprgookspqnvyumkyse`. Latest scrape: last_seen 2026-11-29 05:45Z. Listing sources are kept out of every customer-facing surface.
- Tails used in recent SR20 Shorts were avoided (N161KT, N213BA, N241LL, N471TT).

## Why this airplane
Screen: active, priced, N-registered SR20s seen in the last 6 days, ranked by real price cuts and days listed (query below). Shortlist:
- N984PG 2008 G3, 4 real cuts (−$75,000) — **excluded: ad says "Sale Pending"**.
- **N427LJ 2019 G6** — 2 real cuts (−$60,000, −13.4%), ~230 days, engine 1,890 h since new against a 2,000 h overhaul point (110 h left), flight data "Heavy (Commercial/Training)", two live ads that disagree ($389,000 vs $449,000). Chosen: the report most changes what a buyer would offer (engine time, use, stale second ad, 4× the dealer's typical time to sell).
- N665M 2022 G6 (3 cuts, −$60,000), N325VT 2022 G6 (2 cuts, 1,935 h) — fewer report findings.
- N161KT, N241LL, N471TT — used in recent Shorts.

## Hero aircraft (verified row by row)
| Field | Value | Source |
|---|---|---|
| Tail | **N427LJ** | `aircraft_listings` 240897223 (dealer ad) and tap_2438993 (second ad) — same serial 2513 |
| Model / year / serial | Cirrus SR20-G6, **2019**, s/n 2513 | listing; registry year_mfr 2019, airworthiness 2019-09-04 |
| Ask | **$389,000** (listing 240897223, last seen 2026-11-29) | `asking_price_usd` |
| Second live ad | **$449,000**, 1,830 h (tap_2438993, first seen 2026-07-04, last seen 2026-11-29) | report: "Live ads disagree on price" |
| First ask | **$449,000** (2026-04-14) | `aircraft_price_history` |
| Airframe / engine | **1,890 h** airframe; engine **1,890 h since new (SNEW)** | listing 240897223 |
| Engine | Lycoming IO-390-C3B6, 215 hp, overhaul point (TBO) 2,000 h → **110 h left** | report specs + cost per mile |
| Panel | Cirrus Perspective+ (Garmin), GFC 700 with ESP, synthetic vision, A/C | ad text; report specs |
| Damage | ad: no damage; accident record by tail: **0** | `ntsb_accidents` (n_number / regis_no) |
| Service-difficulty reports on this tail | **0** | `sdr_reports` |
| Seller | **Dealer** (large dealer, name masked), ad located Novato, CA | listing seller_type dealer |
| Registered owner | an **individual** (name masked), type_registrant 1, certificate **2022-12-19**, status V, expires 2029-12-31, Novato CA | `aircraft_master` |
| Liens | **0** conveyance documents in window 2025-10-23 → 2026-11-25 | `conveyance_event` (0 rows for tail) |
| Days listed | first seen 2026-04-14, last seen 2026-11-29 → **229 days** (report: "230 days", "More than 6 months") | listing row |
| Share / partnership / pending | No | description checked |

## Price history (`aircraft_price_history`, listing 240897223)
| Date | From | To | Note |
|---|---|---|---|
| 2026-06-10 / 06-11 | $449,000 → $300,000 → $449,000 | | one-day jitter, reversed next day — **ignored** (the report wrongly counts it; see REPORT_ISSUES) |
| 2026-07-11 | $449,000 | $439,000 | −$10,000 (−2.2%) |
| 2026-08-07 | $439,000 | $389,000 | −$50,000 (−11.4%) |
- Total −$60,000 (−13.4%), **2 real cuts**; no change since 2026-08-07. On air: two cuts, built as a panel card (the report's "3 cuts / largest 33.2%" tile and chart are not shown).

## Report figures used on air (captured live 2026-11-30 ~10:00 UTC, capture exit 0, standing access)
| Section | Figure | Cross-check |
|---|---|---|
| Price (summary) | Ask $389,000; value $404,719 "adjusted for its hours"; $15,719 below value | listing ✓; value is report-computed |
| Valuation | Aggressive **$386,000** ("a low opening offer", 2 of 21 at/below); Most likely **$404,719**; Conservative **$431,000** ("the most a buyer should pay", 8 of 21); 13 for sale + 8 ended ads (90 days); G6 only 2018–2020; confidence High 88% | Our 2018–2020 G6 active set: 16 tails; the report's 10 visible for-sale bars match our rows (N643LV $375,000 −$44,000; N627CN $385,000 −$14,000; N311FP $395,000 −$20,000; N56VG $399,900 −$10,000; N714GM $424,900; N321DT $434,000 −$16,000; N309FB $444,900 −$5,000; N898TX $445,000 −$15,000; N12ZG $449,900 −$10,000). N190CT $409,000 shown as "no price cut" (our data: first $419,900). Ended-ad bars match N248JS, N189WM, N593EH, N20TT, N908CB, N226KM, N43JM. |
| Value adjustments | Airframe −$5,559 (+388 h vs comp avg 1,502); Engine −$23,887 (+735 h vs comp avg 1,155); net −$29,446 | report-computed |
| Cost per mile | $4.61/nm this aircraft (110 h to TBO) vs $1.61/nm comparables; TBO 2,000 h | 2,000 − 1,890 = 110 ✓ |
| Flight activity (24 mo) | **463 flights, 208.7 h, 19.3/month, 0.5 h avg, 31 airports, 47% local**; home base NOT; "Heavy (Commercial/Training)"; mission profile "Training" (60%, heuristic) | `aircraft_flight_intel` (fetched 2026-11-30 17:56Z): flights_total 463, per_month 19.3, local 47% ✓; monthly series sums to **432 flights / 208.8 h** = the "last 24 months" row (463 vs 432 inconsistency logged) |
| Flight hours by period | last 3 mo 44 flights / 22.8 h; last 12 mo 150 / 81.7 h | monthly series ✓ (Sep–Nov 2026: 13+18+13 = 44 flights; 7.9+6.3+8.6 = 22.8 h) |
| Listing history | first seen $449,000; −$60,000 (−13.4%); live ads disagree ($389,000 vs $449,000) | price history ✓ |
| Time to Sell (G6) | 41 for sale; median 73 days to sale (28 sales); 63.4% have cut; average cut 6.1% ($30,181) | Our check: 41 active G6 tails ✓; 28 of 41 (68%) cut ≥1% (close); typical cut $25,000 (5.1%); ended G6 ads stayed a median 105 days (lower bound; a different measure from "days to sale", not shown) |
| Seller (this listing vs their usual) | asking −3.9% vs expected $404,719; dealer usual −2.6% vs market ("in line"); 230 days vs their typical sale 58 days (all aircraft) | report-computed dealer stats (as of 2026-11-01), not independently reproducible; stock counts ("436 in stock", "50 other SR20 family") NOT used — our count: 218 active ads under this dealer name, 27 SR20 tails — masked on screen |
| Before You Call | "This unit has sat longer than their typical sale — ask why." | shown as captured (stock-count bullet masked) |
| Ownership | individual owner since Dec 19, 2022; CA; no security conveyance indexed 2025-10-23 → 2026-11-25 | registry ✓, conveyance 0 ✓ |
| Airworthiness | AD 2024-24-11 upper power lever inspection every 110 h (visual + fluorescent penetrant); CAPS 10-year repack $15,000 flagged | report schedule model |
| Operating cost (120 h/yr) | **$30,392/yr, $253/h**; engine overhaul accrual $2,709 | shown as captured |
| Service problems | 0 on this aircraft | `sdr_reports` ✓ |

## G6 SR20 group (questions: "What do G6s near their overhaul ask?" and "Is that normal for a G6?") — G6 SR20 ONLY
All N-registered SR20 G6 tails NextPlane tracked since 2026-04-13, merged by tail across sources (`src/cohort.py`). Excluded: N433KA ($145,000/$180,000 placeholder prices), N8112TR (duplicate typo of N812TR), N609SA ($300,000 one-scan jitter). **n = 96 tails, 41 active.**
- Days listed: N427LJ 229 days = **4th longest of the 41 for sale**.
- 2018–2020 G6s for sale now with the **original engine past 1,700 h**: N643LV 2020 2,375 h $375,000; N627CN 2019 1,799 h $385,000; **N427LJ 2019 1,890 h $389,000**; N311FP 2018 2,470 h $395,000; N56VG 2020 1,705 h $399,900; N190CT 2018 1,850 h $409,000; N325SL 2019 1,775 h $415,000 → asks **$375,000–$415,000**, typical **$395,000**.
- 2018–2020 G6 ads (Jul–Nov 2026) with a **freshly overhauled engine (≤150 h)**: N593EH 2018 125 h SOH $458,900; N908CB 2019 51 h SOH $484,900; N226KM 2020 0 h SOH $499,000 → typical **$484,900**, despite 2,088–2,230 h airframes. Asking prices, not sale prices.

## Offer logic (on air, grounded only in report figures; never called advice)
Most likely $404,719 (already adjusted −$23,887 for engine time) → ask $389,000 → G6s with 1,700+ engine hours ask $375,000–$415,000, so the ask already reflects the engine (fair, not a bargain) → the report's own low opening offer is **$386,000** → seller has waited ≈230 days vs the dealer's typical 58, no cut since 2026-08-07 → opening near **$386,000**, subject to today's engine hours (it is still flying ≈ 8 h a month), an engine check at the pre-buy inspection, and a clean title. Negotiate from $389,000, not the stale $449,000 ad.

## Queries (Supabase, 2026-11-30)
```sql
-- candidates
with l as (select * from aircraft_listings where make ilike '%cirrus%' and model ilike '%SR20%' and registration ~ '^N[0-9]'
  and asking_price_usd>50000 and last_seen_at > now()-interval '6 days' and is_active),
h as (select listing_id, count(*) filter (where new_price < old_price and change_pct>-40) cuts, count(*) filter (where new_price>old_price) ups
  from aircraft_price_history group by listing_id)
select l.registration,l.year,l.generation,l.asking_price_usd,l.original_asking_price_usd,l.total_time_airframe,l.engine_time_smoh,
  l.seller_type,l.created_at::date,(l.last_seen_at::date-l.created_at::date) days,h.cuts,h.ups from l left join h using(listing_id)
order by h.cuts desc nulls last, days desc;
-- G6 cohort (merged by tail)
with g as (select * from aircraft_listings where make ilike '%cirrus%' and (model ilike 'SR20-G6%' or (model ilike 'SR20%' and generation='G6'))
  and registration ~ '^N[0-9]' and asking_price_usd>100000)
select registration, max(year), max(total_time_airframe), max(engine_time_smoh), string_agg(distinct engine_time_label,'/'),
  min(created_at)::date, max(last_seen_at)::date, (array_agg(asking_price_usd order by last_seen_at desc))[1],
  (array_agg(coalesce(original_asking_price_usd::numeric,asking_price_usd) order by created_at))[1]
from g group by registration;
```
