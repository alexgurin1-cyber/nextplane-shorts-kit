# SELLER STRATEGY — DEALER, sdl_arrow (run 2026-12-08, post day Tue 2026-12-15 17:00Z)

Slot: `np_buffer.py freeday` -> Sat 12-12 (DIRECTOR slot, not today/tomorrow: skipped); `freeday 2026-12-13` -> Tue 12-15
(7 days out, inside the limit; 6 posts per channel queued). Lane Tue = ONE AIRPLANE, ONE FINDING. Last seller clip was
sow_v35b (OWNER) -> DEALER.

Dealer (name withheld): dealer_id 1b741924-1c8f-41ee-a8f9-a7eb98e747e7.
`select * from dealer_stats_monthly where snapshot_month='2026-12-01' and dealer_id='1b741924-...'`
- first_listing_seen 2026-04-14 · listings_total 43 · sold_total 20 · active_now 23
- avg_pct_vs_market +11.77 (scored_listings 15) · pct_with_price_cut 47.8 · median_dom_sold 75.5
- Type: STARTS HIGH THEN CUTS (>= +10%, cuts >= 40%). Not the pilot dealer (b6501071…, N735AB; pilot posted 2026-11-15,
  inside eight weeks, rejected) and not sdl_f33a's dealer (0254176e…).

Typical US dealer, snapshot 2026-12-01: median avg_pct_vs_market over scored_listings >= 5 = +2.84% (n=53); median
pct_with_price_cut same set = 25% ("1 in 4"); median median_dom_sold over sold_total >= 5 = 60.5 days (n=250).
On screen: +12% vs +3%, 1 IN 2 vs 1 IN 4, 76 DAYS vs 61 DAYS (75.5 and 60.5 rounded half up).

Example airplane (tail, price, dealer NOT shown): N6999J 1976 Piper Arrow II PA-28R-200, serial 28R-7635373
(aircraft_master: year 1976, same serial). Dealer ad 259701799, created 2026-08-25, last_seen 2026-12-07, active.
aircraft_price_history: 2026-09-25 $139,900 -> $134,900; 2026-10-09 -> $129,900; 2026-11-07 -> $119,900 (3 cuts, no reverts).
Second ad of the same dealer, same serial: tap_2459712 ($139,900, no recorded cut, last_seen 2026-12-05).
"Three cuts since September" stays true on the post day.

Rejected: PRICES TO SELL dealer 7aa40062… (mostly vintage types; its example airplanes either uncut or cut three times,
which contradicts the type); VOLUME dealer 7d8aa463… (no asking prices, median 4 days to sell looks like scan artifacts).

VO: "Do you know the selling strategy of the dealer behind this airplane?" / "This one asks twelve percent over market,
then cuts half. This Arrow: three cuts since September." / "Before you call the broker, find out their strategy at NextPlane dot U S."
SPEED 1.1 -> 14.5 s, -13.5 LUFS.
Photos: G-BHGY Piper PA-28R Arrow II (simon butler, CC BY 2.0, flickr 53196111134), G-IOCJ PA-28R-200 (Steve Knight,
CC BY 2.0, flickr 51493936745) — registrations pixelated (blur_reg.py --strong).
Buffer: tt 6b181c0a3ae66cad92860866, ig 6b181c0ae143fde44f2ad0e8, due 2026-12-15T17:00Z.
