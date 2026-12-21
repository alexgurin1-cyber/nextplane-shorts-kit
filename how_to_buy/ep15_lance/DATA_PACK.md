# How to Buy a Piper Lance — Episode 15 — DATA PACK

- Slot: Wednesday 2026-12-23 16:00:00Z (11:00 Eastern). Built 2026-12-21 (scheduled cloud run, no Mac).
- Model choice: TARGET SEGMENT (single-engine piston) + CIRRUS FIRST complete (Ep10–12) + Mooney done (Ep13) + PA-46 piston done (Ep14); Diamond DA40 skipped while the DA40 NG episode covers it → next in rotation **Piper PA-32 Saratoga / Lance**. Chose the **Turbo Lance II (PA-32RT-300T)**: the hero with the clearest offer story and an internally consistent report (see "Why this airplane").
- Comparison group: the report's valuation group, **Piper Lance II, model years 1975–1981** (12 comparables; 10 for sale including this one). Every market statistic on air is for this group only and the episode says so.
- Format: PRODUCT DEMONSTRATION FIRST. Report/site frames on screen ≈ 344 s of 485 s in the full report beats (≈ 71%), ≈ 77% counting the specification card shown in the opening and the "which PA-32" beat.
- Opening doubt (engine; Ep14 time on market, Ep13 price, Ep12 engine): "You found this 1978 Piper Turbo Lance at $105,000. How much engine is left for the money?"
- Supabase project `uiprgookspqnvyumkyse`. Latest listing scan: last_seen 2026-12-21. Listing sources stay out of every customer-facing surface.

## Why this airplane
Screen: active, priced, N-registered PA-32 ads (Cherokee Six / Lance / Saratoga) seen in the last 5 days, ranked by real price cuts and days listed; N446SE (36 cuts / 36 raises, price jitter) excluded; N401BP and N41AL excluded (already used in REPORT DEMO Shorts). The top six were opened in the live report (text scan, all unlocked) and checked against the listing rows.
- N4167N 2000 Saratoga II TC — ask 15% above value, at least 245 days, 5 cuts, owner for 7 months. **Rejected:** the report's avionics line deducts −$29,600 for "No glass panel" while the ad lists a Garmin G500 PFD/MFD fed by a 530W/430W; the value is materially understated, so the offer story would rest on a wrong figure. Logged in REPORT_ISSUES.
- N834HP 2006 Saratoga II TC — 3.8% above, 5 cuts, 177 days; owner of 3 months. Smaller offer gap.
- N164J 1980 Turbo Saratoga SP — accident under an earlier N-number; only 3.6% above; ad lists a 430W while the line reads "No glass panel, WAAS GPS" (ambiguous).
- N1040H 1977 Lance — 3.7% above; dealer "prices below market and sells fast".
- **N318PK 1978 Turbo Lance II — chosen.** Ask 6.5% above the report's value ($105,000 vs $98,600); engine 1,723 h since overhaul against an 1,800 h overhaul time (about 77 h left; the ad says the same); 4 cuts, −$55,000 (−34.4%) in 214 days vs a typical 75; no tracked flights in 24 months; the dealer has cut the price on 100% of its listings and its typical sale is 23 days; registered to a trustee. Report figures used on air all check against the database.

## Hero aircraft (verified row by row)
| Field | Value | Source |
|---|---|---|
| Tail | **N318PK** | `aircraft_listings` tap_2456085 |
| Model / year / serial | Piper PA-32RT-300T Turbo Lance II, **1978**, s/n 32R-7887037 | listing; registry year_mfr 1978, airworthiness 1978-06-16, mfr_mdl_code 7103216 |
| Ask | **$105,000** (last seen 2026-12-21) | `asking_price_usd` |
| First ask | **$160,000** (2026-05-21) | `original_asking_price_usd`, price history |
| Hours | **3,346 h** airframe; engine **1,723 h since major overhaul**; prop 1,336 h | listing |
| Engine | Lycoming TIO-540-S1AD, 300 hp, overhaul time 1,800 h → **77 h left** | report specs; ad "TBO: 1,800 hrs (77 hours remaining)" |
| Engine history (ad) | last major overhaul 02/19/2010; top overhaul Aug 2020 (~530 h ago: six new cylinders, overhauled turbo); compressions 11/26/2025 72–76/80 | `listing_description` |
| Panel (ad) | Garmin GNS 430 (non-WAAS) with HSI, GPSmap 496 portable, Collins nav/com, ADF, DME, GTX 327, JPI EDM 700, Piper Altimatic IIIB autopilot with altitude hold and GPSS; ADS-B Out (uAvionix SkyBeacon) | `avionics_summary` |
| Damage (ad) | damage_history = false | listing |
| Accident record | **0** by tail, **0** by serial | `ntsb_accidents` |
| Service-difficulty reports on this aircraft | **0** | `sdr_reports` (tail and serial) |
| Seller | **Dealer** (name masked), ad located in Southern California | listing seller_type dealer |
| Registered owner | a **trustee** company (name masked), type_registrant 7 (LLC), certificate **2022-04-01**, status V, WY | `aircraft_master` |
| Liens | **0** conveyance documents | `conveyance_event` (0 rows) |
| Flight data | **0 flights** in 24 months; usage "Very Light / Inactive"; coverage complete; fetched 2026-12-21 | `aircraft_flight_intel` ✓ matches report |
| Days listed | first seen 2026-05-21 → **214 days** | listing row |
| Share / partnership / auction | No | description checked |

## Price history (`aircraft_price_history`, listing tap_2456085)
| Date | From | To | Change |
|---|---|---|---|
| 2026-06-29 | $160,000 | $145,000 | −$15,000 (−9.4%) |
| 2026-07-25 | $145,000 | $125,000 | −$20,000 (−13.8%) |
| 2026-11-21 | $125,000 | $115,000 | −$10,000 (−8.0%) |
| 2026-12-05 | $115,000 | $105,000 | −$10,000 (−8.7%) |
- On air: four cuts, −$55,000 (about a third of the first price); two of them in the last month. Matches the report ✓.

## Report figures used on air (captured live 2026-12-21, capture exit 0, standing access, 47 sections)
| Section | Figure | Cross-check |
|---|---|---|
| Summary | Ask $105,000; value $98,600; "$6,400 above value"; accident record none (matched by serial); last sold Apr 2022, 4.7 yrs same owner; grade B+ (for: no accident record, long ownership; against: engine near TBO, no tracked flights in 24 months) | listing ✓, registry ✓, accidents 0 ✓, flights 0 ✓ |
| Valuation | As advertised **$98,600**; low opening offer **$91,800**; most a buyer should pay **$98,600**; everything right **$128,200**; needs work (engine at overhaul) **$69,000**; 12 comparables; ask 6.5% above | report-computed (REPORT_ISSUES 2, 3) |
| Original specifications | Lycoming TIO-540-S1AD · 300 hp · TBO 1,800 h | ad states the same TBO ✓ |
| Maintenance program | engine overhaul every 1,800 h or 12 years (recommended) | ad: last major overhaul 2010 ✓ |
| What to ask the seller #1 | "The engine has 1,723 hours. Ask for compressions, oil analysis and the overhaul quote the seller has received." | listing ✓ |
| Where comparables are priced | for sale (9 others): $125,000 to $310,000; sold last 3 months: $134,900, $204,900, $349,000 → this ask is the lowest in the group | our for-sale list ✓ (all other Lance II tails ask ≥ $125,000) |
| Selling vs sitting | selling (3 sold within 90 days): engine 553 h, 41 days; sitting (6 over 120 days): engine 986 h, 218 days, all cut; this one 1,723 h, 214 days | report-computed |
| Time to sell (Lance II 1975–1981) | **10** for sale; **75 days** median sale from 6 sales (guide); **44.4%** have cut; **9.2%** average cut | our check: ended Lance II ads in 6 months — N541MV 35 d, N36693 66 d, N36716 77 d, N30173 92 d, N716SB 27 d, N772SD 175 d, N2220E 41 d → median ≈ 66 d (same order; REPORT_ISSUES 7) |
| How long for sale | this 214 days; typical sold 75; typical for sale now 191 | listing ✓ |
| Listing history | listed May 21 at $160,000; cuts Jun 29, Jul 25, Nov 21, Dec 5; −$55,000 (−34.4%) | price history ✓ |
| Flight activity | no tracked flights in 24 months ("either it has not flown, or it flies without a signal we can follow") | flight intel 0 ✓ |
| Ownership | 5 owners on record since Nov 1990; current registered to a trustee since Apr 1, 2022 ("the party behind the trust is not in the FAA record"); no security conveyance (window 2025-10-23 – 2026-12-17); no repossession | registry ✓, conveyance 0 ✓ (REPORT_ISSUES 10) |
| Seller | small dealer; only Lance II seen from them; price cuts on 100% of current inventory; typical sale (all aircraft) 23 days; Before You Call: "They cut the price on 100% of their listings — ask whether this price is firm" | report-computed dealer stats (as of 2026-12-01) |
| Airworthiness | 16 applicable ADs, 4 depend on installed parts; service problems on this aircraft 0 | sdr 0 ✓ (critical-item AD not shown — REPORT_ISSUES 4) |
| Operating cost (120 h/yr) | **$32,903/yr, $274/h** (engine overhaul accrual $4,200/yr) | shown as captured |
| Cost per mile note | "Engine at/near TBO — reserve shown assumes overhaul due now." | specs ✓ (rest of card not shown — REPORT_ISSUES 5) |

## Offer logic (on air, grounded only in report figures; never called advice)
Most a buyer should pay $98,600 → ask $105,000 (+$6,400, +6.5%) → 214 days vs a typical 75 (almost 3×) → 4 cuts, −$55,000, two in the last month → the dealer cuts the price on every listing → an opening near the report's **low opening offer, $91,800 (about $92,000)**, is supported by the report. If the pre-buy inspection says the engine needs overhaul now, price from the report's **needs-work figure, $69,000** (engine at overhaul). "That is what the report supports. It is not advice."

## Queries (Supabase, 2026-12-21)
```sql
-- candidates (PA-32 family, last 5 days, priced, N-registered)
with l as (select listing_id, registration, year, make, model, asking_price_usd, original_asking_price_usd, created_at::date fs, last_seen_at::date ls, seller_type, (current_date - created_at::date) days
 from aircraft_listings where make ilike '%piper%' and (model ilike any(array['%PA-32%','%PA32%','%saratoga%','%lance%','%cherokee six%','%six 300%']))
 and registration ~ '^N[0-9]' and asking_price_usd>50000 and last_seen_at > now()-interval '5 days' and is_active),
h as (select listing_id, count(*) filter (where new_price < old_price and change_pct>-40) cuts, count(*) filter (where new_price>old_price) ups from aircraft_price_history group by listing_id)
select l.*, h.cuts, h.ups from l left join h using(listing_id) order by h.cuts desc nulls last, days desc;
-- hero checks: aircraft_listings (registration N318PK, N4167N, N164J, N834HP), aircraft_price_history (tap_2456085), aircraft_master (n_number '318PK'),
-- ntsb_accidents (n_number/regis_no 318PK and acft_serial_no like '%7887037%'), sdr_reports, conveyance_event, faa_owner_spans (serial), aircraft_flight_intel (N318PK)
-- Lance / Lance II 1975–1981 for sale now (merged by tail) and ended ads in the last 6 months (status <> 'active')
```
