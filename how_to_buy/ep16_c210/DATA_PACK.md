# How to Buy a Cessna 210 — Episode 16 — DATA PACK

- Slot: Wednesday 2026-12-30 16:00:00Z (11:00 Eastern). Built 2026-12-28 (scheduled cloud run, no Mac).
- Model choice: TARGET SEGMENT (single-engine piston) + Cirrus-first complete (Ep10–12) + Mooney (Ep13) + PA-46 piston (Ep14) + PA-32 (Ep15) done; Diamond DA40 skipped while the DA40 NG episode covers it → next in rotation **Cessna 210**. Chose a **Turbo 210L (T210L)** with the clearest offer story (see "Why this airplane").
- Comparison group: the report's valuation group, **Cessna T210L, model years 1969–1975** (7 comparables, sold and for sale). Every market statistic on air is for this group only and the episode says so.
- Format: PRODUCT DEMONSTRATION FIRST. Report/site frames ≈ 345 s of 491 s (≈ 70%).
- Opening doubt (price; Ep15 engine, Ep14 time on market): "You found this Cessna Turbo Centurion at $199,000. Is that the right price?" The doubt is on screen from 0.3 s; the VO asks it at 5.8 s.
- Supabase project `uiprgookspqnvyumkyse`. Latest listing scan: last_seen 2026-12-25 (this source). Listing sources stay out of every customer-facing surface.

## Why this airplane
Screen: active, priced, N-registered Cessna 210 ads seen in the last 5 days (all variants), ranked by real price cuts and days listed. Excluded: N8KR (28 cuts / 21 raises, price jitter), N210AK (used in a REPORT DEMO Short on 2026-12-15), pressurized P210s (kept the episode on the core 210). Five reports opened live (all unlocked) and checked against the listing rows:
- N7599N 1979 T210N, dealer, 4 cuts, −$35,000 — only $4,500 (2.6%) above value. Smaller offer gap.
- N6970N 1979 T210N, dealer cutting $5,000 every ~2 weeks (5 cuts) — 4.1% above value; good seller pattern but small gap.
- N3703Y 1963 210C, dealer, $21,775 above value — report shows 3 cuts vs 5 in the database (two listing ids); older airplane.
- N9720X 1962 210B, dealer, 22.1% above — only 3 comparables and the two groups differ by 57%; weak value support.
- **N37PB 1972/73 T210L — chosen.** Ask $199,000 vs value $172,300 (+$26,700, +15.5%), above even the report's "everything right" figure ($190,500); 145 days (longest in its group; typical sale 99); 2 cuts in December; engine 2,628 h since factory remanufacture; private seller; corporate owner since 1998; modern panel and TKS anti-ice (not priced by the report).

## Hero aircraft (verified row by row)
| Field | Value | Source |
|---|---|---|
| Tail | **N37PB** | `aircraft_listings` tap_2448381 (active, last seen 2026-12-25) |
| Model / year / serial | Cessna T210L Turbo Centurion; ad says **1973**; registry year_mfr **1972**, airworthiness 1972-12-27; s/n 21059737 | listing; `aircraft_master` 37PB (mfr_mdl_code 2073449) |
| Ask | **$199,000** | `asking_price_usd` |
| First ask | **$210,000** (2026-08-05) | `original_asking_price_usd`, price history |
| Hours | **6,571 h** airframe; engine **2,628 h SFRM** (since factory remanufacture); prop 423 h SOH | listing |
| Panel (ad) | Garmin GTN 750Xi, Garmin G5, Sandel SN3500 EHSI, S-TEC 55X with altitude preselect, GTX 345 (ADS-B in/out), Flight Stream 510, GDL 69; KX155, KN64 | `avionics_list` |
| Other equipment (ad) | CAV TKS "weeping wing" anti-ice; Hartzell 3-blade prop; dual alternators; fresh October 2026 annual | `listing_description`, `annual_due` |
| Damage (ad) | damage_history = false ("No Damage History") | listing |
| Accident record | **0** by tail, **0** by serial | `ntsb_accidents` |
| Service-difficulty reports on this aircraft | **0** | `sdr_reports` (tail and serial) |
| Seller | **Private** (a person; name masked), ad located in Washington | listing seller_type private |
| Registered owner | a **corporation** (name masked), type_registrant 3, certificate **1998-07-24**, status V, WA | `aircraft_master` |
| Liens | **0** conveyance documents | `conveyance_event` |
| Flight data | **88 flights** in 24 months (2025-01-09 → 2026-12-27), 3.7/month, 0.9 h legs, ~30 h/yr, "Moderate (Weekend Flyer)", coverage complete; fetched 2026-12-28 | `aircraft_flight_intel` ✓ matches report |
| Days listed | first seen 2026-08-05 → **144–145 days** (report shows both) | listing row |
| Share / partnership / auction | No | description checked |

## Price history (`aircraft_price_history`, listing tap_2448381)
| Date | From | To | Change |
|---|---|---|---|
| 2026-12-09 | $210,000 | $205,000 | −$5,000 (−2.4%) |
| 2026-12-21 | $205,000 | $199,000 | −$6,000 (−2.9%) |
- On air: two cuts, −$11,000 (about 5%), both in the last three weeks. Matches the report ✓.

## Report figures used on air (captured live 2026-12-28, capture exit 0, standing access, 53 sections)
| Section | Figure | Cross-check |
|---|---|---|
| Summary | Ask $199,000; value $172,300; "$26,700 above value"; accident record none (matched by serial); last sold Jul 1998, 28.4 yrs same owner; grade B+ | listing ✓, registry ✓, accidents 0 ✓ |
| Valuation | As advertised **$172,300**; low opening offer **$165,000**; most a buyer should pay **$172,300**; everything right **$190,500**; needs work **$154,000**; 7 comparables; ask 15.5% above | report-computed (line-by-line sums to $171,700 — REPORT_ISSUES 4) |
| Line by line | typical 1972 T210L $240,600 (538 engine h, 4,175 airframe h); engine −$51,800; airframe −$11,400; avionics −$8,600 | report-computed |
| Engine (grade card) | "2,628 hrs since factory remanufacture (SFRM) against a 1,700 hr TBO — overhaul reserve applies" | listing ✓ (TBO and engine model inconsistent across cards — REPORT_ISSUES 1) |
| What to ask the seller #1 | "The engine has 2,628 hours. Ask for compressions, oil analysis and the overhaul quote the seller has received." | listing ✓ |
| Where comparables are priced | sold last 3 months (5): $174,000, $210,000, $265,000, $289,500, $295,000 (last asks) | DB: N59173 $174,000 Dec, N5464V $210,000 Nov, N1633X $265,000 Dec, N720ge $289,500 Nov, N144WP $295,000 Dec ✓ |
| Competes with | N59258 1974, 115 h engine, asks $225,000, "as this aircraft" $176,100 | DB N59258 $225,000, 115 SMOH ✓ |
| Selling vs sitting | selling (2 sold within 90 days): engine 478 h; sitting: none over 120 days; this one 2,628 h, 144 days | report-computed; "only one for sale over 120 days" ✓ against DB group |
| Built from (sold, 6 months) | 99 days typical time to sell; 2 in 3 cut first; 16.2% average cut | our check: sold T210L with observed first day — 30, 53, 88, 118, 139, 184 days → median ≈ 103 (same order) |
| How long for sale | this 144 days; typical sold 99; typical for sale now 93 | listing ✓ |
| Listing history | listed Aug 5 at $210,000; cuts Dec 9, Dec 21; −$11,000 (−5.2%) | price history ✓ |
| Flight activity | 88 flights; 3.7/month; 0% local; last 3 months 5 flights / 1.5 h | flight intel ✓ |
| Ownership | 1 owner on record (from 1998; registry history from 2001); corporation; no security conveyance (window 2025-10-23 – 2026-12-23); no repossession | registry ✓, conveyance 0 ✓ |
| Before You Call | verify the registered owner matches the seller; title search + escrow; budget for an independent pre-buy; "private sellers often anchor high" | report text |
| Airworthiness | 15 applicable ADs; service problems on this aircraft 0 | sdr 0 ✓ |
| Operating cost (120 h/yr) | **$32,248/yr, $269/h** | shown as captured |
| Cost per mile note | "Engine at/near TBO — reserve shown assumes overhaul due now." | shown alone (rest of card not shown — REPORT_ISSUES 1) |

## Offer logic (on air, grounded only in report figures; never called advice)
Most a buyer should pay $172,300 → ask $199,000 (+$26,700, +15.5%) and above the report's everything-right figure ($190,500) → 144 days, longer than any similar airplane for sale → two cuts in December (−$11,000) → an opening near the report's **low opening offer, $165,000**, is supported by the report. Counterweight stated on air: the ad lists TKS wing ice protection and the line-by-line has no row for it, so expect the seller to raise it. "That is what the report supports. It is not advice."

## Queries (Supabase, 2026-12-28)
```sql
-- candidates (Cessna 210 family, last 5 days, priced, N-registered)
with l as (select listing_id, registration, year, make, model, asking_price_usd, original_asking_price_usd, created_at::date fs, last_seen_at::date ls, seller_type, (current_date - created_at::date) days
 from aircraft_listings where make ilike '%cessna%' and (model ilike any(array['%210%','%centurion%']))
 and registration ~ '^N[0-9]' and asking_price_usd>50000 and last_seen_at > now()-interval '5 days' and is_active),
h as (select listing_id, count(*) filter (where new_price < old_price and change_pct>-40) cuts, count(*) filter (where new_price>old_price) ups from aircraft_price_history group by listing_id)
select l.*, h.cuts, h.ups from l left join h using(listing_id) order by h.cuts desc nulls last, days desc;
-- price history: aircraft_price_history (recorded_at) for the candidates
-- hero checks: aircraft_listings (N37PB), aircraft_master (n_number '37PB'), ntsb_accidents (regis_no/n_number 37PB, acft_serial_no 21059737),
-- sdr_reports (n_number, aircraft_serial), conveyance_event (37PB), aircraft_flight_intel (N37PB)
-- T210L / Turbo 210 1969–1975 seen in the last 200 days, all statuses (for-sale group and ended ads)
```
