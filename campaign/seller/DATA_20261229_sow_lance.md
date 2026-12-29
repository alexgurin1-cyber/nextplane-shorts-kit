# SELLER STRATEGY — OWNER `sow_lance` (run 2026-12-29, post day Tue 2027-01-05 17:00Z, TikTok + Instagram)

POST DAY: `np_buffer.py freeday` -> Sat 2027-01-02 (Director slot, not today/tomorrow: skipped); `freeday 2027-01-03` -> Tue 01-05
(6 posts per channel queued). Lane ONE AIRPLANE, ONE FINDING; last SELLER STRATEGY was DEALER (sdl_c182t), so OWNER.

Example airplane (never shown or said on screen): N305VP, 1977 Piper PA-32R-300 Lance (straight tail), s/n 32R-7780321.

All three owner tests (RUNBOOK §1b), queried 2026-12-29:
1. Ad `tap_2458443`: status active, last_seen_at 2026-12-29, seller_type `private`, US N-number, asking $165,000, no
   share/partnership/SOLD wording. Only ad for this tail and serial.
2. aircraft_master 305VP: serial 32R-7780321 (matches ad), type_registrant 1 (individual), status V; registrant name holds 1 aircraft.
3. The ad's seller_name appears on 1 listing / 1 tail in aircraft_listings.

Price history (aircraft_price_history, tap_2458443; first seen 2026-07-21 at $210,000 = original_asking_price_usd):
| date | price | change |
|---|---|---|
| 2026-07-21 (first seen) | $210,000 | — |
| 2026-08-01 | $195,000 | −$15,000 |
| 2026-08-17 | $175,000 | −$20,000 |
| 2026-08-25 | $165,000 | −$10,000 |
Total −$45,000 (−21.4%), 3 cuts in August, no change since, no increases.

Script (SPEED 1.1, 14.1 s): b1 "Do you know the selling strategy of the owner behind this airplane?" b2 "A private owner, no other
airplane for sale this year. Three cuts in August, forty-five thousand off." b3 "Before you call, find out their strategy at
NextPlane dot U S."

Candidate query: active private piston_single ads, last seen <= 4 days, >= 2 cuts, no raises, joined to aircraft_master
(registrant name count = 1) and seller_name tail count (2026) = 1. Rejected: N907WK 2009 182T (LLC, but its second ad is
seller_type dealer); co-owned (type 4) and corporate (type 3) registrants; N1016W V35B (V35 used twice in December).
Spares: N3615L 1966 172G (individual, 3 cuts Nov 9 – Dec 25, $119,900 -> $90,000), N6784N 1968 M20C (5 cuts),
N8420R 1966 Cherokee 140 (3 cuts), N34602 1973 177B (3 cuts), N8260Y 1980 Warrior II (LLC, 2 cuts).

Photos (model photos, not the ad's; registration "SLP", operator logo and tail stars pixelated with blur_reg.py --strong):
- hook: "True South Piper PA-32R-300 ZK-SLP" by Ev Brown, CC BY 2.0, https://www.flickr.com/photos/130994353@N04/44809423114
- backdrop: same series, https://www.flickr.com/photos/130994353@N04/44824079684
`photos.flickr_page("PA-32R-300")` found them; "Piper Lance" returns mostly non-aviation results.

Buffer: tt 6b33cb402a68e87cc65f09b4, ig 6b33cb43929979eff749ec24, due 2027-01-05T17:00:00Z.
Video: https://uiprgookspqnvyumkyse.supabase.co/storage/v1/object/public/rendered_videos/social/s15_sow_lance_20261229.mp4
QA: 1080x1920, 14.07 s, 48 kHz, -14.0 LUFS; frames checked (hook, chips, step chart, -$45,000 box, stamp, lookup, end card).
