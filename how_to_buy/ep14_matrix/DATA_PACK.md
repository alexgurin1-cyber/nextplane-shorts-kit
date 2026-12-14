# How to Buy a Piper Matrix — Episode 14 — DATA PACK

- Slot: Wednesday 2026-12-16 16:00:00Z (11:00 Eastern). Built 2026-12-14 (scheduled cloud run, no Mac).
- Model choice: TARGET SEGMENT (single-engine piston) + CIRRUS FIRST complete (Ep10–12) + Mooney done (Ep13) → next in rotation **Piper PA-46 Malibu / Mirage / Matrix (piston)**. Chose the **Matrix (PA46R-350T)**: a distinct, unpressurized piston variant with its own clean comparison group, and the hero with the strongest offer story. The pressurized Mirage overlaps the M350 (Ep4).
- Comparison group: the report's valuation group, **Piper Matrix, model years 2008–2014** (8 comparables; 11 for sale). Every market statistic on air is for this group only and the episode says so.
- Format: PRODUCT DEMONSTRATION FIRST. Report/site frames on screen ≈ 330 s of 476 s (≈ 69%).
- Opening doubt (time on market; Ep13 price, Ep12 engine): "You found this 2011 Piper Matrix at $625,000. How long has it been for sale, and why?"
- Supabase project `uiprgookspqnvyumkyse`. Latest listing scan: last_seen 2026-12-13 05:26Z. Listing sources stay out of every customer-facing surface.

## Why this airplane
Screen: active, priced, N-registered piston PA-46 ads (turboprop M-Class excluded) seen in the last 5 days, ranked by real price cuts and days listed; the top five were opened in the live report (text scan, all unlocked) and compared.
- N888CA 1984 Malibu — 16 cuts / 12 raises: price jitter, excluded.
- N6093E 2010 Matrix — $43,500 above value, 3 cuts, 241 days; no damage, fewer findings.
- N776KR 2008 Matrix — $36,200 above value, 151 days.
- N4167A 2000 Mirage — only $15,900 above; report says no close comparables (rough estimate).
- N5XC 2012 Mirage — $65,600 above, 3 owners in 5 years; Mirage group overlaps the M350 episode.
- **N7734A 2011 Matrix — chosen.** Ask **11.2% above** the report's value ($625,000 vs $562,000), above the report's ceiling ($562,000); at least 239 days for sale vs a typical 88; 3 cuts (−$54,000) with two in the last five weeks; ad opens "Must sell before the end of 2026"; ad flags hail damage; not flown in 12 months; dealer cuts on half its listings.

## Hero aircraft (verified row by row)
| Field | Value | Source |
|---|---|---|
| Tail | **N7734A** | `aircraft_listings` 250662685 |
| Model / year / serial | Piper PA46R-350T Matrix, **2011**, s/n 4692162 | listing; registry year_mfr 2011, airworthiness 2011-04-20, mfr_mdl_code 7104610 |
| Ask | **$625,000** (last seen 2026-12-13) | `asking_price_usd` |
| First ask | **$679,000** (2026-04-18) | `original_asking_price_usd`, price history |
| Hours | **730 h** airframe; engine **730 h since new** (SNEW); prop 730 h | listing |
| Engine | Lycoming TIO-540-AE2A, 350 hp, TBO 2,000 h → **1,270 h left** | report specs / cost per mile |
| Panel (ad) | Garmin G1000 MFD and comms, GFC 700 IFCS autopilot / flight director, WX-500 Stormscope, ChartView, KTA-870 TCAS, TAWS-B; no WAAS named | `avionics_summary` |
| Annual (ad) | "just finishing annual inspection and should be flying no later than November 27th due to parts delay"; report line: current to November 2027 | listing `annual_due`; report |
| Damage (ad) | damage_history = true: "Various hail depressions from passing storm while tied down." | `damage_notes` |
| Ad first line | "Must sell before the end of 2026." | `listing_description` |
| Accident record by serial | **0**. By tail alone: 1 row = 1998 Bell 206B (ev 20001211X09841, s/n 1768), a different aircraft | `ntsb_accidents` |
| Service-difficulty reports on this tail | **0** | `sdr_reports` |
| Seller | **Dealer** (name masked), ad located Sanford, NC | listing seller_type dealer |
| Registered owner | an **individual** (name masked), type_registrant 1, certificate **2018-09-08**, status V, NC | `aircraft_master` |
| Prior owner | an LLC, 2011-06-08 → 2018-09-08 (as the report states; `faa_owner_spans` has no rows for this serial) | report |
| Liens | **0** conveyance documents | `conveyance_event` (0 rows) |
| Flight data | **7 flights, 14.2 h** in 24 months; monthly 2025-03: 5, 2025-11: 2; 0 in the last 12 months; usage "Inactive (not flown in 12 months)"; 100% cross-country; coverage complete; fetched 2026-12-14 17:56Z | `aircraft_flight_intel` ✓ matches report |
| Days listed | first seen 2026-04-18 → **at least 239 days** (report) | listing row |
| Share / partnership / auction | No | description checked |

## Price history (`aircraft_price_history`, listing 250662685)
| Date | From | To | Note |
|---|---|---|---|
| 2026-05-01 | $679,000 | $665,000 | −$14,000 (−2.1%) |
| 2026-06-02 | $665,000 | $659,000 | −$6,000 (−0.9%) — under 1%, hidden by the report's noise rule |
| 2026-11-13 | $659,000 | $635,000 | −$24,000 (−3.6%) |
| 2026-12-07 | $635,000 | $625,000 | −$10,000 (−1.6%) |
- On air: three cuts (the report's count), −$54,000 (−8.0%) in all; two of the three in the last five weeks.

## Report figures used on air (captured live 2026-12-14, capture exit 0, standing access)
| Section | Figure | Cross-check |
|---|---|---|
| Summary | Ask $625,000; value $562,000; "$63,000 above value"; accident record none (matched by serial); owner individual since Sep 8, 2018 (8.3 yrs); grade A (for: no accident record, engine life remaining, long ownership); use type Inactive (not flown in 12 months) | listing ✓, registry ✓, accidents by serial 0 ✓, flights ✓ |
| Valuation | As advertised **$562,000**; low opening offer **$524,900**; most a buyer should pay **$562,000**; everything right $618,400; needs work $505,600; 8 comparables; ask 11.2% above | report-computed (see REPORT_ISSUES 1) |
| Line by line (two rows only) | avionics −$43,100 ("no WAAS GPS in the ad"); damage history −$33,100 | report-computed (REPORT_ISSUES 1, 2) |
| Selling vs sitting | selling: 2 sold within 90 days, typical 43 days, none cut; sitting: 5 over 120 days, typical 194 days, 6 in 10 cut; this one at least 239 days, 11.2% above | report-computed |
| Time to sell (Matrix 2008–2014) | **11** for sale; **88 days** median sale (few aircraft — guide); **36.4%** have cut; **7.4%** average cut | our check: 11 tails for sale ✓; ended ads in last 6 months N570HP 93 d, N529HC 89 d, N724KB 88 d, N885MM 17 d, N898PW 106 d → median 89 d ✓ |
| Listing history | first seen Apr 18 at $679,000; cuts May 1, Nov 13, Dec 7; −$54,000 (−8.0%) | price history ✓ (REPORT_ISSUES 5) |
| Flight activity | 7 flights, 14.2 h in 24 months; last 12 months 0 | flight intel ✓ |
| Ownership | 2 owners on record; current 8 yr 3 mo; LLC Jun 2011 – Sep 2018; no security conveyance (window 2025-10-23 – 2026-12-11); no repossession | registry ✓, conveyance 0 ✓ |
| Seller | small dealer; only Matrix seen from them; price cuts on 50% of current stock; typical sale (all aircraft) 116 days; Before You Call: "They cut the price on 50% of their listings — ask whether this price is firm"; "This unit has sat longer than their typical sale — ask why" | report-computed dealer stats (as of 2026-12-01) |
| Airworthiness | 5 applicable ADs, 4 depend on installed parts; service problems on this aircraft 0 | sdr 0 ✓ (REPORT_ISSUES 8) |
| Operating cost (120 h/yr) | **$38,442/yr, $320/h** | shown as captured |
| Engine | 730 h since new, 1,270 h to TBO | 2,000 − 730 = 1,270 ✓ |

## Offer logic (on air, grounded only in report figures; never called advice)
Most a buyer should pay $562,000 → ask $625,000 (+$63,000, +11.2%) → at least 239 days vs a typical 88 (almost 3×) → 3 cuts, −$54,000, two in the last five weeks → ad: "Must sell before the end of 2026" → dealer cuts on half its listings → an opening near the report's **low opening offer, $524,900 (about $525,000)**, is supported by the report, subject to the hail repair records, proof of the WAAS GPS (which would raise the value), and a pre-buy inspection of an engine that has not flown in a year. "That is what the report supports. It is not advice."

## Queries (Supabase, 2026-12-14)
```sql
-- candidates (piston PA-46, turboprop M-Class excluded)
with l as (select listing_id, registration, year, model, asking_price_usd, original_asking_price_usd, created_at::date fs, pa46_group(make,model) grp, ...
  from aircraft_listings where make ilike '%piper%' and model ilike any(array['%PA-46%','%PA46%','%malibu%','%mirage%','%matrix%'])
  and registration ~ '^N[0-9]' and asking_price_usd>100000 and last_seen_at > now()-interval '5 days' and is_active),
h as (select listing_id, count(*) filter (where new_price < old_price and change_pct>-40) cuts, count(*) filter (where new_price>old_price) ups
  from aircraft_price_history group by listing_id)
select l.*, h.cuts, h.ups from l left join h using(listing_id) where coalesce(grp,'x') <> 'M-CLASS-TP'
  and model !~* '(M500|M600|M700|meridian|jetprop|500TP|600)' order by h.cuts desc nulls last, days desc;
-- Matrix 2008-2014 for sale now, merged by tail
select distinct on (registration) registration, year, asking_price_usd ... from aircraft_listings
 where make ilike '%piper%' and (model ilike '%matrix%' or pa46_group(make,model)='MATRIX') and year between 2008 and 2014
 and registration ~ '^N[0-9]' and asking_price_usd>100000 and is_active and last_seen_at > now()-interval '4 days' order by registration, created_at;
-- ended Matrix ads (status sold) for the time-to-sell check
select registration, year, asking_price_usd, created_at::date, last_seen_at::date, sold_date, status from aircraft_listings
 where make ilike '%piper%' and (model ilike '%matrix%' or pa46_group(make,model)='MATRIX') and year between 2008 and 2014 and status<>'active';
-- hero checks: aircraft_master (n_number '7734A'), ntsb_accidents (n_number / regis_no / acft_serial_no), sdr_reports, conveyance_event,
-- faa_owner_spans (serial 4692162), aircraft_flight_intel (N7734A), aircraft_price_history (listing 250662685)
```
