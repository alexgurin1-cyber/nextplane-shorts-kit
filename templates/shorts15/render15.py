#!/usr/bin/env python3
"""NextPlane 15-second vertical (TikTok / Instagram Reels) renderer.
Usage: render15.py <video> [worker nworkers]   video in {demo_*, sr20, a36, mirage, pa32, m20k, sr22t, a36cut, sr20g6, c172s, f33a, g36up, sr22tup, arrow3, a36eng, sr20bm, c182p, liq*, cuts_*, num_*}
       render15.py <video> info                 -> timeline JSON (used by gen_music.py / mux15.py)
Layout respects platform UI safe zones: text inside x 64..940, y 210..1440."""
import json, os, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
sys.path.insert(0, os.environ["KIT"] + "/lib")
from endcard import draw_endcard

ROOT = os.environ["WORK"]
KIT = os.environ["KIT"]
FD = f"{KIT}/fonts"; LOGO = f"{KIT}/assets/logo_for_dark_800.png"
W, H, FPS = 1080, 1920, 30
NAVY = (15, 42, 63); CYAN = (37, 197, 203); OFF = (246, 249, 250); WHITE = (255, 255, 255)
GREY = (160, 172, 182)

_F = {}
def F(name, size):
    k = (name, size)
    if k not in _F:
        _F[k] = ImageFont.truetype(f"{FD}/{name}", size)
    return _F[k]
BCB = lambda s: F("BarlowCondensed-Bold.ttf", s)
BCS = lambda s: F("BarlowCondensed-SemiBold.ttf", s)
SMB = lambda s: F("SpaceMono-Bold.ttf", s)
SMR = lambda s: F("SpaceMono-Regular.ttf", s)

def ease(p):
    p = min(max(p, 0.0), 1.0); return p * p * (3 - 2 * p)
def eout(p):
    p = min(max(p, 0.0), 1.0); return 1 - (1 - p) ** 3
def lerp(a, b, p): return a + (b - a) * p
def money(v): return "${:,.0f}".format(v)

# ---------------- timeline from VO ----------------
V = sys.argv[1]
# SELLER STRATEGY v4 clips (question hook + "find out their strategy" CTA): pilots dlr5/llc6, daily clips sdl_<x> (dealer) / sow_<x> (owner)
STRAT = V in ("dlr5", "llc6") or V.startswith(("sdl_", "sow_"))
VO = f"{ROOT}/vo"
BEATS = [f"{V}_b{i}" for i in (1, 2, 3)]
WD = {b: json.load(open(f"{VO}/{b}.json")) for b in BEATS}
GAP = {1: 0.30, 2: 1.20} if V.startswith("liq") else {1: 0.30, 2: 0.75} if V.startswith("demo_") else {1: 0.30, 2: 0.85}   # liq: room for the silent verdict word
OFFS = {}; t = 0.15
for i, b in enumerate(BEATS):
    OFFS[b] = t
    t += WD[b]["dur"] + GAP.get(i + 1, 0)
def wt(bi, wi, end=False):
    b = BEATS[bi - 1]; w = WD[b]["words"][wi]
    return OFFS[b] + (w["e"] if end else w["s"])
T_B2 = OFFS[BEATS[1]] - 0.12
T_LOOK = OFFS[BEATS[2]] - 0.70
_w3 = [w["w"] for w in WD[BEATS[2]]["words"]]
CTA0 = _w3.index("Before")                    # beat 3 may open with extra words ("Check yours." in liq clips)
CHK = next(i for i in range(CTA0, len(_w3)) if _w3[i].lower() in ("check", "find"))
if V in ("dlr4", "llc4") or STRAT: CHK = next(i for i in range(CHK, len(_w3)) if _w3[i].lower() == "at")
T_END = wt(3, CHK) - 0.12                    # "check the data at NextPlane.us"
TOTAL = max(OFFS[BEATS[2]] + WD[BEATS[2]]["dur"] + 0.75, T_END + (2.6 if STRAT else 2.95))
TOTAL = round(TOTAL * FPS) / FPS
NF = int(TOTAL * FPS)

# ---------------- captions ----------------
CAPS = {
 "sow_lance": [(1, "Do you know the selling strategy", 0, 5), (1, "of the owner behind this airplane?", 6, 11),
          (2, "A private owner,", 0, 2), (2, "no other airplane", 3, 5), (2, "for sale this year.", 6, 9),
          (2, "Three cuts in August,", 10, 13), (2, "$45,000 off.", 14, 16),
          (3, "Before you call,", 0, 2), (3, "find out their strategy", 3, 6)],
 "sow_c172a": [(1, "Do you know the selling strategy", 0, 5), (1, "of the owner behind this airplane?", 6, 11),
          (2, "A private owner,", 0, 2), (2, "no other airplane", 3, 5), (2, "for sale this year.", 6, 9),
          (2, "Six cuts since September,", 10, 13), (2, "$25,000 off.", 14, 16),
          (3, "Before you call,", 0, 2), (3, "find out their strategy", 3, 6)],
 "sow_v35b": [(1, "Do you know the selling strategy", 0, 5), (1, "of the owner behind this airplane?", 6, 11),
          (2, "A private owner,", 0, 2), (2, "no other airplane", 3, 5), (2, "for sale this year.", 6, 9),
          (2, "Two cuts in November,", 10, 13), (2, "$22,000 off.", 14, 16),
          (3, "Before you call,", 0, 2), (3, "find out their strategy", 3, 6)],
 "sdl_c182t": [(1, "Do you know the selling strategy", 0, 5), (1, "of the dealer behind this airplane?", 6, 11),
          (2, "Two in three of its ads", 0, 5), (2, "show no price.", 6, 8), (2, "They sell in five weeks.", 9, 13),
          (2, "This Skylane:", 14, 15), (2, "no price since May.", 16, 19),
          (3, "Before you call the broker,", 0, 4), (3, "find out their strategy", 5, 8)],
 "sdl_arrow": [(1, "Do you know the selling strategy", 0, 5), (1, "of the dealer behind this airplane?", 6, 11),
          (2, "This one asks", 0, 2), (2, "12% over market,", 3, 6), (2, "then cuts half.", 7, 9),
          (2, "This Arrow:", 10, 11), (2, "three cuts since September.", 12, 15),
          (3, "Before you call the broker,", 0, 4), (3, "find out their strategy", 5, 8)],
 "sdl_f33a": [(1, "Do you know the selling strategy", 0, 5), (1, "of the dealer behind this airplane?", 6, 11),
          (2, "This one asks", 0, 2), (2, "16% over market,", 3, 6), (2, "then cuts half.", 7, 9),
          (2, "This Bonanza:", 10, 11), (2, "five months, two cuts.", 12, 15),
          (3, "Before you call the broker,", 0, 4), (3, "find out their strategy", 5, 8)],
 "dlr5": [(1, "Do you know the selling strategy", 0, 5), (1, "of the dealer behind this airplane?", 6, 11),
          (2, "This one asks", 0, 2), (2, "a quarter above market", 3, 6), (2, "and rarely cuts.", 7, 9),
          (2, "This Skylane:", 10, 11), (2, "seven months, no cut.", 12, 15),
          (3, "Before you call the broker,", 0, 4), (3, "find out their strategy", 5, 8)],
 "llc6": [(1, "Do you know the selling strategy", 0, 5), (1, "of the owner behind this airplane?", 6, 11),
          (2, "One LLC, one airplane,", 0, 3), (2, "one ad all year.", 4, 7), (2, "Three cuts,", 8, 9), (2, "$30,000 off.", 10, 13),
          (3, "Before you call the seller,", 0, 4), (3, "find out their strategy", 5, 8)],
 "dlr3": [(1, "This dealer listed 29 airplanes", 0, 4), (1, "since April.", 5, 6),
          (2, "They usually ask", 0, 2), (2, "a quarter above market.", 3, 6), (2, "This Skylane:", 7, 8), (2, "seven months, no cut.", 9, 12)],
 "llc3": [(1, "One airplane listed all year.", 0, 4), (1, "Just an LLC selling its Skylane.", 5, 10),
          (2, "Three price cuts since June.", 0, 4), (2, "$30,000 off.", 5, 8)],
 "dlr182": [(1, "This Skylane has been for sale", 0, 5), (1, "seven months.", 6, 7), (1, "No price cut.", 8, 10),
            (2, "Its dealer usually asks", 0, 3), (2, "a quarter above market,", 4, 7), (2, "and cuts one airplane in seven.", 8, 13)],
 "llcf33": [(1, "This Bonanza is sold by an LLC", 0, 6), (1, "that owns just this one airplane.", 7, 12),
            (2, "Listed in April at $385,000.", 0, 8), (2, "Five cuts since.", 9, 11)],
 "a36eng": [(1, "Two A36 Bonanzas.", 0, 3), (1, "Both $349,000.", 4, 9),
            (2, "One is 17 years newer,", 0, 4), (2, "on its original engine.", 5, 8),
            (2, "The other has", 9, 11), (2, "a fresh overhaul.", 12, 14)],
 "sr20": [(1, "$354,900", 0, 2), (1, "for this Cirrus SR20", 3, 8),
          (2, "Twelve days ago,", 0, 2), (2, "same airplane, same hours:", 3, 6), (2, "$279,900", 7, 9)],
 "a36": [(1, "Two A36 Bonanzas.", 0, 2), (1, "Both $299,000.", 3, 5),
         (2, "One hasn't moved since April.", 0, 4), (2, "The other was $290,000 in August,", 5, 11),
         (2, "then went up.", 12, 14)],
 "mirage": [(1, "$550,000,", 0, 1), (1, "for the lowest-time Malibu Mirage on the market,", 2, 9),
            (1, "says the ad.", 10, 12), (2, "What it leaves out:", 0, 3), (2, "a 2020 NTSB report.", 4, 11),
            (2, "Substantial damage.", 12, 13)],
 "pa32": [(1, "$142,000", 0, 4), (1, "for this Piper Cherokee Six", 5, 9),
          (2, "In July, same seller, same hours:", 0, 5), (2, "$192,000", 6, 9),
          (2, "The new ad doesn't say.", 10, 14)],
 "m20k": [(1, "Two Mooney 231s.", 0, 3), (1, "Both $149,000.", 4, 9),
          (2, "One was cut twice.", 0, 3), (2, "The other has", 4, 6), (2, "a federal accident record", 7, 10),
          (2, "from 1984.", 11, 13)],
 "sr22t": [(1, "$798,900,", 0, 4), (1, "for a meticulously maintained", 5, 8),
           (1, "Cirrus SR22T, says the ad.", 9, 15), (2, "What it leaves out:", 0, 3),
           (2, "a 2024 federal accident record.", 4, 9), (2, "Substantial damage.", 10, 11)],
 "sr20g6": [(1, "Two Cirrus SR20s.", 0, 4), (1, "Both $489,900.", 5, 11),
            (2, "The newer one has", 0, 3), (2, "less than half the hours", 4, 8), (2, "and was cut twice.", 9, 12),
            (2, "The other hasn't moved", 13, 16), (2, "since April.", 17, 18)],
 "arrow3": [(1, "Two Piper Turbo Arrows.", 0, 3), (1, "Both $134,000.", 4, 9),
            (2, "One was cut four times.", 0, 4), (2, "The other has", 5, 7), (2, "under half", 8, 9),
            (2, "the engine hours", 10, 12), (2, "and hasn't moved", 13, 15), (2, "since April.", 16, 17)],
 "c182n": [(1, "Two Cessna Skylanes.", 0, 2), (1, "Both $175,000.", 3, 8),
           (2, "One has a fresh", 0, 3), (2, "engine overhaul,", 4, 5), (2, "and a federal", 6, 8),
           (2, "accident record", 9, 10), (2, "from 1988.", 11, 13)],
 "a36cut": [(1, "$229,000", 0, 4), (1, "for this Beechcraft Bonanza A36", 5, 9),
            (2, "In August, the same ad asked", 0, 5), (2, "$310,000.", 6, 9),
            (2, "It's been cut three times.", 10, 14)],
 "sr22tup": [(1, "$664,900", 0, 5), (1, "for this SR22T", 6, 11),
             (2, "In June, same dealer:", 0, 3), (2, "$518,900.", 4, 7), (2, "Now with an overhauled engine.", 8, 12)],
 "g36up": [(1, "$699,900", 0, 4), (1, "for this Bonanza G36", 5, 9),
           (2, "In September, same dealer:", 0, 3), (2, "$549,900.", 4, 7), (2, "Now with a zero-hour engine.", 8, 12)],
 "f33a": [(1, "$250,000", 0, 4), (1, "for this Bonanza F33A", 5, 10),
          (2, "In September, the same ad asked", 0, 5), (2, "$345,000.", 6, 9),
          (2, "Three cuts in under four weeks.", 10, 15)],
 "c172s": [(1, "$599,000", 0, 4), (1, "for this 2020 Cessna Skyhawk.", 5, 9),
           (1, "New engine, new paint.", 10, 13), (2, "What it leaves out:", 0, 3),
           (2, "a 2023 federal accident record.", 4, 9), (2, "Substantial damage.", 10, 11)],
 "c182p": [(1, "$169,950", 0, 4), (1, "for this 1975 Cessna Skylane.", 5, 7),
           (1, "Brand-new engine and prop.", 8, 11), (2, "What it leaves out:", 0, 3),
           (2, "a 2022 federal accident record.", 4, 9), (2, "Substantial damage.", 10, 11)],
 "sr20bm": [(1, "$499,900,", 0, 4), (1, "for a beautifully equipped", 5, 8),
            (1, "SR20, says the ad.", 9, 14), (2, "What it leaves out:", 0, 3),
            (2, "a 2023 federal accident record.", 4, 9), (2, "Substantial damage.", 10, 11)],
 "liq172m": [(1, "Is a Cessna 172M liquid?", 0, 6),
             (2, "A month on the market,", 0, 4), (2, "and most sellers", 5, 7), (2, "never touch the price.", 8, 11),
             (2, "Every flight school wants one.", 12, 16), (3, "Check yours.", 0, 1)],
 "liqttx": [(1, "Is a Cessna TTx", 0, 5), (1, "liquid?", 6, 6),
            (2, "Fewer price cuts than", 0, 3), (2, "any other piston single.", 4, 7),
            (2, "But it loses about", 8, 11), (2, "6% a year.", 12, 15),
            (3, "Check yours.", 0, 1)],
 "liq152": [(1, "Is a Cessna 152 liquid?", 0, 5),
            (2, "Twenty days,", 0, 1), (2, "the fastest in our sold data.", 2, 7),
            (2, "Over four in five", 8, 11), (2, "sell without a price cut.", 12, 16), (3, "Check yours.", 0, 1)],
 "liqwarrior": [(1, "Is a Piper Warrior liquid?", 0, 4),
                (2, "About six weeks to sell.", 0, 4), (2, "Most sellers", 5, 6), (2, "never cut the price.", 7, 10),
                (2, "And it holds its value.", 11, 15), (3, "Check yours.", 0, 1)],
 "liqc182": [(1, "How fast does a", 0, 3), (1, "Cessna 182 sell,", 4, 7),
             (1, "and how many sellers", 8, 11), (1, "cut the price?", 12, 14),
             (2, "About two months.", 0, 2), (2, "Three in ten sellers", 3, 6), (2, "cut the price", 7, 9),
             (2, "before it sold.", 10, 12), (3, "Check yours.", 0, 1)],
 "liqa36": [(1, "How fast does an", 0, 3), (1, "A36 Bonanza sell,", 4, 7),
            (1, "and how many sellers", 8, 11), (1, "cut the price?", 12, 14),
            (2, "About two months.", 0, 2), (2, "Over one in three", 3, 6), (2, "sellers cut the price", 7, 10),
            (2, "before it sold.", 11, 13), (3, "Check yours.", 0, 1)],
 "liqm20j": [(1, "How fast does a", 0, 3), (1, "Mooney M20J sell,", 4, 8),
             (1, "and how many sellers", 9, 12), (1, "cut the price?", 13, 15),
             (2, "About six weeks.", 0, 2), (2, "One in four sellers", 3, 6), (2, "cut the price", 7, 9),
             (2, "before it sold.", 10, 12), (3, "Check yours.", 0, 1)],
 "liqdakota": [(1, "Is a Piper Dakota liquid?", 0, 4),
               (2, "About eight weeks to sell.", 0, 4), (2, "Four in ten sellers", 5, 8), (2, "cut the price.", 9, 11),
               (2, "Know that before you list.", 12, 16), (3, "Check yours.", 0, 1)],
 "liqduke": [(1, "Is a Beechcraft Duke liquid?", 0, 4),
             (2, "Forty-one days,", 0, 1), (2, "the fastest twin", 2, 4), (2, "in our sold data.", 5, 8),
             (2, "Over four in five", 9, 12), (2, "sell without a price cut.", 13, 17), (3, "Check yours.", 0, 1)],
 "liqda62": [(1, "Is a Diamond DA62 liquid?", 0, 4),
             (2, "No.", 0, 0), (2, "116 days to sell,", 1, 6), (2, "slowest in our data.", 7, 10),
             (2, "Almost half", 11, 12), (2, "get a price cut.", 13, 16),
             (3, "Check yours.", 0, 1)],
 "liqpc12": [(1, "Is a Pilatus PC-12 NG liquid?", 0, 7),
             (2, "Zero price cuts.", 0, 2), (2, "Top 5% of all models", 3, 8), (2, "in our data.", 9, 11),
             (2, "About ten weeks to sell.", 12, 16), (3, "Check yours.", 0, 1)],
 "liqtbm850": [(1, "Is a Daher TBM 850 liquid?", 0, 8),
               (2, "About three months to sell,", 0, 4), (2, "the slowest turboprop", 5, 7), (2, "in our data.", 8, 10),
               (2, "One in three", 11, 13), (2, "get a price cut.", 14, 17), (3, "Check yours.", 0, 1)],
 "liq414": [(1, "Is a Cessna 414 liquid?", 0, 5),
            (2, "About seven weeks to sell.", 0, 4), (2, "Nearly nine in ten", 5, 8), (2, "never get cut.", 9, 11),
            (2, "It loses about", 12, 14), (2, "5% a year.", 15, 18), (3, "Check yours.", 0, 1)],
 "liqlj45": [(1, "Is a Learjet 45 liquid?", 0, 4),
             (2, "Twenty-seven days,", 0, 1), (2, "the fastest jet", 2, 4), (2, "in our sold data.", 5, 8),
             (2, "Fifteen of sixteen", 9, 11), (2, "sell without a price cut.", 12, 16), (3, "Check yours.", 0, 1)],
 "liq182p": [(1, "Is a Cessna 182P Skylane", 0, 6), (1, "liquid?", 7, 7),
             (2, "About six and a half weeks", 0, 5), (2, "to sell.", 6, 7),
             (2, "Nine in ten sell", 8, 11), (2, "without a price cut.", 12, 15), (3, "Check yours.", 0, 1)],

 "cuts_single": [(1, "So you want to buy", 0, 4), (1, "a single-engine airplane?", 5, 7),
                 (2, "575 got a price cut in September.", 0, 8), (2, "615 in October.", 9, 13),
                 (2, "Is yours one of them?", 14, 18)],
 "cuts_twin": [(1, "So you want to buy a twin?", 0, 6),
               (2, "76 got a price cut in September.", 0, 6), (2, "89 in October.", 7, 9),
               (2, "Is yours one of them?", 10, 14)],
 "cuts_turboprop": [(1, "So you want to buy a turboprop?", 0, 6),
                    (2, "31 got a price cut in September.", 0, 6), (2, "48 in October.", 7, 9),
                    (2, "The cuts are rising.", 10, 13), (2, "Is yours next?", 14, 16)],
 # 2026-12-01 first-of-the-month set for November 2026 (campaign/price_cuts/DATA_202611.md), single-engine pistons only
 "cuts_single_2611": [(1, "So you want to buy", 0, 4), (1, "a single-engine airplane?", 5, 7),
                      (2, "636 got a price cut in October.", 0, 8), (2, "571 in November.", 9, 13),
                      (2, "Is yours one of them?", 14, 18)],
 "cuts_cirrus_2611": [(1, "So you want to buy a Cirrus?", 0, 6),
                      (2, "93 got a price cut in October.", 0, 6), (2, "83 in November.", 7, 9),
                      (2, "Is yours one of them?", 10, 14)],
 "cuts_c172_2611": [(1, "So you want to buy", 0, 4), (1, "a Cessna 172 or 182?", 5, 11),
                    (2, "115 got a price cut in October.", 0, 8), (2, "103 in November.", 9, 13),
                    (2, "Is yours one of them?", 14, 18)],
 # 2027-01-01 first-of-the-month set for December 2026 (campaign/price_cuts/DATA_202612.md): NET cuts (month-end price >= 1%
 # below month-start price per ad), because mid-December the history flips between two prices on the same ad
 "cuts_single_2612": [(1, "So you want to buy", 0, 4), (1, "a single-engine airplane?", 5, 7),
                      (2, "559 got a price cut in November.", 0, 8), (2, "579 in December.", 9, 13),
                      (2, "Is yours one of them?", 14, 18)],
 "cuts_cirrus_2612": [(1, "So you want to buy a Cirrus?", 0, 6),
                      (2, "81 got a price cut in November.", 0, 6), (2, "121 in December.", 7, 11),
                      (2, "Is yours one of them?", 12, 16)],
 "cuts_piper_2612": [(1, "So you want to buy a Piper single?", 0, 7),
                     (2, "94 got a price cut in November.", 0, 6), (2, "122 in December.", 7, 11),
                     (2, "Is yours one of them?", 12, 16)],
 # NUMBER clips (scene_num): beat 2 always ends "Is yours one of them?"
 "num_dmg_single": [(1, "Shopping for a single-engine airplane?", 0, 4),
                    (2, "One in six for sale", 0, 4), (2, "has a damage history.", 5, 8),
                    (2, "113 ads don't mention it.", 9, 15), (2, "Is yours one of them?", 16, 20)],
 "num_dmg_c172": [(1, "Buying a Cessna 172?", 0, 4), (1, "Will the ad mention an accident?", 5, 10),
                  (2, "Not always.", 0, 1), (2, "17 for sale have", 2, 5), (2, "a federal accident record.", 6, 9),
                  (2, "9 ads don't mention it.", 10, 14), (2, "Is yours one of them?", 15, 19)],
 "num_dmg_sr22": [(1, "Shopping for a Cirrus SR22?", 0, 6),
                  (2, "About one in twenty for sale", 0, 5), (2, "has a damage history.", 6, 9),
                  (2, "Prop strikes, hail,", 10, 12), (2, "even a parachute pull.", 13, 16), (2, "Is yours one of them?", 17, 21)],
 "num_trn_sr20": [(1, "Shopping for a Cirrus SR20?", 0, 6),
                  (2, "Nearly one in three", 0, 3), (2, "shows signs of a training past.", 4, 9),
                  (2, "Most averaged over 250 hours a year.", 10, 18), (2, "Is yours one of them?", 19, 23)],
 "num_trn_da40": [(1, "Buying a Diamond DA40?", 0, 5), (1, "Was it a trainer?", 6, 9),
                  (2, "More than one in three", 0, 4), (2, "shows signs of a training past.", 5, 10),
                  (2, "14 averaged over", 11, 13), (2, "250 hours a year.", 14, 19),
                  (2, "Is yours one of them?", 20, 24)],
 "num_trn_c172": [(1, "Shopping for a Cessna 172?", 0, 5),
                  (2, "Nearly one in five", 0, 3), (2, "shows signs of a training past.", 4, 9),
                  (2, "16 are still registered", 10, 13), (2, "to a flight school or club.", 14, 19),
                  (2, "Is yours one of them?", 20, 24)],
 "num_up_single": [(1, "Shopping for a single-engine airplane?", 0, 4),
                   (2, "Almost 3 in 100 ask more than before.", 0, 8),
                   (2, "About half were relisted higher.", 9, 13), (2, "Is yours one of them?", 14, 18)],
 "num_up_piper": [(1, "Shopping for a single-engine Piper?", 0, 4),
                  (2, "Almost 3 in 100 ask more than before.", 0, 8),
                  (2, "One Malibu came back", 9, 12), (2, "$130,000 higher.", 13, 18), (2, "Is yours one of them?", 19, 23)],
 "num_own_single": [(1, "Shopping for a single-engine airplane?", 0, 4),
                    (2, "More than one in five sellers", 0, 5), (2, "has owned it under two years.", 6, 11),
                    (2, "238, under one year.", 12, 17), (2, "Is yours one of them?", 18, 22)],
 # REPORT DEMO clips (scene_demo): b1 = airplane + one doubt as a question, b2 = the report's answer
 "demo_sr22n656": [(1, "You found this SR22 at $360,000.", 0, 10), (1, "Is that the right price?", 11, 15),
                   (2, "The report: a second live ad,", 0, 5), (2, "same airplane: $299,000.", 6, 11)],
 "demo_sr22tn772": [(1, "You found this SR22T at $1,084,900.", 0, 11), (1, "How long has it been for sale?", 12, 18),
                   (2, "The report: over 6 months,", 0, 4), (2, "three cuts,", 5, 6), (2, "$55,000 off.", 7, 9)],
 "demo_sr20n264": [(1, "You found this SR20 at $499,900.", 0, 10), (1, "Is it a bargain?", 11, 14),
                   (2, "The report: cut $99,100,", 0, 6), (2, "and still above most SR20s like it.", 7, 15)],
 "demo_sr22n25": [(1, "You found this SR22 at $309,900.", 0, 11), (1, "Has it ever been in an accident?", 12, 18),
                  (2, "The report: yes,", 0, 2), (2, "a federal accident record,", 3, 6), (2, "October 2022.", 7, 9),
                  (2, "Still priced mid-market.", 10, 12)],
 "demo_sr20n643": [(1, "You found this SR20 at $419,000.", 0, 11), (1, "Is that the right price?", 12, 16),
                   (2, "The report: the same airplane", 0, 4), (2, "has a second live ad,", 5, 9), (2, "$44,000 lower.", 10, 13)],
 "demo_sr22n188": [(1, "You found this SR22.", 0, 5), (1, "How much engine is left for the money?", 6, 13),
                   (2, "The report: the engine", 0, 3), (2, "is past overhaul time.", 4, 7),
                   (2, "An overhaul runs", 8, 10), (2, "$65,000 to $110,000.", 11, 16)],
 "demo_pa46n6093": [(1, "You found this 2010 Piper Matrix.", 0, 5), (1, "How long has it been for sale?", 6, 12),
                    (2, "The report: over 6 months,", 0, 4), (2, "two cuts, $70,000 off,", 5, 9),
                    (2, "and it still asks more", 10, 14), (2, "than its estimated value.", 15, 18)],
 "demo_sr22n710": [(1, "You found this SR22.", 0, 5), (1, "The ad says personal use only.", 6, 11), (1, "Was it?", 12, 13),
                   (2, "The report: about", 0, 2), (2, "236 hours a year,", 3, 8), (2, "almost all", 9, 10),
                   (2, "cross-country trips.", 11, 12), (2, "That's heavy use.", 13, 15)],
 "demo_t182n147": [(1, "You found this Turbo Skylane at $369,000.", 0, 9), (1, "Is that the right price?", 10, 14),
                   (2, "The report: it asks", 0, 3), (2, "$38,400 over its value,", 4, 8),
                   (2, "even after", 9, 10), (2, "two price cuts.", 11, 13)],
 "demo_sr20n362": [(1, "You found this SR20 at $189,000.", 0, 10), (1, "How long has it been for sale?", 11, 17),
                   (2, "The report: more than 6 months,", 0, 5), (2, "3 price cuts.", 6, 8),
                   (2, "A typical one sells", 9, 12), (2, "in about 90 days.", 13, 16)],
 "demo_sr22n509": [(1, "You found this SR22 at $325,000.", 0, 10), (1, "Was it always that price?", 11, 15),
                   (2, "The report: it was listed", 0, 4), (2, "at $489,000", 5, 9), (2, "in August.", 10, 11),
                   (2, "Five cuts since.", 12, 14)],
 "demo_sr22n956": [(1, "You found this SR22.", 0, 5), (1, "How long has it been for sale?", 6, 12),
                   (2, "The report: over six months,", 0, 4), (2, "two price cuts,", 5, 7),
                   (2, "and it still asks", 8, 11), (2, "about $19,000 over its value.", 12, 17)],
 "demo_sr20n47": [(1, "You found this SR20.", 0, 5), (1, "When did it last fly?", 6, 10),
                  (2, "The report: two tracked", 0, 3), (2, "flights in the last year,", 4, 8), (2, "none in 8 months.", 9, 12),
                  (2, "It asks $53,000", 13, 16), (2, "over its value.", 17, 19)],
 "demo_g36n170": [(1, "You found this G36 Bonanza at $660,000.", 0, 10), (1, "Is that the right price?", 11, 15),
                  (2, "The report: it asks", 0, 3), (2, "$104,700 over its value,", 4, 11),
                  (2, "even after", 12, 13), (2, "two price cuts.", 14, 16)],
 "demo_sr22n604": [(1, "You found this SR22.", 0, 5), (1, "How much engine is left for the money?", 6, 13),
                   (2, "The report: over 2,500", 0, 4), (2, "engine hours,", 5, 6), (2, "almost 3 times typical.", 7, 10),
                   (2, "$70,000 off", 11, 13), (2, "its value.", 14, 15)],
 "demo_sr22tn648": [(1, "You found this SR22 Turbo.", 0, 6), (1, "How long has it been for sale?", 7, 13),
                    (2, "The report: since April,", 0, 3), (2, "one price cut,", 4, 6),
                    (2, "and it still asks", 7, 10), (2, "about $85,000 over its value.", 11, 16)],
 "demo_pa28n686": [(1, "You found this Piper Archer.", 0, 4), (1, "Has it ever been in an accident?", 5, 11),
                   (2, "The report: yes,", 0, 2), (2, "two federal accident records", 3, 6),
                   (2, "since 2024.", 7, 9), (2, "The ad doesn't say.", 10, 13)],
 "demo_pa46n345": [(1, "You found this Malibu Mirage.", 0, 4), (1, "Has it ever been in an accident?", 5, 11),
                   (2, "The report: yes,", 0, 2), (2, "two federal accident records.", 3, 6),
                   (2, "Priced about $42,000", 7, 10), (2, "over value.", 11, 12)],
 "demo_a36n256": [(1, "You found this Bonanza.", 0, 3), (1, "Has it ever been in an accident?", 4, 10),
                  (2, "The report: yes,", 0, 2), (2, "a federal accident record,", 3, 6), (2, "2012.", 7, 8),
                  (2, "Priced about $43,000", 9, 12), (2, "over value.", 13, 14)],
 "demo_sr22tn378": [(1, "You found this SR22T.", 0, 6), (1, "Do you know how this seller negotiates?", 7, 13),
                   (2, "The report: this dealer", 0, 3), (2, "usually sells in 55 days.", 4, 8),
                   (2, "This one: over 7 months,", 9, 13), (2, "three cuts.", 14, 15)],
 "num_dol_a36gap": [(1, "Buying a 1981 A36 Bonanza?", 0, 6), (1, "What should it cost?", 7, 10),
                    (2, "Six for sale,", 0, 2), (2, "over $160,000 apart.", 3, 9),
                    (2, "See what's behind yours.", 10, 13)],
 "num_dol_v35gap": [(1, "Buying a 1966 V35 Bonanza?", 0, 6), (1, "What should it cost?", 7, 10),
                    (2, "Eight for sale,", 0, 2), (2, "$170,000 apart.", 3, 8),
                    (2, "See what's behind yours.", 9, 12)],
 "num_dol_sr22gap": [(1, "Buying a 2005 Cirrus SR22?", 0, 8), (1, "What should it cost?", 9, 12),
                     (2, "Sixteen for sale,", 0, 2), (2, "almost $275,000 apart.", 3, 9),
                     (2, "See what's behind yours.", 10, 13)],
 "num_dol_c172mgap": [(1, "Buying a 1974 Cessna 172M?", 0, 7), (1, "What should it cost?", 8, 11),
                      (2, "Six for sale,", 0, 2), (2, "$100,000 apart.", 3, 7),
                      (2, "See what's behind yours.", 8, 11)],
 "num_dol_c182qgap": [(1, "Buying a 1978 Cessna 182Q?", 0, 7), (1, "What should it cost?", 8, 11),
                      (2, "Eight are for sale,", 0, 3), (2, "priced almost $240,000 apart.", 4, 11),
                      (2, "See what's behind yours.", 12, 15)],
 "num_dol_g36gap": [(1, "Buying a 2008 Bonanza G36?", 0, 7), (1, "What should it cost?", 8, 11),
                    (2, "Six are for sale,", 0, 3), (2, "priced almost $250,000 apart.", 4, 11),
                    (2, "See what's behind yours.", 12, 15)],
 "num_dol_pa46cut": [(1, "Shopping for a Piper Malibu?", 0, 4), (1, "How much do sellers cut?", 5, 9),
                     (2, "Almost 3 in 10 have cut the price.", 0, 7), (2, "The typical cut: $52,000.", 8, 13),
                     (2, "See every cut on yours.", 14, 18)],
 "num_dol_sr22tcut": [(1, "Shopping for an SR22 Turbo?", 0, 5), (1, "How much do sellers cut?", 6, 10),
                      (2, "Four in ten have cut the price.", 0, 6), (2, "The typical cut: $30,000.", 7, 12),
                      (2, "See every cut on yours.", 13, 17)],
 "num_dol_a36cut": [(1, "Shopping for a Bonanza A36?", 0, 5), (1, "How much do sellers cut?", 6, 10),
                    (2, "About half have cut the price.", 0, 5), (2, "The typical cut: $25,000.", 6, 11),
                    (2, "See every cut on yours.", 12, 16)],
 "num_dol_m20cut": [(1, "Shopping for a Mooney?", 0, 3), (1, "How much do sellers cut?", 4, 8),
                    (2, "Almost 4 in 10 have cut the price.", 0, 7), (2, "The typical cut: $13,750.", 8, 14),
                    (2, "See every cut on yours.", 15, 19)],
 "num_dol_c172cut": [(1, "Shopping for a Cessna 172?", 0, 5), (1, "How much do sellers cut?", 6, 10),
                     (2, "Almost 4 in 10 have cut the price.", 0, 7), (2, "The typical cut: $15,000.", 8, 13),
                     (2, "See every cut on yours.", 14, 18)],
 "num_dol_c182cut": [(1, "Shopping for a Cessna 182?", 0, 5), (1, "How much do sellers cut?", 6, 10),
                     (2, "Almost 4 in 10 have cut the price.", 0, 7), (2, "The typical cut: $15,000.", 8, 13),
                     (2, "See every cut on yours.", 14, 18)],
 "num_own_bonanza": [(1, "Shopping for a Beechcraft Bonanza?", 0, 4),
                     (2, "Nearly one in seven sellers", 0, 4), (2, "has owned it under two years.", 5, 10),
                     (2, "12, under one year.", 11, 14), (2, "Is yours one of them?", 15, 19)],
}[{"dlr4": "dlr3", "llc4": "llc3"}.get(V, V)] + ([] if STRAT else [(3, "Before you call,", CTA0, CTA0 + 2), (3, {"dlr4": "check the dealer's selling strategy", "llc4": "check the seller's strategy"}.get(V, ""), CTA0 + 3, CHK - 1)] if V in ("dlr4", "llc4") else [(3, "Before you call the broker,", CTA0, CTA0 + 4)])

def draw_caption(im, tt):
    d = ImageDraw.Draw(im, "RGBA")
    for bi, txt, a, z in CAPS:
        s = wt(bi, a) - 0.05; e = wt(bi, z, True) + 0.18
        if s <= tt < e:
            f = BCS(62)
            words = txt.split(); lines = []; cur = ""
            for w_ in words:
                tst = (cur + " " + w_).strip()
                if d.textlength(tst, font=f) > 820 and cur: lines.append(cur); cur = w_
                else: cur = tst
            lines.append(cur)
            y = 1400 - (len(lines) - 1) * 36
            pa = ease((tt - s) / 0.12)
            for ln in lines:
                tw = d.textlength(ln, font=f)
                x0 = W / 2 - tw / 2 - 22; x1 = W / 2 + tw / 2 + 22
                d.rounded_rectangle([x0, y - 40, x1, y + 38], radius=14, fill=(8, 20, 31, int(205 * pa)))
                d.text((W / 2, y), ln, font=f, fill=(*WHITE, int(255 * pa)), anchor="mm")
                y += 74
            return

# ---------------- backgrounds ----------------
_BG = {}
def bg_layer(path, focus, dark=0.55, sat=0.75, size=(W, H), wfrac=1.0):
    k = (path, focus, dark, size, wfrac)
    if k in _BG: return _BG[k]
    src = Image.open(path).convert("RGB")
    bw, bh = int(size[0] * 1.14), int(size[1] * 1.14)
    sr = src.width / src.height; tr = bw / bh
    if wfrac < 1.0:
        nw = int(src.width * wfrac); nh = int(nw / tr)
        cx = int(focus * src.width); x0 = min(max(cx - nw // 2, 0), src.width - nw)
        y0 = min(max(int(src.height * 0.55) - nh // 2, 0), src.height - nh)
        crop = src.crop((x0, y0, x0 + nw, y0 + nh))
    elif sr > tr:
        nh = src.height; nw = int(nh * tr)
        cx = int(focus * src.width); x0 = min(max(cx - nw // 2, 0), src.width - nw)
        crop = src.crop((x0, 0, x0 + nw, nh))
    else:
        nw = src.width; nh = int(nw / tr); y0 = (src.height - nh) // 2
        crop = src.crop((0, y0, nw, y0 + nh))
    im = crop.resize((bw, bh), Image.LANCZOS)
    im = ImageEnhance.Color(im).enhance(sat)
    im = ImageEnhance.Brightness(im).enhance(dark)
    # navy grade
    navy = Image.new("RGB", im.size, NAVY)
    im = Image.blend(im, navy, 0.22)
    _BG[k] = im
    return im

def paste_bg(im, layer, tt, t0, dur, box=(0, 0), zoom_in=True, size=(W, H)):
    p = min(max((tt - t0) / max(dur, 0.1), 0), 1)
    z = lerp(1.0, 1.10, p) if zoom_in else lerp(1.10, 1.0, p)
    cw, ch = int(size[0] * 1.14 / z), int(size[1] * 1.14 / z)
    lx, ly = layer.size
    x0 = (lx - cw) // 2; y0 = (ly - ch) // 2
    fr = layer.crop((x0, y0, x0 + cw, y0 + ch)).resize(size, Image.BILINEAR)
    im.paste(fr, box)

def gradient(im, top=0.55, bottom=0.85):
    g = Image.new("RGBA", (1, H))
    for y in range(H):
        a = 0
        if y < 520: a = top * (1 - y / 520)
        if y > 1100: a = max(a, bottom * (y - 1100) / (H - 1100))
        g.putpixel((0, y), (*NAVY, int(255 * a)))
    return g.resize((W, H))
GRAD = None

# ---------------- UI pieces ----------------
_LG = {}
def logo(sz):
    if sz not in _LG: _LG[sz] = Image.open(LOGO).convert("RGBA").resize((sz, sz), Image.LANCZOS)
    return _LG[sz]

def brand_bug(im, a=1.0):
    lg = logo(58)
    if a < 1:
        lg = lg.copy(); lg.putalpha(lg.getchannel("A").point(lambda v: int(v * a)))
    im.paste(lg, (70, 222), lg)
    d = ImageDraw.Draw(im, "RGBA")
    d.text((140, 251), "NEXTPLANE", font=BCB(44), fill=(*OFF, int(235 * a)), anchor="lm")

def chip(d, x, y, txt, a=1.0, fill=None, outline=CYAN, col=CYAN, f=None, anchor="l"):
    f = f or SMB(30)
    tw = d.textlength(txt, font=f)
    if anchor == "c": x = x - (tw + 44) / 2
    d.rounded_rectangle([x, y - 30, x + tw + 44, y + 30], radius=30,
                        fill=(*(fill or (8, 20, 31)), int(200 * a)), outline=(*outline, int(255 * a)), width=3)
    d.text((x + 22, y), txt, font=f, fill=(*col, int(255 * a)), anchor="lm")
    return tw + 44

def shadow_text(d, xy, txt, f, fill, a=1.0, anchor="mm", sh=4):
    d.text((xy[0] + sh, xy[1] + sh), txt, font=f, fill=(0, 0, 0, int(160 * a)), anchor=anchor)
    d.text(xy, txt, font=f, fill=(*fill, int(255 * a)), anchor=anchor)

def panel(d, box, a=1.0, title="NEXTPLANE REPORT", sub=None):
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, radius=28, fill=(10, 30, 46, int(232 * a)), outline=(*CYAN, int(150 * a)), width=2)
    d.text((x0 + 36, y0 + 46), title, font=SMB(28), fill=(*CYAN, int(255 * a)), anchor="lm")
    if sub:
        d.text((x1 - 36, y0 + 46), sub, font=SMR(26), fill=(*GREY, int(255 * a)), anchor="rm")
    d.line([x0 + 36, y0 + 84, x1 - 36, y0 + 84], fill=(*CYAN, int(70 * a)), width=2)

def stamp(im, cx, cy, txt, a, ang=-8, col=CYAN, size=76):
    if a <= 0: return
    f = BCB(size)
    tmp = Image.new("RGBA", (900, 220), (0, 0, 0, 0)); dd = ImageDraw.Draw(tmp)
    tw = dd.textlength(txt, font=f)
    dd.rounded_rectangle([450 - tw / 2 - 30, 110 - 58, 450 + tw / 2 + 30, 110 + 58], radius=12,
                         outline=(*col, 255), width=7, fill=(8, 20, 31, 200))
    dd.text((450, 112), txt, font=f, fill=(*col, 255), anchor="mm")
    sc = lerp(1.5, 1.0, eout(a))
    tmp = tmp.rotate(ang, resample=Image.BICUBIC, expand=True)
    tmp = tmp.resize((int(tmp.width * sc), int(tmp.height * sc)), Image.BILINEAR)
    if a < 1: tmp.putalpha(tmp.getchannel("A").point(lambda v: int(v * min(a * 2, 1))))
    im.paste(tmp, (int(cx - tmp.width / 2), int(cy - tmp.height / 2)), tmp)

def lookup(im, tt, t0, tails):
    """Report lookup card: plug in the N-number."""
    d = ImageDraw.Draw(im, "RGBA")
    a = ease((tt - t0) / 0.25)
    yoff = lerp(60, 0, eout((tt - t0) / 0.3))
    x0, x1 = 70, 940; y0 = 520 + yoff
    d.rounded_rectangle([x0, y0, x1, y0 + 560], radius=28, fill=(246, 249, 250, int(245 * a)))
    d.rounded_rectangle([x0, y0, x1, y0 + 74], radius=28, fill=(226, 232, 236, int(255 * a)))
    d.rectangle([x0, y0 + 46, x1, y0 + 74], fill=(226, 232, 236, int(255 * a)))
    for i, c in enumerate([(236, 106, 94), (245, 190, 79), (98, 197, 84)]):
        d.ellipse([x0 + 30 + i * 34, y0 + 26, x0 + 52 + i * 34, y0 + 48], fill=(*c, int(255 * a)))
    d.rounded_rectangle([x0 + 150, y0 + 16, x1 - 30, y0 + 58], radius=20, fill=(255, 255, 255, int(255 * a)))
    d.text((x0 + 172, y0 + 37), "nextplane.us/aircraft-report", font=SMR(26), fill=(70, 80, 90, int(255 * a)), anchor="lm")
    d.text((W / 2, y0 + 160), {"dlr4": "CHECK THE DEALER'S STRATEGY", "llc4": "CHECK THE SELLER'S STRATEGY", "dlr5": "FIND OUT THEIR STRATEGY", "llc6": "FIND OUT THEIR STRATEGY"}.get(V, "FIND OUT THEIR STRATEGY" if STRAT else "PLUG IN THE N-NUMBER"), font=BCB(60 if V in ("dlr4", "llc4") else 66 if STRAT else 72), fill=(*NAVY, int(255 * a)), anchor="mm")
    # input + typing
    full = "  ".join(tails)
    n = int(len(full) * min(max((tt - t0 - 0.25) / 0.55, 0), 1))
    txt = full[:n]
    d.rounded_rectangle([x0 + 60, y0 + 250, x1 - 60, y0 + 370], radius=18, fill=(255, 255, 255, int(255 * a)),
                        outline=(*CYAN, int(255 * a)), width=4)
    d.text((x0 + 96, y0 + 312), txt, font=SMB(64), fill=(*NAVY, int(255 * a)), anchor="lm")
    if int(tt * 3) % 2 == 0:
        cx = x0 + 96 + d.textlength(txt, font=SMB(64)) + 6
        d.rectangle([cx, y0 + 278, cx + 5, y0 + 346], fill=(*NAVY, int(255 * a)))
    pa = ease((tt - t0 - 0.85) / 0.2)
    pr = 1 - 0.06 * math.sin(min(max((tt - t0 - 1.05) / 0.25, 0), 1) * math.pi)
    bw_, bh_ = 420 * pr, 100 * pr
    d.rounded_rectangle([W / 2 - bw_ / 2, y0 + 450 - bh_ / 2, W / 2 + bw_ / 2, y0 + 450 + bh_ / 2], radius=50,
                        fill=(*CYAN, int(255 * a * max(pa, 0.35))))
    d.text((W / 2, y0 + 452), "GET THE REPORT", font=BCB(50), fill=(*NAVY, int(255 * a)), anchor="mm")
    if V.startswith("demo_"):   # REPORT DEMO: the price is on screen in beat 3 (Alex, 2026-11-16)
        d.text((W / 2, y0 + 530), "$29 PER AIRPLANE", font=SMB(34), fill=(*NAVY, int(255 * a * pa)), anchor="mm")

# ---------------- step chart ----------------
def step_chart(d, box, pts, t_from, t_to, tt, ymin, ymax, a=1.0, hi_last=True, labels=True, lw=7):
    """pts: list of (xfrac, price, label). Draws a step line revealed from t_from to t_to."""
    x0, y0, x1, y1 = box
    def X(f): return x0 + f * (x1 - x0)
    def Y(v): return y1 - (v - ymin) / (ymax - ymin) * (y1 - y0)
    p = min(max((tt - t_from) / max(t_to - t_from, 0.01), 0), 1)
    segs = []
    for i in range(len(pts) - 1):
        fa, va, _ = pts[i]; fb, vb, _ = pts[i + 1]
        segs.append(((X(fa), Y(va)), (X(fb), Y(va)), False))
        if vb != va: segs.append(((X(fb), Y(va)), (X(fb), Y(vb)), vb > va))
    fl, vl, _ = pts[-1]
    segs.append(((X(fl), Y(vl)), (X(1.0), Y(vl)), False))
    L = [math.dist(s[0], s[1]) for s in segs]; tot = sum(L); left = tot * p
    for (a_, b_, up), l in zip(segs, L):
        if left <= 0: break
        q = min(left / l, 1) if l else 1
        e = (lerp(a_[0], b_[0], q), lerp(a_[1], b_[1], q))
        col = WHITE if up else CYAN
        d.line([a_, e], fill=(*col, int(255 * a)), width=lw + (4 if up else 0))
        left -= l
    if labels:
        acc = 0
        for i, (f_, v_, lab) in enumerate(pts):
            # reveal label when the line reaches the point
            pos = sum(L[:2 * i]) if i else 0
            la = ease((tot * p - pos) / 40)
            if la > 0:
                d.ellipse([X(f_) - 9, Y(v_) - 9, X(f_) + 9, Y(v_) + 9], fill=(*OFF, int(255 * la * a)))
                nx = pts[i + 1][0] if i + 1 < len(pts) else 1.0
                mx = (X(f_) + X(nx)) / 2
                if lab is not False:
                    if i == len(pts) - 1 and X(1.0) - X(f_) < 170:
                        # last step too short for a centred label (e.g. a cut days before capture): right-align it under the line
                        d.text((X(1.0), Y(v_) + 46), money(v_), font=SMB(28), fill=(*OFF, int(255 * la * a)), anchor="rs")
                    else:
                        d.text((mx, Y(v_) - 22), money(v_), font=SMB(28), fill=(*OFF, int(255 * la * a)), anchor="ms")
                if lab:
                    d.text((X(f_), y1 + 44), lab, font=SMR(24), fill=(*GREY, int(255 * la * a)), anchor="ms")
    return X, Y

def punch(im, xy, txt, f, tt, t0, fade=1.0):
    """Full value visible from first frame; scale punch 1.18 -> 1.0."""
    sc = lerp(1.18, 1.0, eout((tt - t0) / 0.35))
    d0 = ImageDraw.Draw(im)
    tw = int(d0.textlength(txt, font=f)) + 40; th = f.size + 60
    tmp = Image.new("RGBA", (tw, th), (0, 0, 0, 0)); dd = ImageDraw.Draw(tmp)
    dd.text((tw / 2 + 5, th / 2 + 5), txt, font=f, fill=(0, 0, 0, 160), anchor="mm")
    dd.text((tw / 2, th / 2), txt, font=f, fill=(255, 255, 255, 255), anchor="mm")
    if sc != 1: tmp = tmp.resize((int(tw * sc), int(th * sc)), Image.BILINEAR)
    if fade < 1: tmp.putalpha(tmp.getchannel("A").point(lambda v: int(v * fade)))
    im.paste(tmp, (int(xy[0] - tmp.width / 2), int(xy[1] - tmp.height / 2)), tmp)

def counter(v_to, tt, t0, dur=0.45, v_from=0):
    return lerp(v_from, v_to, eout((tt - t0) / dur))

# ---------------- per-video scenes ----------------
PH = f"{ROOT}/photos"

def scene_sr20(im, tt):
    d = ImageDraw.Draw(im, "RGBA")
    if tt < T_B2 + 0.3:
        L = bg_layer(f"{PH}/sr20-4.jpg", 0.47, dark=0.62)
        paste_bg(im, L, tt, 0, T_B2 + 0.3)
    else:
        L = bg_layer(f"{PH}/sr20-3.jpg", 0.5, dark=0.42)
        paste_bg(im, L, tt, T_B2, T_LOOK - T_B2, zoom_in=False)
    im.alpha_composite(GRAD)
    d = ImageDraw.Draw(im, "RGBA")
    brand_bug(im)
    if tt < T_B2 + 0.25:
        fade = 1 - ease((tt - T_B2) / 0.25)
        chip(d, W / 2, 360, "FOR SALE NOW", fade, anchor="c")
        shadow_text(d, (W / 2, 470), "2012 CIRRUS SR20", BCB(84), OFF, fade)
        punch(im, (W / 2, 660), "$354,900", BCB(236), tt, 0.0, fade); d = ImageDraw.Draw(im, "RGBA")
        la = ease((tt - wt(1, 5)) / 0.2) * fade
        if la > 0:
            d.rounded_rectangle([200, 820, 880, 900], radius=16, fill=(8, 20, 31, int(190 * la)))
            d.text((W / 2, 860), "DEALER AD · LISTED SEP 27", font=SMB(32), fill=(*GREY, int(255 * la)), anchor="mm")
    else:
        a = ease((tt - T_B2 - 0.1) / 0.3) * (1 - ease((tt - T_LOOK) / 0.2))
        if a <= 0: return
        yo = lerp(40, 0, eout((tt - T_B2 - 0.1) / 0.35))
        panel(d, (64, 330 + yo, 948, 1230 + yo), a, sub="PRICE HISTORY")
        pts = [(0.0, 294900, "APR"), (0.20, 284900, "MAY"), (0.55, 279900, "AUG"), (0.80, 354900, "SEP 27")]
        X, Y = step_chart(d, (110, 560 + yo, 900, 1010 + yo), pts, T_B2 + 0.2, wt(2, 9, True), tt,
                          262000, 372000, a)
        # +75,000 bracket
        ba = ease((tt - wt(2, 7)) / 0.3) * a
        if ba > 0:
            xb = X(0.80) - 44; ya, yb = Y(279900) - 40, Y(354900)
            d.line([xb + 18, ya, xb + 18, yb], fill=(*CYAN, int(255 * ba)), width=4)
            d.line([xb + 18, yb, xb + 34, yb], fill=(*CYAN, int(255 * ba)), width=4)
            v = counter(75000, tt, wt(2, 7), 0.5)
            d.rounded_rectangle([xb - 250, (ya + yb) / 2 - 36, xb - 6, (ya + yb) / 2 + 36], radius=12,
                                fill=(8, 20, 31, int(230 * ba)))
            d.text((xb - 128, (ya + yb) / 2), "+" + money(round(v / 100) * 100), font=BCB(58),
                   fill=(*CYAN, int(255 * ba)), anchor="mm")
        c1 = ease((tt - wt(2, 3)) / 0.2) * a; c2 = ease((tt - wt(2, 5)) / 0.2) * a
        if c1 > 0: chip(d, 110, 1150 + yo, "SAME AIRPLANE", c1, f=SMB(28))
        if c2 > 0: chip(d, 450, 1150 + yo, "SAME 4,120 HOURS", c2, f=SMB(28))

def scene_a36(im, tt):
    HH = 960
    dark = 0.6 if tt < T_B2 else 0.38
    LA = bg_layer(f"{PH}/a36c-0.jpg", 0.27, dark=dark, size=(W, HH), wfrac=0.58)
    LB = bg_layer(f"{PH}/a36d-0.jpg", 0.40, dark=dark, size=(W, HH), wfrac=0.62)
    paste_bg(im, LA, tt, 0, T_LOOK, size=(W, HH), box=(0, 0))
    paste_bg(im, LB, tt, 0, T_LOOK, size=(W, HH), box=(0, HH), zoom_in=False)
    im.alpha_composite(GRAD)
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle([0, HH - 3, W, HH + 3], fill=(*CYAN, 255))
    brand_bug(im)
    fade = 1 - ease((tt - T_LOOK) / 0.2)
    if fade <= 0: return
    # labels
    for yy, lab in ((360, "A · 1976 A36 BONANZA"), (1040, "B · 1977 A36 BONANZA")):
        d.rounded_rectangle([70, yy - 34, 70 + d.textlength(lab, font=SMB(30)) + 40, yy + 34], radius=12,
                            fill=(8, 20, 31, int(200 * fade)))
        d.text((90, yy), lab, font=SMB(30), fill=(*OFF, int(255 * fade)), anchor="lm")
    if tt < T_B2 + 0.25:
        pf = (1 - ease((tt - T_B2) / 0.25)) * fade
        t0 = wt(1, 3)
        for yy in (560, 1240):
            v = counter(299000, tt, t0 - 0.1, 0.45)
            if tt > t0 - 0.15:
                shadow_text(d, (W / 2, yy), money(round(v / 100) * 100), BCB(190), WHITE, pf)
        stamp(im, W / 2, HH, "SAME PRICE", ease((tt - wt(1, 5, True) + 0.1) / 0.25) * pf)
    else:
        a = ease((tt - T_B2) / 0.3) * fade
        # A: flat line
        aa = ease((tt - wt(2, 0)) / 0.3) * a
        if aa > 0:
            panel(d, (64, 430, 948, 860), aa, sub="PRICE HISTORY · A")
            step_chart(d, (120, 600, 880, 740), [(0.0, 299000, "APR")],
                       wt(2, 0), wt(2, 4, True), tt, 280000, 330000, aa, labels=True)
            d.text((W / 2, 812), "UNCHANGED SINCE APRIL", font=BCB(46), fill=(*CYAN, int(255 * aa)), anchor="mm")
        ab = ease((tt - wt(2, 5)) / 0.3) * a
        if ab > 0:
            panel(d, (64, 1000, 948, 1330), ab, sub="PRICE HISTORY · B")
            X, Y = step_chart(d, (120, 1140, 880, 1240),
                              [(0.0, 325000, "JUN 2"), (0.18, 290000, None), (0.70, 299000, "AUG 23")],
                              wt(2, 5), wt(2, 14, True), tt, 280000, 335000, ab)
            ua = ease((tt - wt(2, 12)) / 0.3) * ab
            if ua > 0:
                d.text((900, 1112), "+$9,000 IN AUGUST", font=BCB(46), fill=(*CYAN, int(255 * ua)), anchor="rm")

def scene_mirage(im, tt):
    if tt < T_B2 + 0.3:
        L = bg_layer(f"{PH}/mirage-3.jpg", 0.17, dark=0.62)
        paste_bg(im, L, tt, 0, T_B2 + 0.3)
    else:
        L = bg_layer(f"{PH}/mirage-2.jpg", 0.78, dark=0.40)
        paste_bg(im, L, tt, T_B2, T_LOOK - T_B2, zoom_in=False)
    im.alpha_composite(GRAD)
    d = ImageDraw.Draw(im, "RGBA")
    brand_bug(im)
    if tt < T_B2 + 0.25:
        fade = 1 - ease((tt - T_B2) / 0.25)
        shadow_text(d, (W / 2, 400), "2002 PIPER MALIBU MIRAGE", BCB(74), OFF, fade)
        punch(im, (W / 2, 580), "$550,000", BCB(236), tt, 0.0, fade); d = ImageDraw.Draw(im, "RGBA")
        qa = ease((tt - wt(1, 2)) / 0.25) * fade
        if qa > 0:
            yo = lerp(30, 0, eout((tt - wt(1, 2)) / 0.3))
            d.rounded_rectangle([90, 740 + yo, 930, 1010 + yo], radius=22, fill=(226, 232, 236, int(235 * qa)))
            d.text((130, 790 + yo), "FROM THE AD", font=SMB(26), fill=(90, 100, 110, int(255 * qa)), anchor="lm")
            d.text((130, 870 + yo), "“Lowest Time Malibu Mirage", font=BCS(60), fill=(*NAVY, int(255 * qa)), anchor="lm")
            d.text((130, 940 + yo), "on the market!”", font=BCS(60), fill=(*NAVY, int(255 * qa)), anchor="lm")
        ha = ease((tt - wt(1, 7)) / 0.25) * fade
        if ha > 0:
            chip(d, W / 2, 1090, "1,185 HOURS SINCE NEW", ha, anchor="c", f=SMB(32))
    else:
        a = ease((tt - T_B2 - 0.1) / 0.3) * (1 - ease((tt - T_LOOK) / 0.2))
        if a <= 0: return
        yo = lerp(40, 0, eout((tt - T_B2 - 0.1) / 0.35))
        panel(d, (64, 360 + yo, 948, 1130 + yo), a, sub="SAFETY RECORD")
        r1 = ease((tt - wt(2, 4)) / 0.3) * a
        if r1 > 0:
            d.text((110, 520 + yo), "NTSB  CEN20CA232", font=SMB(34), fill=(*GREY, int(255 * r1)), anchor="lm")
            d.text((110, 610 + yo), "JUN 16, 2020", font=BCB(96), fill=(*WHITE, int(255 * r1)), anchor="lm")
            d.text((110, 700 + yo), "ELY, MINNESOTA · SERIAL MATCH", font=SMB(30), fill=(*OFF, int(255 * r1)), anchor="lm")
        r2 = ease((tt - wt(2, 12)) / 0.25) * a
        if r2 > 0:
            d.text((110, 800 + yo), "DAMAGE", font=SMB(30), fill=(*GREY, int(255 * r2)), anchor="lm")
            d.text((110, 880 + yo), "SUBSTANTIAL", font=BCB(110), fill=(*CYAN, int(255 * r2)), anchor="lm")
        stamp(im, 620, 1040 + yo, "NOT IN THE AD", ease((tt - wt(2, 12) - 0.35) / 0.25) * a, ang=-6, col=WHITE, size=68)

_BB = {}
def blur_backdrop(path, dark=0.45, radius=18):
    """Full-bleed blurred, darkened backdrop for landscape photos too small to fill 1080x1920 sharply."""
    k = (path, dark, radius)
    if k not in _BB:
        src = Image.open(path).convert("RGB")
        tr = W / H; nh = src.height; nw = int(nh * tr)
        x0 = (src.width - nw) // 2
        im = src.crop((x0, 0, x0 + nw, nh)).resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(radius))
        im = ImageEnhance.Brightness(ImageEnhance.Color(im).enhance(0.7)).enhance(dark)
        _BB[k] = Image.blend(im, Image.new("RGB", (W, H), NAVY), 0.25).convert("RGBA")
    return _BB[k]

def photo_card(im, path, box, tt, t0, dur, sat=0.9):
    """Sharp landscape photo card (slow push-in) inside box=(x0,y0,x1,y1)."""
    x0, y0, x1, y1 = [int(v) for v in box]; bw, bh = x1 - x0, y1 - y0
    k = ("card", path, bw, bh)
    if k not in _BB:
        src = Image.open(path).convert("RGB"); sr = src.width / src.height; tr = bw / bh
        if sr > tr:
            nw = int(src.height * tr); c = src.crop(((src.width - nw) // 2, 0, (src.width - nw) // 2 + nw, src.height))
        else:
            nh = int(src.width / tr); c = src.crop((0, (src.height - nh) // 2, src.width, (src.height - nh) // 2 + nh))
        c = ImageEnhance.Color(c.resize((int(bw * 1.08), int(bh * 1.08)), Image.LANCZOS)).enhance(sat)
        _BB[k] = c
    L = _BB[k]
    z = lerp(1.0, 1.08, min(max((tt - t0) / max(dur, 0.1), 0), 1))
    cw, ch = int(L.width / z), int(L.height / z)
    fr = L.crop(((L.width - cw) // 2, (L.height - ch) // 2, (L.width - cw) // 2 + cw, (L.height - ch) // 2 + ch)).resize((bw, bh), Image.BILINEAR)
    m = Image.new("L", (bw, bh), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, bw - 1, bh - 1], radius=26, fill=255)
    im.paste(fr, (x0, y0), m)
    ImageDraw.Draw(im, "RGBA").rounded_rectangle([x0, y0, x1, y1], radius=26, outline=(*CYAN, 160), width=3)

def scene_pa32(im, tt):
    """PRICE JUMP (down): N123BE, same dealer, same hours, $192,000 (Jul 9-Aug 7) -> $142,000 (Oct 9)."""
    hook = tt < T_B2 + 0.3
    im.alpha_composite(blur_backdrop(f"{PH}/pa32-0.jpg" if hook else f"{PH}/pa32-1.jpg", 0.5 if hook else 0.36))
    im.alpha_composite(GRAD)
    d = ImageDraw.Draw(im, "RGBA")
    brand_bug(im)
    if tt < T_B2 + 0.25:
        fade = 1 - ease((tt - T_B2) / 0.25)
        chip(d, W / 2, 360, "FOR SALE NOW", fade, anchor="c")
        shadow_text(d, (W / 2, 460), "1967 PIPER CHEROKEE SIX", BCB(80), OFF, fade)
        punch(im, (W / 2, 640), "$142,000", BCB(236), tt, 0.0, fade)
        if fade > 0.02:
            card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            photo_card(card, f"{PH}/pa32-0.jpg", (70, 800, 1010, 1197), tt, 0, T_B2)
            if fade < 1: card.putalpha(card.getchannel("A").point(lambda v: int(v * fade)))
            im.alpha_composite(card)
        d = ImageDraw.Draw(im, "RGBA")
        la = ease((tt - wt(1, 5)) / 0.2) * fade
        if la > 0:
            chip(d, W / 2, 1250, "DEALER AD · LISTED OCT 9", la, anchor="c", f=SMB(30), col=OFF, outline=GREY)
        return
    a = ease((tt - T_B2 - 0.1) / 0.3) * (1 - ease((tt - T_LOOK) / 0.2))
    if a <= 0: return
    yo = lerp(40, 0, eout((tt - T_B2 - 0.1) / 0.35))
    panel(d, (64, 330 + yo, 948, 1230 + yo), a, sub="PRICE HISTORY")
    x0, x1, y0, y1 = 120, 890, 560 + yo, 1000 + yo
    X = lambda f: x0 + f * (x1 - x0)
    Y = lambda v: y1 - (v - 120000) / (210000 - 120000) * (y1 - y0)
    # ad 1: Jul 9 -> Aug 7 at $192,000 (white); off market Aug 7 -> Oct 9 (dashed); ad 2: Oct 9 -> now at $142,000 (cyan)
    p1 = min(max((tt - wt(2, 0)) / 0.5, 0), 1)
    if p1 > 0:
        d.line([(X(0), Y(192000)), (X(lerp(0, 0.36, p1)), Y(192000))], fill=(*WHITE, int(255 * a)), width=8)
        d.ellipse([X(0) - 9, Y(192000) - 9, X(0) + 9, Y(192000) + 9], fill=(*OFF, int(255 * a)))
        d.text((X(0), y1 + 46), "JUL 9", font=SMR(26), fill=(*GREY, int(255 * a)), anchor="ls")
    la = ease((tt - wt(2, 6)) / 0.25) * a
    if la > 0:
        d.text((X(0.18), Y(192000) - 26), "$192,000", font=SMB(34), fill=(*OFF, int(255 * la)), anchor="ms")
        d.text((X(0.36), y1 + 46), "AUG 7", font=SMR(26), fill=(*GREY, int(255 * la)), anchor="ms")
    p2 = min(max((tt - wt(2, 6)) / 0.6, 0), 1)
    if p2 > 0:
        xe = lerp(0.36, 0.72, p2); xx = 0.36
        while xx < xe:
            d.line([(X(xx), Y(192000)), (X(min(xx + 0.018, xe)), Y(192000))], fill=(*GREY, int(200 * a)), width=4); xx += 0.036
        if p2 > 0.4:
            d.text((X(0.54), Y(192000) + 44), "OFF THE MARKET", font=SMR(24), fill=(*GREY, int(255 * a * ease((p2 - 0.4) / 0.3))), anchor="mm")
    p3 = min(max((tt - wt(2, 9, True)) / 0.45, 0), 1)
    if p3 > 0:
        yd = lerp(Y(192000), Y(142000), eout(min(p3 * 2, 1)))
        d.line([(X(0.72), Y(192000)), (X(0.72), yd)], fill=(*CYAN, int(255 * a)), width=8)
        if p3 > 0.5:
            d.line([(X(0.72), Y(142000)), (X(lerp(0.72, 1.0, (p3 - 0.5) * 2)), Y(142000))], fill=(*CYAN, int(255 * a)), width=8)
            d.ellipse([X(0.72) - 9, Y(142000) - 9, X(0.72) + 9, Y(142000) + 9], fill=(*OFF, int(255 * a)))
            d.text((X(0.86), Y(142000) - 26), "$142,000", font=SMB(34), fill=(*CYAN, int(255 * a)), anchor="ms")
            d.text((X(0.72), y1 + 46), "OCT 9", font=SMR(26), fill=(*GREY, int(255 * a)), anchor="ms")
        ba = ease((p3 - 0.3) / 0.4) * a
        if ba > 0:
            v = counter(50000, tt, wt(2, 9, True) + 0.15, 0.5)
            ym = (Y(192000) + Y(142000)) / 2
            d.rounded_rectangle([X(0.72) - 290, ym - 40, X(0.72) - 24, ym + 40], radius=12, fill=(8, 20, 31, int(230 * ba)))
            d.text((X(0.72) - 157, ym), "-" + money(round(v / 100) * 100), font=BCB(62), fill=(*CYAN, int(255 * ba)), anchor="mm")
    c1 = ease((tt - wt(2, 2)) / 0.2) * a; c2 = ease((tt - wt(2, 4)) / 0.2) * a
    if c1 > 0: chip(d, 110, 1150 + yo, "SAME SELLER", c1, f=SMB(28))
    if c2 > 0: chip(d, 400, 1150 + yo, "SAME 5,262.7 HOURS", c2, f=SMB(28))
    stamp(im, W / 2, 1290, "NOT IN THE NEW AD", ease((tt - wt(2, 12)) / 0.25) * a, ang=-4, col=WHITE, size=58)

def scene_m20k(im, tt):
    """SAME PRICE TWINS: Mooney M20K 231s at $149,000. A = N231HB (1979, cut twice from $167,500);
    B = N3594H (1980, unchanged since Apr 14; 1984 federal accident record FTW84LA341, serial 25-0428, not in the ad).
    Photos are the model (registrations blurred), not the subject tails."""
    HH = 960
    dark = 0.6 if tt < T_B2 else 0.36
    LA = bg_layer(f"{PH}/b.jpg", 0.55, dark=dark, size=(W, HH))
    LB = bg_layer(f"{PH}/a.jpg", 0.55, dark=dark, size=(W, HH))
    paste_bg(im, LA, tt, 0, T_LOOK, size=(W, HH), box=(0, 0))
    paste_bg(im, LB, tt, 0, T_LOOK, size=(W, HH), box=(0, HH), zoom_in=False)
    im.alpha_composite(GRAD)
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle([0, HH - 3, W, HH + 3], fill=(*CYAN, 255))
    brand_bug(im)
    fade = 1 - ease((tt - T_LOOK) / 0.2)
    if fade <= 0: return
    if tt < T_B2 + 0.25:
        pf = (1 - ease((tt - T_B2) / 0.25)) * fade
        for yy, lab in ((360, "A · 1979 MOONEY 231"), (1040, "B · 1980 MOONEY 231")):
            d.rounded_rectangle([70, yy - 34, 70 + d.textlength(lab, font=SMB(30)) + 40, yy + 34], radius=12,
                                fill=(8, 20, 31, int(200 * pf)))
            d.text((90, yy), lab, font=SMB(30), fill=(*OFF, int(255 * pf)), anchor="lm")
        for yy, t0 in ((580, 0.0), (1225, 0.12)):   # price on screen from the first frame (spec)
            punch(im, (W / 2, yy), "$149,000", BCB(190), tt, t0, pf)
        stamp(im, W / 2, HH, "SAME PRICE", ease((tt - wt(1, 4)) / 0.25) * pf)
        return
    a = ease((tt - T_B2) / 0.3) * fade
    # A: cut twice, $167,500 -> $159,000 (May 14) -> $149,000 (Jun 27)
    aa = ease((tt - wt(2, 0)) / 0.3) * a
    if aa > 0:
        panel(d, (64, 400, 948, 880), aa, title="A · N231HB", sub="PRICE HISTORY")
        step_chart(d, (120, 590, 880, 770),
                   [(0.0, 167500, "APR"), (0.20, 159000, "MAY 14"), (0.50, 149000, "JUN 27")],
                   wt(2, 0), wt(2, 3, True) + 0.3, tt, 140000, 175000, aa)
        ca = ease((tt - wt(2, 2)) / 0.3) * aa
        if ca > 0:
            d.text((900, 548), "CUT TWICE · -$18,500", font=BCB(46), fill=(*CYAN, int(255 * ca)), anchor="rm")
    # B: same price since April, but a 1984 federal accident record
    ab = ease((tt - wt(2, 4)) / 0.3) * a
    if ab > 0:
        panel(d, (64, 990, 948, 1335), ab, title="B · N3594H", sub="SAFETY RECORD")
        r1 = ease((tt - wt(2, 8)) / 0.3) * ab
        if r1 > 0:
            d.text((110, 1112), "NTSB FTW84LA341", font=SMB(30), fill=(*GREY, int(255 * r1)), anchor="lm")
        r2 = ease((tt - wt(2, 12)) / 0.25) * ab
        if r2 > 0:
            d.text((110, 1185), "AUG 6, 1984", font=BCB(84), fill=(*WHITE, int(255 * r2)), anchor="lm")
            d.text((110, 1258), "SUBSTANTIAL DAMAGE · NO INJURIES", font=BCB(50), fill=(*CYAN, int(255 * r2)), anchor="lm")
            d.text((110, 1308), "SERIAL 25-0428 MATCHES THE AD", font=SMR(24), fill=(*OFF, int(255 * r2)), anchor="lm")
        stamp(im, 735, 1170, "NOT IN THE AD", ease((tt - wt(2, 12) - 0.1) / 0.25) * ab, ang=-6, col=WHITE, size=54)

def scene_sr22t(im, tt):
    """WHAT THE AD LEFT OUT: N236CB, 2021 Cirrus SR22T, dealer ad 259479463 at $798,900, "meticulously maintained
    by its original owner, always hangared"; NTSB CEN24LA309, Aug 6 2024, Salem IN, substantial damage, 3 aboard,
    no injuries, serial 2336 matched. Photos are the model (registrations blurred), not the subject tail.
    Landscape photos -> blur_backdrop + photo_card (pa32 pattern) with the mirage quote card."""
    hook = tt < T_B2 + 0.3
    im.alpha_composite(blur_backdrop(f"{PH}/hook.jpg" if hook else f"{PH}/find.jpg", 0.5 if hook else 0.36))
    im.alpha_composite(GRAD)
    d = ImageDraw.Draw(im, "RGBA")
    brand_bug(im)
    if tt < T_B2 + 0.25:
        fade = 1 - ease((tt - T_B2) / 0.25)
        chip(d, W / 2, 360, "FOR SALE NOW", fade, anchor="c")
        shadow_text(d, (W / 2, 460), "2021 CIRRUS SR22T", BCB(84), OFF, fade)
        punch(im, (W / 2, 640), "$798,900", BCB(236), tt, 0.0, fade)
        if fade > 0.02:
            card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            photo_card(card, f"{PH}/hook.jpg", (70, 790, 1010, 1180), tt, 0, T_B2)
            if fade < 1: card.putalpha(card.getchannel("A").point(lambda v: int(v * fade)))
            im.alpha_composite(card)
        d = ImageDraw.Draw(im, "RGBA")
        qa = ease((tt - wt(1, 7)) / 0.25) * fade
        if qa > 0:
            yo = lerp(30, 0, eout((tt - wt(1, 7)) / 0.3))
            d.rounded_rectangle([90, 1010 + yo, 940, 1270 + yo], radius=22, fill=(226, 232, 236, int(240 * qa)))
            d.text((130, 1056 + yo), "FROM THE AD", font=SMB(26), fill=(90, 100, 110, int(255 * qa)), anchor="lm")
            d.text((130, 1130 + yo), "\u201cMeticulously maintained", font=BCS(58), fill=(*NAVY, int(255 * qa)), anchor="lm")
            d.text((130, 1200 + yo), "by its original owner\u2026\u201d", font=BCS(58), fill=(*NAVY, int(255 * qa)), anchor="lm")
        return
    a = ease((tt - T_B2 - 0.1) / 0.3) * (1 - ease((tt - T_LOOK) / 0.2))
    if a <= 0: return
    yo = lerp(40, 0, eout((tt - T_B2 - 0.1) / 0.35))
    panel(d, (64, 360 + yo, 948, 1180 + yo), a, sub="SAFETY RECORD")
    r1 = ease((tt - wt(2, 4)) / 0.3) * a
    if r1 > 0:
        d.text((110, 520 + yo), "FEDERAL ACCIDENT RECORD", font=SMB(32), fill=(*GREY, int(255 * r1)), anchor="lm")
        d.text((110, 610 + yo), "AUG 6, 2024", font=BCB(104), fill=(*WHITE, int(255 * r1)), anchor="lm")
        d.text((110, 700 + yo), "SALEM, INDIANA \u00b7 NTSB CEN24LA309", font=SMB(28), fill=(*OFF, int(255 * r1)), anchor="lm")
        d.text((110, 748 + yo), "SERIAL 2336 MATCHES THE AD", font=SMR(26), fill=(*OFF, int(255 * r1)), anchor="lm")
    r2 = ease((tt - wt(2, 10)) / 0.25) * a
    if r2 > 0:
        d.text((110, 840 + yo), "DAMAGE", font=SMB(30), fill=(*GREY, int(255 * r2)), anchor="lm")
        d.text((110, 925 + yo), "SUBSTANTIAL", font=BCB(110), fill=(*CYAN, int(255 * r2)), anchor="lm")
        d.text((110, 1000 + yo), "3 ABOARD \u00b7 NO INJURIES", font=SMB(28), fill=(*OFF, int(255 * r2)), anchor="lm")
    stamp(im, 700, 1112 + yo, "NOT IN THE AD", ease((tt - wt(2, 10) - 0.3) / 0.25) * a, ang=-6, col=WHITE, size=64)

def scene_c172s(im, tt):
    """WHAT THE AD LEFT OUT (2026-10-30): N20818, 2020 Cessna 172S Skyhawk SP, dealer ad 257843429 at $599,000,
    "Zero (0) SMOH, Zero (0) Since New Prop, New Paint"; NTSB CEN23LA394, Sep 2 2023, Englewood CO, substantial damage,
    2 minor injuries, instructional flight, serial 172S12579 matched. Photos are the model (registrations blurred)."""
    hook = tt < T_B2 + 0.3
    im.alpha_composite(blur_backdrop(f"{PH}/hook.jpg" if hook else f"{PH}/find.jpg", 0.5 if hook else 0.36))
    im.alpha_composite(GRAD)
    d = ImageDraw.Draw(im, "RGBA")
    brand_bug(im)
    if tt < T_B2 + 0.25:
        fade = 1 - ease((tt - T_B2) / 0.25)
        chip(d, W / 2, 360, "FOR SALE NOW", fade, anchor="c")
        shadow_text(d, (W / 2, 460), "2020 CESSNA 172S SKYHAWK", BCB(84), OFF, fade)
        punch(im, (W / 2, 640), "$599,000", BCB(236), tt, 0.0, fade)
        if fade > 0.02:
            card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            photo_card(card, f"{PH}/hook.jpg", (70, 790, 1010, 1180), tt, 0, T_B2)
            if fade < 1: card.putalpha(card.getchannel("A").point(lambda v: int(v * fade)))
            im.alpha_composite(card)
        d = ImageDraw.Draw(im, "RGBA")
        qa = ease((tt - wt(1, 10)) / 0.25) * fade
        if qa > 0:
            yo = lerp(30, 0, eout((tt - wt(1, 10)) / 0.3))
            d.rounded_rectangle([90, 1010 + yo, 940, 1270 + yo], radius=22, fill=(226, 232, 236, int(240 * qa)))
            d.text((130, 1056 + yo), "FROM THE AD", font=SMB(26), fill=(90, 100, 110, int(255 * qa)), anchor="lm")
            d.text((130, 1130 + yo), "\u201cZero SMOH, zero since new prop,", font=BCS(58), fill=(*NAVY, int(255 * qa)), anchor="lm")
            d.text((130, 1200 + yo), "new paint\u2026\u201d", font=BCS(58), fill=(*NAVY, int(255 * qa)), anchor="lm")
        return
    a = ease((tt - T_B2 - 0.1) / 0.3) * (1 - ease((tt - T_LOOK) / 0.2))
    if a <= 0: return
    yo = lerp(40, 0, eout((tt - T_B2 - 0.1) / 0.35))
    panel(d, (64, 360 + yo, 948, 1180 + yo), a, sub="SAFETY RECORD")
    r1 = ease((tt - wt(2, 4)) / 0.3) * a
    if r1 > 0:
        d.text((110, 520 + yo), "FEDERAL ACCIDENT RECORD", font=SMB(32), fill=(*GREY, int(255 * r1)), anchor="lm")
        d.text((110, 610 + yo), "SEP 2, 2023", font=BCB(104), fill=(*WHITE, int(255 * r1)), anchor="lm")
        d.text((110, 700 + yo), "ENGLEWOOD, COLORADO \u00b7 NTSB CEN23LA394", font=SMB(28), fill=(*OFF, int(255 * r1)), anchor="lm")
        d.text((110, 748 + yo), "SERIAL 172S12579 MATCHES THE AD", font=SMR(26), fill=(*OFF, int(255 * r1)), anchor="lm")
    r2 = ease((tt - wt(2, 10)) / 0.25) * a
    if r2 > 0:
        d.text((110, 840 + yo), "DAMAGE", font=SMB(30), fill=(*GREY, int(255 * r2)), anchor="lm")
        d.text((110, 925 + yo), "SUBSTANTIAL", font=BCB(110), fill=(*CYAN, int(255 * r2)), anchor="lm")
        d.text((110, 1000 + yo), "TRAINING FLIGHT \u00b7 2 MINOR INJURIES", font=SMB(28), fill=(*OFF, int(255 * r2)), anchor="lm")
    stamp(im, 700, 1112 + yo, "NOT IN THE AD", ease((tt - wt(2, 10) - 0.3) / 0.25) * a, ang=-6, col=WHITE, size=64)

def scene_c182p(im, tt):
    """WHAT THE AD LEFT OUT (2026-11-09): N9802E, 1975 Cessna 182P Skylane, dealer ad tap_2456163 (Livermore CA) at $169,950,
    "factory brand new engine and factory brand new propeller with only 58 hours since new"; NTSB WPR22LA252, Jul 14 2022,
    San Martin CA, substantial damage, 2 aboard, no injuries, personal flight, serial 18263916 matched. Photos are the model
    (1974 182P N182SC hook, 182P G-CBVX backdrop; registrations blurred)."""
    hook = tt < T_B2 + 0.3
    im.alpha_composite(blur_backdrop(f"{PH}/hook.jpg" if hook else f"{PH}/find.jpg", 0.5 if hook else 0.36))
    im.alpha_composite(GRAD)
    d = ImageDraw.Draw(im, "RGBA")
    brand_bug(im)
    if tt < T_B2 + 0.25:
        fade = 1 - ease((tt - T_B2) / 0.25)
        chip(d, W / 2, 360, "FOR SALE NOW", fade, anchor="c")
        shadow_text(d, (W / 2, 460), "1975 CESSNA 182P SKYLANE", BCB(84), OFF, fade)
        punch(im, (W / 2, 640), "$169,950", BCB(236), tt, 0.0, fade)
        if fade > 0.02:
            card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            photo_card(card, f"{PH}/hook.jpg", (70, 790, 1010, 1180), tt, 0, T_B2)
            if fade < 1: card.putalpha(card.getchannel("A").point(lambda v: int(v * fade)))
            im.alpha_composite(card)
        d = ImageDraw.Draw(im, "RGBA")
        qa = ease((tt - wt(1, 8)) / 0.25) * fade
        if qa > 0:
            yo = lerp(30, 0, eout((tt - wt(1, 8)) / 0.3))
            d.rounded_rectangle([90, 1010 + yo, 940, 1270 + yo], radius=22, fill=(226, 232, 236, int(240 * qa)))
            d.text((130, 1056 + yo), "FROM THE AD", font=SMB(26), fill=(90, 100, 110, int(255 * qa)), anchor="lm")
            d.text((130, 1130 + yo), "\u201cFactory brand new engine and", font=BCS(58), fill=(*NAVY, int(255 * qa)), anchor="lm")
            d.text((130, 1200 + yo), "factory brand new propeller\u2026\u201d", font=BCS(58), fill=(*NAVY, int(255 * qa)), anchor="lm")
        return
    a = ease((tt - T_B2 - 0.1) / 0.3) * (1 - ease((tt - T_LOOK) / 0.2))
    if a <= 0: return
    yo = lerp(40, 0, eout((tt - T_B2 - 0.1) / 0.35))
    panel(d, (64, 360 + yo, 948, 1180 + yo), a, sub="SAFETY RECORD")
    r1 = ease((tt - wt(2, 4)) / 0.3) * a
    if r1 > 0:
        d.text((110, 520 + yo), "FEDERAL ACCIDENT RECORD", font=SMB(32), fill=(*GREY, int(255 * r1)), anchor="lm")
        d.text((110, 610 + yo), "JUL 14, 2022", font=BCB(104), fill=(*WHITE, int(255 * r1)), anchor="lm")
        d.text((110, 700 + yo), "SAN MARTIN, CALIFORNIA \u00b7 NTSB WPR22LA252", font=SMB(28), fill=(*OFF, int(255 * r1)), anchor="lm")
        d.text((110, 748 + yo), "SERIAL 18263916 MATCHES THE AD", font=SMR(26), fill=(*OFF, int(255 * r1)), anchor="lm")
    r2 = ease((tt - wt(2, 10)) / 0.25) * a
    if r2 > 0:
        d.text((110, 840 + yo), "DAMAGE", font=SMB(30), fill=(*GREY, int(255 * r2)), anchor="lm")
        d.text((110, 925 + yo), "SUBSTANTIAL", font=BCB(110), fill=(*CYAN, int(255 * r2)), anchor="lm")
        d.text((110, 1000 + yo), "PERSONAL FLIGHT \u00b7 NO INJURIES", font=SMB(28), fill=(*OFF, int(255 * r2)), anchor="lm")
    stamp(im, 700, 1112 + yo, "NOT IN THE AD", ease((tt - wt(2, 10) - 0.3) / 0.25) * a, ang=-6, col=WHITE, size=64)

def scene_sr20bm(im, tt):
    """WHAT THE AD LEFT OUT (2026-11-03): N190BM, 2023 Cirrus SR20 G6, dealer ad 261520569 (Provo UT) at $499,900
    since Oct 21, "beautifully equipped 2023 Cirrus SR20 G6", 395 h since new; NTSB WPR23LA358, Sep 27 2023, Salt Lake City UT,
    substantial damage, instructional flight, no injuries, serial 9381 matched. Photos are the model (registrations blurred)."""
    hook = tt < T_B2 + 0.3
    im.alpha_composite(blur_backdrop(f"{PH}/hook.jpg" if hook else f"{PH}/find.jpg", 0.5 if hook else 0.36))
    im.alpha_composite(GRAD)
    d = ImageDraw.Draw(im, "RGBA")
    brand_bug(im)
    if tt < T_B2 + 0.25:
        fade = 1 - ease((tt - T_B2) / 0.25)
        chip(d, W / 2, 360, "FOR SALE NOW", fade, anchor="c")
        shadow_text(d, (W / 2, 460), "2023 CIRRUS SR20 G6", BCB(84), OFF, fade)
        punch(im, (W / 2, 640), "$499,900", BCB(236), tt, 0.0, fade)
        if fade > 0.02:
            card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            photo_card(card, f"{PH}/hook.jpg", (70, 790, 1010, 1180), tt, 0, T_B2)
            if fade < 1: card.putalpha(card.getchannel("A").point(lambda v: int(v * fade)))
            im.alpha_composite(card)
        d = ImageDraw.Draw(im, "RGBA")
        qa = ease((tt - wt(1, 7)) / 0.25) * fade
        if qa > 0:
            yo = lerp(30, 0, eout((tt - wt(1, 7)) / 0.3))
            d.rounded_rectangle([90, 1010 + yo, 940, 1270 + yo], radius=22, fill=(226, 232, 236, int(240 * qa)))
            d.text((130, 1056 + yo), "FROM THE AD", font=SMB(26), fill=(90, 100, 110, int(255 * qa)), anchor="lm")
            d.text((130, 1130 + yo), "\u201cBeautifully equipped 2023", font=BCS(58), fill=(*NAVY, int(255 * qa)), anchor="lm")
            d.text((130, 1200 + yo), "Cirrus SR20 G6\u2026\u201d", font=BCS(58), fill=(*NAVY, int(255 * qa)), anchor="lm")
        return
    a = ease((tt - T_B2 - 0.1) / 0.3) * (1 - ease((tt - T_LOOK) / 0.2))
    if a <= 0: return
    yo = lerp(40, 0, eout((tt - T_B2 - 0.1) / 0.35))
    panel(d, (64, 360 + yo, 948, 1180 + yo), a, sub="SAFETY RECORD")
    r1 = ease((tt - wt(2, 4)) / 0.3) * a
    if r1 > 0:
        d.text((110, 520 + yo), "FEDERAL ACCIDENT RECORD", font=SMB(32), fill=(*GREY, int(255 * r1)), anchor="lm")
        d.text((110, 610 + yo), "SEP 27, 2023", font=BCB(104), fill=(*WHITE, int(255 * r1)), anchor="lm")
        d.text((110, 700 + yo), "SALT LAKE CITY, UTAH \u00b7 NTSB WPR23LA358", font=SMB(28), fill=(*OFF, int(255 * r1)), anchor="lm")
        d.text((110, 748 + yo), "SERIAL 9381 MATCHES THE AD", font=SMR(26), fill=(*OFF, int(255 * r1)), anchor="lm")
    r2 = ease((tt - wt(2, 10)) / 0.25) * a
    if r2 > 0:
        d.text((110, 840 + yo), "DAMAGE", font=SMB(30), fill=(*GREY, int(255 * r2)), anchor="lm")
        d.text((110, 925 + yo), "SUBSTANTIAL", font=BCB(110), fill=(*CYAN, int(255 * r2)), anchor="lm")
        d.text((110, 1000 + yo), "TRAINING FLIGHT \u00b7 NO INJURIES", font=SMB(28), fill=(*OFF, int(255 * r2)), anchor="lm")
    stamp(im, 700, 1112 + yo, "NOT IN THE AD", ease((tt - wt(2, 10) - 0.3) / 0.25) * a, ang=-6, col=WHITE, size=64)

def scene_a36cut(im, tt):
    """PRICE JUMP (down, same ad): N614MM 1980 A36, dealer ad 259025415. $310,000 Aug 5 -> $285,000 Aug 15
    -> $269,000 Sep 11 -> $229,000 Oct 15 (three cuts, -$81,000). Photos are the model (registrations blurred)."""
    hook = tt < T_B2 + 0.3
    im.alpha_composite(blur_backdrop(f"{PH}/a36j-b.jpg" if hook else f"{PH}/a36m-b.jpg", 0.5 if hook else 0.34))
    im.alpha_composite(GRAD)
    d = ImageDraw.Draw(im, "RGBA")
    brand_bug(im)
    if tt < T_B2 + 0.25:
        fade = 1 - ease((tt - T_B2) / 0.25)
        chip(d, W / 2, 360, "FOR SALE NOW", fade, anchor="c")
        shadow_text(d, (W / 2, 460), "1980 BEECHCRAFT A36 BONANZA", BCB(76), OFF, fade)
        punch(im, (W / 2, 640), "$229,000", BCB(236), tt, 0.0, fade)
        if fade > 0.02:
            card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            photo_card(card, f"{PH}/a36j-b.jpg", (70, 800, 1010, 1197), tt, 0, T_B2)
            if fade < 1: card.putalpha(card.getchannel("A").point(lambda v: int(v * fade)))
            im.alpha_composite(card)
        d = ImageDraw.Draw(im, "RGBA")
        la = ease((tt - wt(1, 5)) / 0.2) * fade
        if la > 0:
            chip(d, W / 2, 1250, "DEALER AD \u00b7 LISTED AUG 5", la, anchor="c", f=SMB(30), col=OFF, outline=GREY)
        return
    a = ease((tt - T_B2 - 0.1) / 0.3) * (1 - ease((tt - T_LOOK) / 0.2))
    if a <= 0: return
    yo = lerp(40, 0, eout((tt - T_B2 - 0.1) / 0.35))
    panel(d, (64, 330 + yo, 948, 1230 + yo), a, sub="PRICE HISTORY \u00b7 ONE AD")
    pts = [(0.0, 310000, "AUG 5"), (0.22, 285000, "AUG 15"), (0.50, 269000, "SEP 11"), (0.78, 229000, "OCT 15")]
    box = (120, 560 + yo, 880, 1000 + yo)
    ymin, ymax = 205000, 330000
    # dashed guide at the original ask
    ga = ease((tt - wt(2, 10)) / 0.3) * a
    X0 = lambda f: box[0] + f * (box[2] - box[0])
    Y0 = lambda v: box[3] - (v - ymin) / (ymax - ymin) * (box[3] - box[1])
    if ga > 0:
        xx = 0.22
        while xx < 1.0:
            d.line([(X0(xx), Y0(310000)), (X0(min(xx + 0.02, 1.0)), Y0(310000))], fill=(*GREY, int(170 * ga)), width=3); xx += 0.04
    X, Y = step_chart(d, box, pts, wt(2, 5), wt(2, 12), tt, ymin, ymax, a)
    # -$81,000 bracket at the right edge + badge in the empty lower-left
    ba = ease((tt - wt(2, 12)) / 0.3) * a
    if ba > 0:
        xb = 915; ya, yb = Y(310000), Y(229000)
        d.line([xb, ya, xb, yb], fill=(*CYAN, int(255 * ba)), width=5)
        d.line([xb - 16, ya, xb, ya], fill=(*CYAN, int(255 * ba)), width=5)
        d.line([xb - 16, yb, xb, yb], fill=(*CYAN, int(255 * ba)), width=5)
        v = counter(81000, tt, wt(2, 12), 0.5)
        yc = Y(232000)
        d.rounded_rectangle([130, yc - 42, 420, yc + 42], radius=12, fill=(8, 20, 31, int(230 * ba)), outline=(*CYAN, int(200 * ba)), width=3)
        d.text((275, yc), "-" + money(round(v / 100) * 100), font=BCB(64), fill=(*CYAN, int(255 * ba)), anchor="mm")
    c1 = ease((tt - wt(2, 3)) / 0.2) * a; c2 = ease((tt - wt(2, 4)) / 0.2) * a
    if c1 > 0: chip(d, 110, 1150 + yo, "SAME AD", c1, f=SMB(28))
    if c2 > 0: chip(d, 300, 1150 + yo, "SAME DEALER", c2, f=SMB(28))
    stamp(im, 700, 1150 + yo, "3 PRICE CUTS", ease((tt - wt(2, 12) - 0.15) / 0.25) * a, ang=-4, col=WHITE, size=54)

def scene_f33a(im, tt):
    """PRICE JUMP (down, same ad): N22099 1978 F33A, dealer ad 260580053 (Raleigh NC). $345,000 first recorded Sep 25
    -> $299,500 Oct 1 -> $279,900 Oct 15 -> $250,000 Oct 21 (three cuts in 26 days, -$95,000). Model photos, registrations blurred."""
    hook = tt < T_B2 + 0.3
    im.alpha_composite(blur_backdrop(f"{PH}/f33a-hook.jpg" if hook else f"{PH}/f33a-bg.jpg", 0.5 if hook else 0.34))
    im.alpha_composite(GRAD)
    d = ImageDraw.Draw(im, "RGBA")
    brand_bug(im)
    if tt < T_B2 + 0.25:
        fade = 1 - ease((tt - T_B2) / 0.25)
        chip(d, W / 2, 360, "FOR SALE NOW", fade, anchor="c")
        shadow_text(d, (W / 2, 460), "1978 BEECHCRAFT F33A BONANZA", BCB(76), OFF, fade)
        punch(im, (W / 2, 640), "$250,000", BCB(236), tt, 0.0, fade)
        if fade > 0.02:
            card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            photo_card(card, f"{PH}/f33a-hook.jpg", (70, 800, 1010, 1197), tt, 0, T_B2)
            if fade < 1: card.putalpha(card.getchannel("A").point(lambda v: int(v * fade)))
            im.alpha_composite(card)
        d = ImageDraw.Draw(im, "RGBA")
        la = ease((tt - wt(1, 5)) / 0.2) * fade
        if la > 0:
            chip(d, W / 2, 1250, "DEALER AD \u00b7 LISTED SEP 25", la, anchor="c", f=SMB(30), col=OFF, outline=GREY)
        return
    a = ease((tt - T_B2 - 0.1) / 0.3) * (1 - ease((tt - T_LOOK) / 0.2))
    if a <= 0: return
    yo = lerp(40, 0, eout((tt - T_B2 - 0.1) / 0.35))
    panel(d, (64, 330 + yo, 948, 1230 + yo), a, sub="PRICE HISTORY \u00b7 ONE AD")
    pts = [(0.0, 345000, "SEP 25"), (0.25, 299500, "OCT 1"), (0.55, 279900, "OCT 15"), (0.78, 250000, "OCT 21")]
    box = (120, 560 + yo, 880, 1000 + yo)
    ymin, ymax = 225000, 365000
    ga = ease((tt - wt(2, 10)) / 0.3) * a
    X0 = lambda f: box[0] + f * (box[2] - box[0])
    Y0 = lambda v: box[3] - (v - ymin) / (ymax - ymin) * (box[3] - box[1])
    if ga > 0:
        xx = 0.25
        while xx < 1.0:
            d.line([(X0(xx), Y0(345000)), (X0(min(xx + 0.02, 1.0)), Y0(345000))], fill=(*GREY, int(170 * ga)), width=3); xx += 0.04
    X, Y = step_chart(d, box, pts, wt(2, 1), wt(2, 11), tt, ymin, ymax, a)   # start on "September" so the panel is never empty
    ba = ease((tt - wt(2, 11)) / 0.3) * a
    if ba > 0:
        xb = 915; ya, yb = Y(345000), Y(250000)
        d.line([xb, ya, xb, yb], fill=(*CYAN, int(255 * ba)), width=5)
        d.line([xb - 16, ya, xb, ya], fill=(*CYAN, int(255 * ba)), width=5)
        d.line([xb - 16, yb, xb, yb], fill=(*CYAN, int(255 * ba)), width=5)
        v = counter(95000, tt, wt(2, 11), 0.5)
        yc = Y(250000)
        d.rounded_rectangle([130, yc - 42, 420, yc + 42], radius=12, fill=(8, 20, 31, int(230 * ba)), outline=(*CYAN, int(200 * ba)), width=3)
        d.text((275, yc), "-" + money(round(v / 100) * 100), font=BCB(64), fill=(*CYAN, int(255 * ba)), anchor="mm")
    c1 = ease((tt - wt(2, 4)) / 0.2) * a; c2 = ease((tt - wt(2, 5)) / 0.2) * a
    if c1 > 0: chip(d, 110, 1150 + yo, "SAME AD", c1, f=SMB(28))
    if c2 > 0: chip(d, 300, 1150 + yo, "SAME DEALER", c2, f=SMB(28))
    stamp(im, 742, 1150 + yo, "3 CUTS IN 26 DAYS", ease((tt - wt(2, 14)) / 0.25) * a, ang=-4, col=WHITE, size=40)

def scene_g36up(im, tt):
    """PRICE HISTORY (up): N6980B 2007 G36, serial E-3780, same dealer (Lexington KY), five priced ads:
    $624,900 May 23 -> $599,900 Jul 7 -> $579,900 Jul 29 -> $549,900 Aug 29 (last seen Sep 19) -> off the market ->
    $699,900 Oct 15 with a zero-time engine (+$150,000 vs the September ask). Model photos, registrations blurred."""
    hook = tt < T_B2 + 0.3
    im.alpha_composite(blur_backdrop(f"{PH}/g36up-hook.jpg" if hook else f"{PH}/g36up-bg.jpg", 0.5 if hook else 0.34))
    im.alpha_composite(GRAD)
    d = ImageDraw.Draw(im, "RGBA")
    brand_bug(im)
    if tt < T_B2 + 0.25:
        fade = 1 - ease((tt - T_B2) / 0.25)
        chip(d, W / 2, 360, "FOR SALE NOW", fade, anchor="c")
        shadow_text(d, (W / 2, 460), "2007 BEECHCRAFT G36 BONANZA", BCB(78), OFF, fade)
        punch(im, (W / 2, 640), "$699,900", BCB(236), tt, 0.0, fade)
        if fade > 0.02:
            card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            photo_card(card, f"{PH}/g36up-hook.jpg", (70, 800, 1010, 1197), tt, 0, T_B2)
            if fade < 1: card.putalpha(card.getchannel("A").point(lambda v: int(v * fade)))
            im.alpha_composite(card)
        d = ImageDraw.Draw(im, "RGBA")
        la = ease((tt - wt(1, 5)) / 0.2) * fade
        if la > 0:
            chip(d, W / 2, 1250, "DEALER AD \u00b7 LISTED OCT 15", la, anchor="c", f=SMB(30), col=OFF, outline=GREY)
        if fade > 0.02:   # only free exact-model photo is a navy G36 (public domain): label it, as in the Nov 2 G36 twins Short
            d.text((990, 1182), "PHOTO: REPRESENTATIVE G36", font=SMR(20), fill=(*OFF, int(220 * fade)), anchor="rs")
        return
    a = ease((tt - T_B2 - 0.1) / 0.3) * (1 - ease((tt - T_LOOK) / 0.2))
    if a <= 0: return
    yo = lerp(40, 0, eout((tt - T_B2 - 0.1) / 0.35))
    panel(d, (64, 330 + yo, 948, 1230 + yo), a, sub="PRICE HISTORY \u00b7 5 ADS")
    gx0, gx1, gy0, gy1 = 120, 880, 600 + yo, 1000 + yo
    ymin, ymax = 500000, 740000
    X = lambda f: gx0 + f * (gx1 - gx0)
    Y = lambda v: gy1 - (v - ymin) / (ymax - ymin) * (gy1 - gy0)
    F_OFF, F_UP = 0.70, 0.86          # Sep 19 last seen, Oct 15 relisted (day 119 and 145 of 167 since May 23)
    # cuts: May 23 / Jul 7 / Jul 29 / Aug 29 on a sub-box that ends at Sep 19 (step_chart runs its last step to the box edge)
    sub = (gx0, gy0, X(F_OFF), gy1)
    rf = lambda f: f / F_OFF
    pts = [(rf(0.0), 624900, "MAY 23"), (rf(0.27), 599900, False), (rf(0.40), 579900, False), (rf(0.59), 549900, False)]
    step_chart(d, sub, pts, wt(2, 0), wt(2, 7, True), tt, ymin, ymax, a)
    la4 = ease((tt - wt(2, 7, True) + 0.05) / 0.25) * a   # last cut: label below the line (above it collides with the step)
    if la4 > 0:
        d.ellipse([X(0.59) - 9, Y(549900) - 9, X(0.59) + 9, Y(549900) + 9], fill=(*OFF, int(255 * la4)))
        d.text((X(0.59) - 14, Y(549900) + 44), "$549,900", font=SMB(28), fill=(*OFF, int(255 * la4)), anchor="ls")
        d.text((X(0.59), gy1 + 44), "AUG 29", font=SMR(24), fill=(*GREY, int(255 * la4)), anchor="ms")
    # off the market Sep 19 -> Oct 15 (dashed)
    p2 = min(max((tt - wt(2, 7, True) + 0.1) / 0.35, 0), 1)
    if p2 > 0:
        xe = lerp(F_OFF, F_UP, p2); xx = F_OFF
        while xx < xe:
            d.line([(X(xx), Y(549900)), (X(min(xx + 0.015, xe)), Y(549900))], fill=(*GREY, int(200 * a)), width=4); xx += 0.03
    # relisted higher on "Now"
    p3 = min(max((tt - wt(2, 8)) / 0.5, 0), 1)
    if p3 > 0:
        yd = lerp(Y(549900), Y(699900), eout(min(p3 * 1.6, 1)))
        d.line([(X(F_UP), Y(549900)), (X(F_UP), yd)], fill=(*WHITE, int(255 * a)), width=11)
        if p3 > 0.6:
            q = (p3 - 0.6) / 0.4
            d.line([(X(F_UP), Y(699900)), (X(lerp(F_UP, 1.0, q)), Y(699900))], fill=(*WHITE, int(255 * a)), width=11)
            d.ellipse([X(F_UP) - 10, Y(699900) - 10, X(F_UP) + 10, Y(699900) + 10], fill=(*OFF, int(255 * a)))
            d.text((X(F_UP) + 16, Y(699900) + 46), "$699,900", font=SMB(30), fill=(*WHITE, int(255 * a)), anchor="ls")
            d.text((X(F_UP), gy1 + 44), "OCT 15", font=SMR(24), fill=(*GREY, int(255 * a)), anchor="ms")
    ba = ease((tt - wt(2, 9)) / 0.3) * a
    if ba > 0:
        v = counter(150000, tt, wt(2, 9), 0.5)
        ym = Y(699900) + 6
        d.rounded_rectangle([X(F_UP) - 330, ym - 42, X(F_UP) - 40, ym + 42], radius=12, fill=(8, 20, 31, int(230 * ba)), outline=(*WHITE, int(200 * ba)), width=3)
        d.text((X(F_UP) - 185, ym), "+" + money(round(v / 100) * 100), font=BCB(64), fill=(*WHITE, int(255 * ba)), anchor="mm")
    c1 = ease((tt - wt(2, 2)) / 0.2) * a; c2 = ease((tt - wt(2, 11)) / 0.2) * a
    if c1 > 0: chip(d, 110, 1150 + yo, "SAME DEALER", c1, f=SMB(28))
    if c2 > 0: chip(d, 370, 1150 + yo, "ZERO-HOUR ENGINE", c2, f=SMB(28))

def scene_sr22tup(im, tt):
    """PRICE HISTORY (up): N784RJ 2014 SR22T G5, serial 0705, same dealer (Santa Ana CA), two priced ads:
    $518,900 Apr 18 -> Jun 27 (no change, 'higher time engine') -> off the market -> $664,900 since Sep 3 with a
    September 2026 overhauled engine (+$146,000), unchanged since. Model photos, registrations blurred."""
    hook = tt < T_B2 + 0.3
    im.alpha_composite(blur_backdrop(f"{PH}/sr22tup-hook.jpg" if hook else f"{PH}/sr22tup-bg.jpg", 0.5 if hook else 0.34))
    im.alpha_composite(GRAD)
    d = ImageDraw.Draw(im, "RGBA")
    brand_bug(im)
    if tt < T_B2 + 0.25:
        fade = 1 - ease((tt - T_B2) / 0.25)
        chip(d, W / 2, 360, "FOR SALE NOW", fade, anchor="c")
        shadow_text(d, (W / 2, 460), "2014 CIRRUS SR22T", BCB(84), OFF, fade)
        punch(im, (W / 2, 640), "$664,900", BCB(236), tt, 0.0, fade)
        if fade > 0.02:
            card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            photo_card(card, f"{PH}/sr22tup-hook.jpg", (70, 800, 1010, 1197), tt, 0, T_B2)
            if fade < 1: card.putalpha(card.getchannel("A").point(lambda v: int(v * fade)))
            im.alpha_composite(card)
        d = ImageDraw.Draw(im, "RGBA")
        la = ease((tt - wt(1, 6)) / 0.2) * fade
        if la > 0:
            chip(d, W / 2, 1250, "DEALER AD \u00b7 LISTED SEP 3", la, anchor="c", f=SMB(30), col=OFF, outline=GREY)
        if fade > 0.02:
            d.text((990, 1182), "PHOTO: REPRESENTATIVE SR22T", font=SMR(20), fill=(*OFF, int(220 * fade)), anchor="rs")
        return
    a = ease((tt - T_B2 - 0.1) / 0.3) * (1 - ease((tt - T_LOOK) / 0.2))
    if a <= 0: return
    yo = lerp(40, 0, eout((tt - T_B2 - 0.1) / 0.35))
    panel(d, (64, 330 + yo, 948, 1230 + yo), a, sub="PRICE HISTORY \u00b7 2 ADS")
    gx0, gx1, gy0, gy1 = 120, 880, 600 + yo, 1000 + yo
    ymin, ymax = 440000, 720000
    X = lambda f: gx0 + f * (gx1 - gx0)
    Y = lambda v: gy1 - (v - ymin) / (ymax - ymin) * (gy1 - gy0)
    F_OFF, F_UP = 0.33, 0.68          # Jun 27 last seen, Sep 3 relisted (day 70 and 138 of 209 since Apr 18)
    # first ad: flat $518,900 Apr 18 -> Jun 27, drawn on "June"
    p1 = min(max((tt - wt(2, 0)) / 0.45, 0), 1)
    if p1 > 0:
        d.line([(X(0), Y(518900)), (X(F_OFF * eout(p1)), Y(518900))], fill=(*CYAN, int(255 * a)), width=9)
        d.ellipse([X(0) - 9, Y(518900) - 9, X(0) + 9, Y(518900) + 9], fill=(*CYAN, int(255 * a)))
        d.text((X(0), gy1 + 44), "APR 18", font=SMR(24), fill=(*GREY, int(255 * a)), anchor="ls")
    la1 = ease((tt - wt(2, 4)) / 0.25) * a
    if la1 > 0:
        d.ellipse([X(F_OFF) - 9, Y(518900) - 9, X(F_OFF) + 9, Y(518900) + 9], fill=(*OFF, int(255 * la1)))
        d.text((X(0), Y(518900) + 50), "$518,900", font=SMB(30), fill=(*OFF, int(255 * la1)), anchor="ls")
        d.text((X(F_OFF), gy1 + 44), "JUN 27", font=SMR(24), fill=(*GREY, int(255 * la1)), anchor="ms")
    # off the market Jun 27 -> Sep 3 (dashed)
    p2 = min(max((tt - wt(2, 7, True) + 0.1) / 0.35, 0), 1)
    if p2 > 0:
        xe = lerp(F_OFF, F_UP, p2); xx = F_OFF
        while xx < xe:
            d.line([(X(xx), Y(518900)), (X(min(xx + 0.015, xe)), Y(518900))], fill=(*GREY, int(200 * a)), width=4); xx += 0.03
        if p2 >= 1:
            d.text((X((F_OFF + F_UP) / 2), Y(518900) + 46), "OFF MARKET", font=SMR(22), fill=(*GREY, int(220 * a)), anchor="ms")
    # relisted higher on "Now"
    p3 = min(max((tt - wt(2, 8)) / 0.5, 0), 1)
    if p3 > 0:
        yd = lerp(Y(518900), Y(664900), eout(min(p3 * 1.6, 1)))
        d.line([(X(F_UP), Y(518900)), (X(F_UP), yd)], fill=(*WHITE, int(255 * a)), width=11)
        if p3 > 0.6:
            q = (p3 - 0.6) / 0.4
            d.line([(X(F_UP), Y(664900)), (X(lerp(F_UP, 1.0, q)), Y(664900))], fill=(*WHITE, int(255 * a)), width=11)
            d.ellipse([X(F_UP) - 10, Y(664900) - 10, X(F_UP) + 10, Y(664900) + 10], fill=(*OFF, int(255 * a)))
            d.text((X(F_UP) + 16, Y(664900) + 46), "$664,900", font=SMB(30), fill=(*WHITE, int(255 * a)), anchor="ls")
            d.text((X(F_UP), gy1 + 44), "SEP 3", font=SMR(24), fill=(*GREY, int(255 * a)), anchor="ms")
    ba = ease((tt - wt(2, 9)) / 0.3) * a
    if ba > 0:
        v = counter(146000, tt, wt(2, 9), 0.5)
        ym = Y(664900) + 6
        d.rounded_rectangle([X(F_UP) - 330, ym - 42, X(F_UP) - 40, ym + 42], radius=12, fill=(8, 20, 31, int(230 * ba)), outline=(*WHITE, int(200 * ba)), width=3)
        d.text((X(F_UP) - 185, ym), "+" + money(round(v / 100) * 100), font=BCB(64), fill=(*WHITE, int(255 * ba)), anchor="mm")
    c1 = ease((tt - wt(2, 2)) / 0.2) * a; c2 = ease((tt - wt(2, 11)) / 0.2) * a
    if c1 > 0: chip(d, 110, 1150 + yo, "SAME DEALER", c1, f=SMB(28))
    if c2 > 0: chip(d, 370, 1150 + yo, "ENGINE OVERHAULED SEP 2026", c2, f=SMB(28))

def scene_sr20g6(im, tt):
    """SAME PRICE TWINS: Cirrus SR20 G6s at $489,900. A = N665M (2022, 740 h, cut twice: $534,900 Apr 16 ->
    $514,900 Jun 2 -> $489,900 Sep 29); B = N34AS (2021, 1,785 h, unchanged since Apr 13). No accident record on either.
    Photos are the model (registrations blurred), not the subject tails."""
    HH = 960
    dark = 0.62 if tt < T_B2 else 0.36
    LA = bg_layer(f"{PH}/a2.jpg", 0.35, dark=dark, size=(W, HH))
    LB = bg_layer(f"{PH}/b.jpg", 0.55, dark=dark, size=(W, HH))
    paste_bg(im, LA, tt, 0, T_LOOK, size=(W, HH), box=(0, 0))
    paste_bg(im, LB, tt, 0, T_LOOK, size=(W, HH), box=(0, HH), zoom_in=False)
    im.alpha_composite(GRAD)
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle([0, HH - 3, W, HH + 3], fill=(*CYAN, 255))
    brand_bug(im)
    fade = 1 - ease((tt - T_LOOK) / 0.2)
    if fade <= 0: return
    if tt < T_B2 + 0.25:
        pf = (1 - ease((tt - T_B2) / 0.25)) * fade
        for yy, lab in ((360, "A · 2022 CIRRUS SR20 G6"), (1040, "B · 2021 CIRRUS SR20 G6")):
            d.rounded_rectangle([70, yy - 34, 70 + d.textlength(lab, font=SMB(30)) + 40, yy + 34], radius=12,
                                fill=(8, 20, 31, int(200 * pf)))
            d.text((90, yy), lab, font=SMB(30), fill=(*OFF, int(255 * pf)), anchor="lm")
        for yy, t0 in ((580, 0.0), (1225, 0.12)):   # price on screen from the first frame (spec)
            punch(im, (W / 2, yy), "$489,900", BCB(190), tt, t0, pf)
        stamp(im, W / 2, HH, "SAME PRICE", ease((tt - wt(1, 5)) / 0.25) * pf)
        return
    a = ease((tt - T_B2) / 0.3) * fade
    # A: newer, 740 h, cut twice
    aa = ease((tt - wt(2, 0)) / 0.3) * a
    if aa > 0:
        panel(d, (64, 400, 948, 880), aa, title="A · N665M", sub="PRICE HISTORY")
        step_chart(d, (120, 600, 880, 770),
                   [(0.0, 534900, "APR"), (0.30, 514900, "JUN 2"), (0.72, 489900, "SEP 29")],
                   wt(2, 1), wt(2, 12, True) + 0.25, tt, 480000, 545000, aa)
        ha = ease((tt - wt(2, 4)) / 0.25) * aa
        if ha > 0:
            chip(d, 110, 540, "2022 · 740 HOURS", ha, f=SMB(28))
        ca = ease((tt - wt(2, 11)) / 0.3) * aa
        if ca > 0:
            d.text((900, 540), "CUT TWICE · -$45,000", font=BCB(46), fill=(*CYAN, int(255 * ca)), anchor="rm")
    # B: older, 1,785 h, unchanged since April
    ab = ease((tt - wt(2, 13)) / 0.3) * a
    if ab > 0:
        panel(d, (64, 990, 948, 1335), ab, title="B · N34AS", sub="PRICE HISTORY")
        step_chart(d, (120, 1170, 880, 1230), [(0.0, 489900, "APR 13")],
                   wt(2, 13), wt(2, 18, True), tt, 480000, 545000, ab)
        chip(d, 110, 1112, "2021 · 1,785 HOURS", ab, f=SMB(28))
        ua = ease((tt - wt(2, 16)) / 0.3) * ab
        if ua > 0:
            d.text((900, 1112), "UNCHANGED SINCE APRIL", font=BCB(46), fill=(*CYAN, int(255 * ua)), anchor="rm")

def scene_arrow3(im, tt):
    """SAME PRICE TWINS: Piper Turbo Arrow III (PA-28R-201T) at $134,000. A = N41GF (1977, engine 1,155 h, cut four
    times: $159,000 Apr -> $149,000 Jun 9 -> $145,000 Jul 13 -> $139,000 Aug 29 -> $134,000 Oct 17);
    B = N6089H (1978, engine 511 h, unchanged since Apr 18). No federal accident record on either airframe.
    Photos are the model (registrations blurred), not the subject tails."""
    HH = 960
    dark = 0.62 if tt < T_B2 else 0.36
    LA = bg_layer(f"{PH}/a.jpg", 0.56, dark=dark, size=(W, HH))
    LB = bg_layer(f"{PH}/b.jpg", 0.49, dark=dark, size=(W, HH))
    paste_bg(im, LA, tt, 0, T_LOOK, size=(W, HH), box=(0, 0))
    paste_bg(im, LB, tt, 0, T_LOOK, size=(W, HH), box=(0, HH), zoom_in=False)
    im.alpha_composite(GRAD)
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle([0, HH - 3, W, HH + 3], fill=(*CYAN, 255))
    brand_bug(im)
    fade = 1 - ease((tt - T_LOOK) / 0.2)
    if fade <= 0: return
    if tt < T_B2 + 0.25:
        pf = (1 - ease((tt - T_B2) / 0.25)) * fade
        for yy, lab in ((360, "A · 1977 PIPER TURBO ARROW III"), (1040, "B · 1978 PIPER TURBO ARROW III")):
            d.rounded_rectangle([70, yy - 34, 70 + d.textlength(lab, font=SMB(30)) + 40, yy + 34], radius=12,
                                fill=(8, 20, 31, int(200 * pf)))
            d.text((90, yy), lab, font=SMB(30), fill=(*OFF, int(255 * pf)), anchor="lm")
        for yy, t0 in ((580, 0.0), (1225, 0.12)):   # price on screen from the first frame (spec)
            punch(im, (W / 2, yy), "$134,000", BCB(190), tt, t0, pf)
        stamp(im, W / 2, HH, "SAME PRICE", ease((tt - wt(1, 4)) / 0.25) * pf)
        return
    a = ease((tt - T_B2) / 0.3) * fade
    # A: cut four times. Middle steps unlabeled (lab=False) so five points fit; first and last carry price + date.
    aa = ease((tt - wt(2, 0)) / 0.3) * a
    if aa > 0:
        panel(d, (64, 400, 948, 880), aa, title="A · N41GF", sub="PRICE HISTORY")
        step_chart(d, (120, 610, 880, 770),
                   [(0.0, 159000, "APR"), (0.20, 149000, False), (0.40, 145000, False), (0.60, 139000, False),
                    (0.78, 134000, "OCT 17")],
                   wt(2, 0), wt(2, 4, True) + 0.3, tt, 128000, 163000, aa)
        ca = ease((tt - wt(2, 3)) / 0.3) * aa
        if ca > 0:
            d.text((900, 548), "4 CUTS · -$25,000", font=BCB(46), fill=(*CYAN, int(255 * ca)), anchor="rm")
        ha = ease((tt - wt(2, 11)) / 0.25) * aa
        if ha > 0:
            chip(d, 110, 548, "ENGINE 1,155 HRS", ha, f=SMB(28))
    # B: unchanged since April, less than half the engine hours
    ab = ease((tt - wt(2, 5)) / 0.3) * a
    if ab > 0:
        panel(d, (64, 990, 948, 1335), ab, title="B · N6089H", sub="PRICE HISTORY")
        step_chart(d, (120, 1185, 880, 1235), [(0.0, 134000, "APR 18")],
                   wt(2, 5), wt(2, 17, True), tt, 128000, 163000, ab)
        hb = ease((tt - wt(2, 11)) / 0.25) * ab
        if hb > 0:
            chip(d, 110, 1112, "ENGINE 511 HRS", hb, f=SMB(28))
        ua = ease((tt - wt(2, 15)) / 0.3) * ab
        if ua > 0:
            d.text((900, 1112), "UNCHANGED SINCE APRIL", font=BCB(46), fill=(*CYAN, int(255 * ua)), anchor="rm")

def scene_c182n(im, tt):
    """SAME PRICE TWINS: Cessna 182N Skylane at $175,000 (2026-11-04). A = N9051G (1970, engine 134 h since overhaul;
    NTSB MIA88LA275 Sep 29 1988 Belleview FL, substantial damage, 1 minor injury, serial 18260591 matched, not in the ad);
    B = N9164G (1971, engine 950 h since overhaul, no federal accident record). Beat 2 only voices A, so B's panel is on
    screen from the start of beat 2 and its clean record lands on "accident" as the contrast.
    Photos are the model (registrations blurred), not the subject tails."""
    HH = 960
    dark = 0.6 if tt < T_B2 else 0.36
    LA = bg_layer(f"{PH}/a.jpg", 0.48, dark=dark, size=(W, HH))
    LB = bg_layer(f"{PH}/b.jpg", 0.45, dark=dark, size=(W, HH))
    paste_bg(im, LA, tt, 0, T_LOOK, size=(W, HH), box=(0, 0))
    paste_bg(im, LB, tt, 0, T_LOOK, size=(W, HH), box=(0, HH), zoom_in=False)
    im.alpha_composite(GRAD)
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle([0, HH - 3, W, HH + 3], fill=(*CYAN, 255))
    brand_bug(im)
    fade = 1 - ease((tt - T_LOOK) / 0.2)
    if fade <= 0: return
    if tt < T_B2 + 0.25:
        pf = (1 - ease((tt - T_B2) / 0.25)) * fade
        for yy, lab in ((360, "A · 1970 CESSNA 182N SKYLANE"), (1040, "B · 1971 CESSNA 182N SKYLANE")):
            d.rounded_rectangle([70, yy - 34, 70 + d.textlength(lab, font=SMB(30)) + 40, yy + 34], radius=12,
                                fill=(8, 20, 31, int(200 * pf)))
            d.text((90, yy), lab, font=SMB(30), fill=(*OFF, int(255 * pf)), anchor="lm")
        for yy, t0 in ((580, 0.0), (1225, 0.12)):   # price on screen from the first frame (spec)
            punch(im, (W / 2, yy), "$175,000", BCB(190), tt, t0, pf)
        stamp(im, W / 2, HH, "SAME PRICE", ease((tt - wt(1, 3)) / 0.25) * pf)
        return
    a = ease((tt - T_B2) / 0.3) * fade
    # A: fresh engine overhaul + 1988 federal accident record the ad does not mention
    aa = ease((tt - wt(2, 0)) / 0.3) * a
    if aa > 0:
        panel(d, (64, 400, 948, 880), aa, title="A · N9051G", sub="ENGINE + SAFETY RECORD")
        ha = ease((tt - wt(2, 3)) / 0.25) * aa
        if ha > 0:
            chip(d, 110, 548, "ENGINE 134 HRS SINCE OVERHAUL", ha, f=SMB(28))
        r1 = ease((tt - wt(2, 8)) / 0.3) * aa
        if r1 > 0:
            d.text((110, 640), "NTSB MIA88LA275", font=SMB(30), fill=(*GREY, int(255 * r1)), anchor="lm")
        r2 = ease((tt - wt(2, 12)) / 0.25) * aa
        if r2 > 0:
            d.text((110, 715), "SEP 29, 1988", font=BCB(84), fill=(*WHITE, int(255 * r2)), anchor="lm")
            d.text((110, 790), "SUBSTANTIAL DAMAGE · 1 MINOR INJURY", font=BCB(50), fill=(*CYAN, int(255 * r2)), anchor="lm")
            d.text((110, 845), "SERIAL 18260591 MATCHES THE AD", font=SMR(24), fill=(*OFF, int(255 * r2)), anchor="lm")
        stamp(im, 740, 700, "NOT IN THE AD", ease((tt - wt(2, 12) - 0.1) / 0.25) * aa, ang=-6, col=WHITE, size=54)
    # B: same price, older engine time, no federal accident record
    ab = ease((tt - wt(2, 0) - 0.15) / 0.3) * a
    if ab > 0:
        panel(d, (64, 990, 948, 1335), ab, title="B · N9164G", sub="ENGINE + SAFETY RECORD")
        hb = ease((tt - wt(2, 4)) / 0.25) * ab
        if hb > 0:
            chip(d, 110, 1112, "ENGINE 950 HRS SINCE OVERHAUL", hb, f=SMB(28))
        nb = ease((tt - wt(2, 9)) / 0.3) * ab
        if nb > 0:
            d.text((110, 1205), "NO FEDERAL ACCIDENT RECORD", font=BCB(60), fill=(*CYAN, int(255 * nb)), anchor="lm")
            d.text((110, 1270), "CHECKED BY N-NUMBER AND SERIAL", font=SMR(24), fill=(*OFF, int(255 * nb)), anchor="lm")

def scene_a36eng(im, tt):
    """SAME PRICE TWINS: Beechcraft A36 Bonanza at $349,000 (2026-11-11). A = N8088J (1990, serial E-2502, 1,844 h since
    new on airframe and original engine (SNEW), dealer NC; $369,000 Oct 6 -> $349,000 Nov 7); B = N85BB (1973, serial
    E-508, 7,315 h, engine 30 h since overhaul (RAM IO-550-B), dealer NE, $349,000 unchanged since Jul 2). No federal
    accident record on either (N-number and serial). Photos are the model (registrations blurred), not the subject tails."""
    HH = 960
    dark = 0.6 if tt < T_B2 else 0.36
    LA = bg_layer(f"{PH}/a.jpg", 0.45, dark=dark, size=(W, HH))
    LB = bg_layer(f"{PH}/b.jpg", 0.45, dark=dark, size=(W, HH))
    paste_bg(im, LA, tt, 0, T_LOOK, size=(W, HH), box=(0, 0))
    paste_bg(im, LB, tt, 0, T_LOOK, size=(W, HH), box=(0, HH), zoom_in=False)
    im.alpha_composite(GRAD)
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle([0, HH - 3, W, HH + 3], fill=(*CYAN, 255))
    brand_bug(im)
    fade = 1 - ease((tt - T_LOOK) / 0.2)
    if fade <= 0: return
    if tt < T_B2 + 0.25:
        pf = (1 - ease((tt - T_B2) / 0.25)) * fade
        for yy, lab in ((360, "A · 1990 BEECHCRAFT A36 BONANZA"), (1040, "B · 1973 BEECHCRAFT A36 BONANZA")):
            d.rounded_rectangle([70, yy - 34, 70 + d.textlength(lab, font=SMB(30)) + 40, yy + 34], radius=12,
                                fill=(8, 20, 31, int(200 * pf)))
            d.text((90, yy), lab, font=SMB(30), fill=(*OFF, int(255 * pf)), anchor="lm")
        for yy, t0 in ((580, 0.0), (1225, 0.12)):   # price on screen from the first frame (spec)
            punch(im, (W / 2, yy), "$349,000", BCB(190), tt, t0, pf)
        stamp(im, W / 2, HH, "SAME PRICE", ease((tt - wt(1, 4)) / 0.25) * pf)
        return
    a = ease((tt - T_B2) / 0.3) * fade
    # A: 17 years newer, original engine at 1,844 h since new, cut once
    aa = ease((tt - wt(2, 0)) / 0.3) * a
    if aa > 0:
        panel(d, (64, 400, 948, 880), aa, title="A · N8088J", sub="ENGINE + PRICE")
        ya = ease((tt - wt(2, 2)) / 0.25) * aa
        if ya > 0:
            chip(d, 110, 548, "1990 · 1,844 HRS", ya, f=SMB(28))
        step_chart(d, (120, 640, 880, 690), [(0.0, 369000, "OCT 6"), (0.62, 349000, "NOV 7")],
                   wt(2, 0), wt(2, 4, True), tt, 345000, 372000, aa)
        ca = ease((tt - wt(2, 3)) / 0.3) * aa
        if ca > 0:
            d.text((900, 548), "CUT · -$20,000", font=BCB(46), fill=(*CYAN, int(255 * ca)), anchor="rm")
        ea = ease((tt - wt(2, 7)) / 0.25) * aa
        if ea > 0:
            d.text((110, 800), "ORIGINAL ENGINE · 1,844 HRS", font=BCB(58), fill=(*WHITE, int(255 * ea)), anchor="lm")
            d.text((110, 850), "HOURS SINCE NEW, PER THE AD", font=SMR(24), fill=(*OFF, int(255 * ea)), anchor="lm")
    # B: 1973, 7,315 h, engine 30 h since overhaul, unchanged since July
    ab = ease((tt - wt(2, 0) - 0.15) / 0.3) * a
    if ab > 0:
        panel(d, (64, 990, 948, 1335), ab, title="B · N85BB", sub="ENGINE + PRICE")
        yb = ease((tt - wt(2, 2)) / 0.25) * ab
        if yb > 0:
            chip(d, 110, 1112, "1973 · 7,315 HRS", yb, f=SMB(28))
        step_chart(d, (120, 1175, 880, 1195), [(0.0, 349000, "JUL 2")],
                   wt(2, 0), wt(2, 4, True), tt, 345000, 372000, ab)
        ua = ease((tt - wt(2, 9)) / 0.3) * ab
        if ua > 0:
            d.text((900, 1112), "UNCHANGED SINCE JULY", font=BCB(46), fill=(*CYAN, int(255 * ua)), anchor="rm")
        eb = ease((tt - wt(2, 13)) / 0.25) * ab
        if eb > 0:
            d.text((110, 1290), "ENGINE · 30 HRS SINCE OVERHAUL", font=BCB(58), fill=(*CYAN, int(255 * eb)), anchor="lm")

# ---------------- liquidity check (campaign Format A, model-level, no tail) ----------------
# One entry per clip; the slug must start with "liq". nums: (value, label, beat-2 word index where it drops in,
# optional plain-words note shown under the number, e.g. "ABOUT A MONTH").
# Third number (value lost per year) only when the campaign table gives one (omit for "—").
# verdict: LIQUID / AVERAGE / PATIENT MONEY (never "bad"); it lands on word `verdict_at` of beat 2.
LIQ = {
 "liq172m": dict(model="CESSNA 172M SKYHAWK", q1="IS A CESSNA 172M", hook="hook.jpg", find="find.jpg", sold=66,
                 nums=[("29 DAYS", "TYPICAL TIME TO SELL", 1, "ABOUT A MONTH"),
                       ("14%", "SELLERS WHO CUT THE PRICE", 7, "86 IN 100 SELL WITHOUT A CUT")],
                 verdict="LIQUID", verdict_at=12),
 # 2026-10-20: 73 sold, 6 model years (< 8) -> value-lost-per-year omitted
 "liq182p": dict(model="CESSNA 182P SKYLANE", q1="IS A CESSNA 182P", hook="hook.jpg", find="find.jpg", sold=73,
                 nums=[("46 DAYS", "TYPICAL TIME TO SELL", 1, "ABOUT SIX AND A HALF WEEKS"),
                       ("11%", "SELLERS WHO CUT THE PRICE", 9, "89 IN 100 SELL WITHOUT A CUT")],
                 verdict="LIQUID", verdict_at=13),
 # 2026-10-21 (A5): 39 sold, 11 model years -> third number (value lost per year) shown
 "liqttx": dict(model="CESSNA 400 / TTx", q1="IS A CESSNA 400 / TTx", hook="hook.jpg", find="find.jpg", sold=39,
                nums=[("53 DAYS", "TYPICAL TIME TO SELL", 0, "ABOUT SEVEN AND A HALF WEEKS"),
                      ("10%", "SELLERS WHO CUT THE PRICE", 1, "FEWEST CUTS OF ANY PISTON SINGLE"),
                      ("5.6%", "VALUE LOST PER YEAR", 10, "ABOUT SIX PERCENT")],
                verdict="LIQUID", verdict_at=15),
 # 2026-10-22 (A2): 24 sold, 6 model years -> value-lost-per-year omitted; 20 d = fastest family with >=12 sold
 "liq152": dict(model="CESSNA 152", q1="IS A CESSNA 152", hook="hook.jpg", find="find.jpg", sold=24,
                nums=[("20 DAYS", "TYPICAL TIME TO SELL", 0, "FASTEST IN OUR SOLD DATA"),
                      ("17%", "SELLERS WHO CUT THE PRICE", 8, "83 IN 100 SELL WITHOUT A CUT")],
                verdict="LIQUID", verdict_at=13),
 # 2026-10-23 (A6): 49 sold, 13 model years (1973-2007) -> third number shown; 39 d, 14% cut, 0.9%/yr
 "liqwarrior": dict(model="PIPER PA-28 WARRIOR", q1="IS A PIPER WARRIOR", hook="hook.jpg", find="find.jpg", sold=49,
                nums=[("39 DAYS", "TYPICAL TIME TO SELL", 0, "ABOUT SIX WEEKS"),
                      ("14%", "SELLERS WHO CUT THE PRICE", 5, "86 IN 100 SELL WITHOUT A CUT"),
                      ("0.9%", "VALUE LOST PER YEAR", 13, "UNDER 1% A YEAR")],
                verdict="LIQUID", verdict_at=15),
 # 2026-10-24 (A11): family PA28-DAKOTA = Dakota + Turbo Dakota + Cherokee 235, 32 sold, 9 model years (1971-82); 57 d, 41% cut, 3.6%/yr
 # 2026-12-02 (BUYER EDUCATION, NUMBER — LIQUIDITY, post day 2026-12-09): Mooney M20J, 61 sold airplanes (one per N-number,
 # Apr-Nov 2026), typical 45 days, 16 of 61 cut. Question-form hook (chip/q1/q2) and a closing stamp instead of a verdict.
 # 2026-12-16 (BUYER EDUCATION, NUMBER — LIQUIDITY, post day 2026-12-23): Beechcraft A36 Bonanza (A36 + A36TC), 128 sold airplanes
 # (one per N-number, Apr-Dec 2026), typical 59.6 days (shown 60), 46 of 128 cut (35.9%, shown 36%). Data pack DATA_20261216.md
 # 2026-12-30 (BUYER EDUCATION, NUMBER — LIQUIDITY, post day 2027-01-06): Cessna 182 Skylane, fixed gear (182 through 182T and
 # T182/T182T; 182RG/R182/TR182 excluded), 407 sold airplanes (one per N-number, Apr-Dec 2026), typical 58.0 days, 125 of 407 cut
 # (30.7%, shown 31%). Data pack DATA_20261230.md
 "liqc182": dict(model="CESSNA 182 SKYLANE", q1="CESSNA 182", q2="HOW FAST?", q2size=190, chip="HOW FAST DOES IT SELL?",
                 hook="hook.jpg", find="find.jpg", sold=407,
                 nums=[("58 DAYS", "TYPICAL TIME TO SELL", 1, "ABOUT TWO MONTHS"),
                       ("31%", "SELLERS WHO CUT THE PRICE", 4, "125 OF 407 SOLD AIRPLANES")],
                 verdict="CHECK YOURS", vlabel="", verdict_at=11, basis="SOLD APR–DEC 2026 · ONE ROW PER AIRPLANE"),
 "liqa36": dict(model="BEECHCRAFT A36 BONANZA", q1="A36 BONANZA", q2="HOW FAST?", q2size=190, chip="HOW FAST DOES IT SELL?",
                hook="hook.jpg", find="find.jpg", sold=128,
                nums=[("60 DAYS", "TYPICAL TIME TO SELL", 1, "ABOUT TWO MONTHS"),
                      ("36%", "SELLERS WHO CUT THE PRICE", 4, "46 OF 128 SOLD AIRPLANES")],
                verdict="CHECK YOURS", vlabel="", verdict_at=12, basis="SOLD APR–DEC 2026 · ONE ROW PER AIRPLANE"),
 "liqm20j": dict(model="MOONEY M20J", q1="MOONEY M20J", q2="HOW FAST?", q2size=190, chip="HOW FAST DOES IT SELL?",
                 hook="hook.jpg", find="find.jpg", sold=61,
                 nums=[("45 DAYS", "TYPICAL TIME TO SELL", 1, "ABOUT SIX WEEKS"),
                       ("26%", "SELLERS WHO CUT THE PRICE", 5, "16 OF 61 SOLD AIRPLANES")],
                 verdict="CHECK YOURS", vlabel="", verdict_at=11, basis="SOLD APR–NOV 2026 · ONE ROW PER AIRPLANE"),
 "liqdakota": dict(model="PIPER DAKOTA / CHEROKEE 235", q1="IS A PIPER DAKOTA", hook="hook.jpg", find="find.jpg", sold=32,
                nums=[("57 DAYS", "TYPICAL TIME TO SELL", 0, "ABOUT EIGHT WEEKS"),
                      ("41%", "SELLERS WHO CUT THE PRICE", 5, "FOUR IN TEN"),
                      ("3.6%", "VALUE LOST PER YEAR", 12, "")],
                verdict="PATIENT MONEY", verdict_at=15),
 # 2026-10-25 (A14): Beech Duke piston (60/B60), 12 sold, 8 model years; 41 d (fastest twin family >=12 sold), 17% cut (2/12); lost/yr omitted
 "liqduke": dict(model="BEECHCRAFT DUKE", q1="IS A BEECHCRAFT DUKE", hook="hook.jpg", find="find.jpg", sold=12,
                nums=[("41 DAYS", "TYPICAL TIME TO SELL", 0, "FASTEST TWIN IN OUR SOLD DATA"),
                      ("17%", "SELLERS WHO CUT THE PRICE", 9, "83 IN 100 SELL WITHOUT A CUT")],
                verdict="LIQUID", verdict_at=14),
 # 2026-10-26 (A15): Diamond DA62, 25 sold, 8 model years (2016-24); 116 d typical, 44% cut (11/25), 3.9%/yr lost
 # v2 (Alex 2026-10-26): voiced as the slowest-selling airplane in the data; verdict card "SLOWEST IN OUR DATA"
 "liqda62": dict(model="DIAMOND DA62", q1="IS A DIAMOND DA62", hook="hook.jpg", find="find.jpg", sold=25,
                nums=[("116 DAYS", "TYPICAL TIME TO SELL", 1, "ABOUT FOUR MONTHS"),
                      ("44%", "SELLERS WHO CUT THE PRICE", 11, "ALMOST HALF"),
                      ("3.9%", "VALUE LOST PER YEAR", 14, "")],
                verdict="SLOWEST IN OUR DATA", verdict_at=16),
 # 2026-10-27 (A17): Pilatus PC-12 NG/NGX, 26 sold, 11 model years (2008-24); 69 d typical, 0 of 26 cut; lost/yr omitted ("—")
 "liqpc12": dict(model="PILATUS PC-12 NG / NGX", q1="IS A PILATUS PC-12 NG", hook="hook.jpg", find="find.jpg", sold=26,
                # v2: rank note = 1 of 4 zero-cut families among 104 with >=12 sold (all categories)
                nums=[("0%", "SELLERS WHO CUT THE PRICE", 0, "TOP 5% OF 104 MODELS"),
                      ("69 DAYS", "TYPICAL TIME TO SELL", 12, "ABOUT TEN WEEKS")],
                verdict="LIQUID", verdict_at=16),
 # 2026-10-28 (A18): Daher TBM 850, 14 sold, 7 model years (2006-13) -> lost/yr omitted; 97 d = slowest of 13 turboprop families; 5/14 cut
 "liqtbm850": dict(model="DAHER TBM 850", q1="IS A DAHER TBM 850", hook="hook.jpg", find="find.jpg", sold=14,
                nums=[("97 DAYS", "TYPICAL TIME TO SELL", 1, "SLOWEST TURBOPROP IN OUR SOLD DATA"),
                      ("36%", "SELLERS WHO CUT THE PRICE", 11, "ABOUT ONE IN THREE")],
                verdict="PATIENT MONEY", verdict_at=17),
 # 2026-10-29 (A12): Cessna 414/414A, 59 sold, 11 model years (1971-85); 50 d typical, 7/59 cut (12%), 4.7%/yr lost
 "liq414": dict(model="CESSNA 414 / 414A", q1="IS A CESSNA 414", hook="hook.jpg", find="find.jpg", sold=59,
                nums=[("50 DAYS", "TYPICAL TIME TO SELL", 0, "ABOUT SEVEN WEEKS"),
                      ("12%", "SELLERS WHO CUT THE PRICE", 5, "NEARLY NINE IN TEN SELL WITHOUT A CUT"),
                      ("4.7%", "VALUE LOST PER YEAR", 12, "ABOUT FIVE PERCENT")],
                verdict="LIQUID", verdict_at=18),
 # 2026-10-30 (A19): Learjet 45/45XR, 16 sold, 9 model years (1999-2012); 27 d typical (fastest jet family >=12 sold), 1/16 cut (6%); lost/yr omitted
 "liqlj45": dict(model="LEARJET 45 / 45XR", q1="IS A LEARJET 45", hook="hook.jpg", find="find.jpg", sold=16,
                nums=[("27 DAYS", "TYPICAL TIME TO SELL", 0, "FASTEST JET IN OUR SOLD DATA"),
                      ("6%", "SELLERS WHO CUT THE PRICE", 9, "15 OF 16 SELL WITHOUT A CUT")],
                verdict="LIQUID", verdict_at=16),
}
VERDICT_COL = {"CHECK YOURS": CYAN, "LIQUID": CYAN, "AVERAGE": OFF, "PATIENT MONEY": (245, 190, 79), "SLOWEST IN OUR DATA": (245, 190, 79)}

def drop_in(im, xy, txt, f, col, tt, t0, dur=0.38):
    """Number drops from above with a small overshoot and fades in."""
    p = (tt - t0) / dur
    if p <= 0: return
    q = min(p, 1.0)
    y = xy[1] - 90 * (1 - eout(q)) + (8 * math.sin(min((p - 1) / 0.25, 1) * math.pi) if 1 < p < 1.25 else 0)
    d = ImageDraw.Draw(im, "RGBA")
    shadow_text(d, (xy[0], y), txt, f, col, ease(q * 1.6), anchor="lm")

def scene_liq(im, tt):
    c = LIQ[V]
    hook = tt < T_B2 + 0.3
    im.alpha_composite(blur_backdrop(f"{PH}/{c['hook']}" if hook else f"{PH}/{c['find']}", 0.5 if hook else 0.34))
    im.alpha_composite(GRAD)
    d = ImageDraw.Draw(im, "RGBA")
    brand_bug(im)
    if tt < T_B2 + 0.25:
        fade = 1 - ease((tt - T_B2) / 0.25)
        chip(d, W / 2, 360, c.get("chip", "LIQUIDITY CHECK"), fade, anchor="c")
        shadow_text(d, (W / 2, 470), c["q1"], BCB(92), OFF, fade)
        punch(im, (W / 2, 640), c.get("q2", "LIQUID?"), BCB(c.get("q2size", 220)), tt, 0.0, fade)
        if fade > 0.02:
            card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            photo_card(card, f"{PH}/{c['hook']}", (70, 800, 1010, 1197), tt, 0, T_B2)
            if fade < 1: card.putalpha(card.getchannel("A").point(lambda v: int(v * fade)))
            im.alpha_composite(card)
        return
    a = ease((tt - T_B2 - 0.1) / 0.3) * (1 - ease((tt - T_LOOK) / 0.2))
    if a <= 0: return
    yo = lerp(40, 0, eout((tt - T_B2 - 0.1) / 0.35))
    panel(d, (64, 330 + yo, 948, 1300 + yo), a, title="NEXTPLANE SOLD DATA", sub=f"{c['model'].split()[0]} · {c['sold']} SOLD")
    d.text((110, 452 + yo), c["model"], font=BCB(54), fill=(*OFF, int(255 * a)), anchor="lm")
    if c.get("basis"):
        d.text((110, 500 + yo), c["basis"], font=SMB(24), fill=(*GREY, int(255 * a)), anchor="lm")
    n = len(c["nums"]); step = 200 if n == 3 else 260   # 3 numbers: tighter rows so the verdict stays inside the panel
    for k, (val, lab, wi, *note) in enumerate(c["nums"]):
        y0 = 560 + yo + k * step; t0 = wt(2, wi) - 0.1
        la = ease((tt - t0) / 0.25) * a
        if la <= 0: continue
        d.text((110, y0), lab, font=SMB(30), fill=(*GREY, int(255 * la)), anchor="lm")
        drop_in(im, (104, y0 + 100), val, BCB(150 if n < 3 else 130), WHITE if k else CYAN, tt, t0)
        d = ImageDraw.Draw(im, "RGBA")
        na = ease((tt - t0 - 0.45) / 0.25) * a
        if note and note[0] and na > 0 and n < 3:
            d.text((110, y0 + 192), note[0], font=SMB(28), fill=(*OFF, int(255 * na)), anchor="lm")
    va = ease((tt - wt(2, c["verdict_at"]) + 0.1) / 0.25) * a
    if va > 0:
        vy = 560 + yo + n * step + (15 if n == 3 else 90)   # 2 numbers: clear of the last note line; 3 numbers: inside the panel (ends y 1300)
        if c.get("vlabel", "VERDICT"):
            d.text((W / 2, vy - 70), c.get("vlabel", "VERDICT"), font=SMB(28), fill=(*GREY, int(255 * va)), anchor="mm")
        stamp(im, W / 2, vy + 30, c["verdict"], va, ang=-4, col=VERDICT_COL[c["verdict"]],
              size=104 if len(c["verdict"]) <= 13 else 78)   # long verdicts must fit the 900-px stamp canvas

# ---------------- monthly price-cut count (first-of-the-month set: single / twin / turboprop) ----------------
# Alex 2026-10-30: one clip per category, "So you want to buy a <category>? <N> got a price cut in <month>..."
# Counts = distinct airplanes (not cut events) with a cut of >=1% recorded that month, US listings
# (analytics_listings x aircraft_price_history; see DATA.md). months: [(label, value, beat-2 word index or None), ...]
# The current month is drawn in cyan; earlier months land first in grey so the viewer sees the comparison.
CUTS = {
 "cuts_single": dict(title="SINGLE-ENGINE PISTON", q2="A SINGLE?", hook="hook_single.jpg", find="single3-0.jpg",
                     months=[("AUG", 581, None), ("SEP", 575, 8), ("OCT", 615, 13)], share="1 IN 5 FOR SALE GOT A CUT", share_at=14, tag_at=17),
 "cuts_twin": dict(title="PISTON TWIN", q2="A TWIN?", hook="hook_twin.jpg", find="twin3-1.jpg",
                   months=[("AUG", 85, None), ("SEP", 76, 6), ("OCT", 89, 9)], share="1 IN 6 FOR SALE GOT A CUT", share_at=10, tag_at=13),
 "cuts_turboprop": dict(title="TURBOPROP", q2="A TURBOPROP?", hook="hook_turboprop.jpg", find="turboprop-0.jpg",
                        months=[("AUG", 27, None), ("SEP", 31, 6), ("OCT", 48, 9)], share="UP 55% ON SEPTEMBER", share_at=10, tag_at=12),
 # 2026-12-01 edition (November 2026; DATA_202611.md). Share = for sale now with a November cut / for sale now.
 "cuts_single_2611": dict(title="SINGLE-ENGINE PISTON", q2="A SINGLE?", hook="hook_single.jpg", find="find_single.jpg", chip="NOVEMBER PRICE CUTS",
                          months=[("SEP", 577, None), ("OCT", 636, 8), ("NOV", 571, 13)], share="1 IN 6 FOR SALE GOT A CUT", share_at=14, tag_at=17),
 "cuts_cirrus_2611": dict(title="CIRRUS SR20 / SR22 / SR22T", q2="A CIRRUS?", hook="hook_cirrus.jpg", find="find_cirrus.jpg", chip="NOVEMBER PRICE CUTS",
                          months=[("SEP", 67, None), ("OCT", 93, 6), ("NOV", 83, 9)], share="1 IN 6 FOR SALE GOT A CUT", share_at=10, tag_at=13),
 "cuts_c172_2611": dict(title="CESSNA 172 / 182", q2="A 172 / 182?", hook="hook_c172.jpg", find="find_c172.jpg", chip="NOVEMBER PRICE CUTS",
                        months=[("SEP", 117, None), ("OCT", 115, 8), ("NOV", 103, 13)], share="1 IN 6 FOR SALE GOT A CUT", share_at=14, tag_at=17),
 # 2027-01-01 edition (December 2026; DATA_202612.md, net cuts). Share = for sale now with a December net cut / for sale now.
 "cuts_single_2612": dict(title="SINGLE-ENGINE PISTON", q2="A SINGLE?", hook="hook_single.jpg", find="find_single.jpg", chip="DECEMBER PRICE CUTS",
                          months=[("OCT", 627, None), ("NOV", 559, 8), ("DEC", 579, 13)], share="1 IN 6 FOR SALE GOT A CUT", share_at=14, tag_at=17),
 "cuts_cirrus_2612": dict(title="CIRRUS SR20 / SR22 / SR22T", q2="A CIRRUS?", hook="hook_cirrus.jpg", find="find_cirrus.jpg", chip="DECEMBER PRICE CUTS",
                          months=[("OCT", 94, None), ("NOV", 81, 6), ("DEC", 121, 11)], share="1 IN 4 FOR SALE GOT A CUT", share_at=12, tag_at=15),
 "cuts_piper_2612": dict(title="PIPER PA-28 / PA-32 / PA-46", q2="A PIPER?", hook="hook_piper.jpg", find="find_piper.jpg", chip="DECEMBER PRICE CUTS",
                         months=[("OCT", 99, None), ("NOV", 94, 6), ("DEC", 122, 11)], share="1 IN 5 FOR SALE GOT A CUT", share_at=12, tag_at=15),
}

def scene_cuts(im, tt):
    c = CUTS[V]
    hook = tt < T_B2 + 0.3
    im.alpha_composite(blur_backdrop(f"{PH}/{c['hook']}" if hook else f"{PH}/{c['find']}", 0.5 if hook else 0.34))
    im.alpha_composite(GRAD)
    d = ImageDraw.Draw(im, "RGBA")
    brand_bug(im)
    if tt < T_B2 + 0.25:
        fade = 1 - ease((tt - T_B2) / 0.25)
        chip(d, W / 2, 360, c.get("chip", "OCTOBER PRICE CUTS"), fade, anchor="c")
        shadow_text(d, (W / 2, 470), "SO YOU WANT TO BUY", BCB(92), OFF, fade)
        punch(im, (W / 2, 640), c["q2"], BCB(210 if len(c["q2"]) <= 9 else 150), tt, 0.0, fade)
        if fade > 0.02:
            card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            photo_card(card, f"{PH}/{c['hook']}", (70, 800, 1010, 1197), tt, 0, T_B2)
            if fade < 1: card.putalpha(card.getchannel("A").point(lambda v: int(v * fade)))
            im.alpha_composite(card)
        return
    a = ease((tt - T_B2 - 0.1) / 0.3) * (1 - ease((tt - T_LOOK) / 0.2))
    if a <= 0: return
    yo = lerp(40, 0, eout((tt - T_B2 - 0.1) / 0.35))
    panel(d, (64, 330 + yo, 948, 1300 + yo), a, title="NEXTPLANE PRICE-CUT DATA", sub="US LISTINGS · 2026")
    d.text((110, 452 + yo), c["title"], font=BCB(54), fill=(*OFF, int(255 * a)), anchor="lm")
    d.text((110, 512 + yo), "AIRPLANES THAT GOT A PRICE CUT", font=SMB(28), fill=(*GREY, int(255 * a)), anchor="lm")
    # bars
    vmax = max(v for _, v, _ in c["months"]); bx0, bx1 = 130, 882; by0, by1 = 660 + yo, 1010 + yo  # 660 (was 600): tallest-bar label cleared the subtitle (2026-12-01)
    n = len(c["months"]); slot = (bx1 - bx0) / n; bw = slot * 0.62
    for k, (lab, val, wi) in enumerate(c["months"]):
        t0 = (T_B2 + 0.15 + 0.12 * k) if wi is None else wt(2, wi) - 0.1
        la = ease((tt - t0) / 0.3) * a
        if la <= 0: continue
        cur = k == n - 1
        col = CYAN if cur else (120, 140, 156)
        h = (by1 - by0) * (val / vmax) * eout((tt - t0) / 0.45)
        x0 = bx0 + k * slot + (slot - bw) / 2
        d.rounded_rectangle([x0, by1 - h, x0 + bw, by1], radius=14, fill=(*col, int(255 * la)))
        d.text((x0 + bw / 2, by1 + 40), lab, font=SMB(30), fill=(*(OFF if cur else GREY), int(255 * la)), anchor="mm")
        v = int(round(counter(val, tt, t0, 0.45)))
        shadow_text(d, (x0 + bw / 2, by1 - h - 52), f"{v:,}", BCB(96 if cur else 72), WHITE if cur else GREY, la)
    d.line([bx0, by1, bx1, by1], fill=(*OFF, int(90 * a)), width=2)
    sa = ease((tt - wt(2, c["share_at"]) + 0.1) / 0.25) * a
    if sa > 0: chip(d, W / 2, 1130 + yo, c["share"], sa, anchor="c", f=SMB(34))
    ta = ease((tt - wt(2, c["tag_at"]) + 0.1) / 0.25) * a
    if ta > 0:
        d.text((W / 2, 1232 + yo), "DON'T BUY THE STORY. BUY THE DATA.", font=BCB(48), fill=(*CYAN, int(255 * ta)), anchor="mm")

# ---------------- NUMBER clips (market count -> "Is yours one of them?") ----------------
# Alex 2026-11-03: alternate the single-airplane clips with market-number clips so the daily feed is not monotonous.
# Slug prefix "num_". Kinds (definitions + SQL: campaign/numbers/): DAMAGE HISTORY, TRAINING HISTORY,
# SELLER OWNERSHIP, PRICED HIGHER. One entry per clip:
#   kind   chip on the hook ("DAMAGE HISTORY CHECK")      q1/q2  hook lines ("SHOPPING FOR A" / "SINGLE?")
#   hook/find photo files in $WORK/photos                 subject panel line ("SINGLE-ENGINE PISTONS FOR SALE")
#   n/of   the count and its base (dot grid lights round(100*n/of) of 100 dots)
#   label  what the count means; plain = spoken fraction on screen ("ABOUT 1 IN 6"); n_at = beat-2 word where it lands
#   second optional (value, line1, line2, beat-2 word) row under the grid; ask_at = beat-2 word for the stamp
NUM = {
 # 2026-11-03 pilot (DATA: campaign/numbers/DATA_20261103.md): US piston singles for sale with an N-number, deduped by tail
 "num_dmg_single": dict(kind="DAMAGE HISTORY CHECK", q1="SHOPPING FOR A", q2="SINGLE?", hook="hook.jpg", find="find.jpg",
                        subject="SINGLE-ENGINE PISTONS FOR SALE", sub="US · NOV 3, 2026",
                        n=479, of=3001, label="HAVE A DAMAGE HISTORY", plain="ABOUT 1 IN 6", n_at=0,
                        second=("113", "AD DOESN'T MENTION", "A FEDERAL ACCIDENT RECORD", 9), ask_at=16),
 # 2026-11-10 DAMAGE HISTORY, Cirrus SR22/SR22T (DATA: campaign/numbers/DATA_20261110.md): tails seen in the last 7 days;
 # ad discloses damage (damage_notes read for all 14) OR serial-matched federal substantial-damage record
 # 2026-12-09 DAMAGE HISTORY, Cessna 172 family (DATA: campaign/numbers/DATA_20261209.md): tails seen in the last 7 days;
 # serial-matched federal substantial-damage/destroyed record (17), of which the ad's damage field is false/empty (9)
 "num_dmg_c172": dict(kind="DAMAGE HISTORY CHECK", q1="BUYING A", q2="CESSNA 172?", hook="hook.jpg", find="find.jpg",
                      subject="CESSNA 172s FOR SALE", sub="US · DEC 9, 2026",
                      n=17, of=254, label="HAVE A FEDERAL ACCIDENT RECORD", plain="ABOUT 1 IN 15", n_at=2,
                      second=("9", "OF THOSE ADS DON'T", "MENTION THE RECORD", 10), ask_at=15),
 "num_dmg_sr22": dict(kind="DAMAGE HISTORY CHECK", q1="SHOPPING FOR A", q2="CIRRUS SR22?", hook="hook.jpg", find="find.jpg",
                      subject="CIRRUS SR22s FOR SALE", sub="US · NOV 10, 2026",
                      n=15, of=309, label="HAVE A DAMAGE HISTORY", plain="ABOUT 1 IN 20", n_at=0,
                      second=("5", "ADS DISCLOSE", "A PROP STRIKE", 10), ask_at=17),
 # 2026-11-05 TRAINING HISTORY, Cirrus SR20 (DATA: campaign/numbers/DATA_20261105.md). Strict count after row check:
 # >250 h/yr (builds <= 2024) OR school-registered OR serial-matched instructional accident; ad-words signal dropped (5/5 false hits)
 "num_trn_sr20": dict(kind="TRAINER CHECK", q1="SHOPPING FOR A", q2="CIRRUS SR20?", hook="hook.jpg", find="find.jpg",
                      subject="CIRRUS SR20s FOR SALE", sub="US · NOV 5, 2026",
                      n=37, of=116, label="SHOW SIGNS OF A TRAINING PAST", plain="NEARLY 1 IN 3", n_at=0,
                      second=("35", "AVERAGED OVER 250 HOURS", "A YEAR SINCE BUILT", 10), ask_at=19),
 # 2026-11-12 TRAINING HISTORY, Cessna 172 family (DATA: campaign/numbers/DATA_20261112.md): tails seen in the last 7 days;
 # strict count: >250 h/yr (builds <= 2024) OR school/club-registered OR serial-matched instructional accident OR ad words
 # that describe the airplane's own past (4 of 13 ad hits held; suitability phrases dropped)
 # 2026-12-23 TRAINING HISTORY, Diamond DA40 family (DA40 / DA40 NG / XL / XLS / FP; DATA: campaign/numbers/DATA_20261223.md):
 # tails seen in the last 7 days; strict count after row check (1 negated ad-word hit dropped)
 "num_trn_da40": dict(kind="TRAINER CHECK", q1="BUYING A", q2="DIAMOND DA40?", hook="hook.jpg", find="find.jpg",
                      subject="DIAMOND DA40s FOR SALE", sub="US · DEC 23, 2026",
                      n=15, of=40, label="SHOW SIGNS OF A TRAINING PAST", plain="MORE THAN 1 IN 3", n_at=0,
                      grid_note="EACH DOT = 1% OF THE DA40s FOR SALE",
                      second=("14", "AVERAGED OVER 250 HOURS", "A YEAR SINCE BUILT", 11), ask_at=20),
 "num_trn_c172": dict(kind="TRAINER CHECK", q1="SHOPPING FOR A", q2="CESSNA 172?", hook="hook.jpg", find="find.jpg",
                      subject="CESSNA 172s FOR SALE", sub="US · NOV 12, 2026",
                      n=38, of=202, label="SHOW SIGNS OF A TRAINING PAST", plain="NEARLY 1 IN 5", n_at=0,
                      second=("16", "STILL REGISTERED TO A", "FLIGHT SCHOOL OR CLUB", 10), ask_at=20),
 # 2026-11-07 SELLER OWNERSHIP, all US single-engine pistons (DATA: campaign/numbers/DATA_20261107.md): FAA certificate
 # issue date of the current registrant < 2 years ago, guardrails per numbers.sql §3, tails seen in the last 7 days
 "num_own_single": dict(kind="OWNERSHIP CHECK", q1="SHOPPING FOR A", q2="SINGLE?", hook="hook.jpg", find="find.jpg",
                        subject="SINGLE-ENGINE PISTONS FOR SALE", sub="US · NOV 7, 2026",
                        n=603, of=2687, label="SELLER REGISTERED IT UNDER 2 YEARS AGO", plain="MORE THAN 1 IN 5", n_at=0,
                        second=("238", "SELLER REGISTERED IT", "UNDER 1 YEAR AGO", 12), ask_at=18),
 # 2026-11-14 SELLER OWNERSHIP, Beechcraft Bonanza (all Bonanza models; builds <= 2024, seen in the last 7 days; DATA:
 # campaign/numbers/DATA_20261114.md): numbers.sql §3 guardrails + listing serial must match the FAA serial (16 mismatches dropped)
 "num_own_bonanza": dict(kind="OWNERSHIP CHECK", q1="SHOPPING FOR A", q2="BONANZA?", hook="hook.jpg", find="find.jpg",
                         subject="BEECHCRAFT BONANZAS FOR SALE", sub="US · NOV 14, 2026",
                         n=35, of=257, label="SELLER REGISTERED IT UNDER 2 YEARS AGO", plain="NEARLY 1 IN 7", n_at=0,
                         second=("12", "SELLER REGISTERED IT", "UNDER 1 YEAR AGO", 11), ask_at=15),
 # 2026-11-08 PRICED HIGHER, all US single-engine pistons seen in the last 7 days (DATA: campaign/numbers/DATA_20261108.md):
 # current ask above the ad's first recorded ask (price-history based, first price held >= 3 days) or above an earlier closed ad
 # for the same tail (+1%..+60%); asks under half the model median screened out; 4 more tails dropped on row check
 # 2026-11-15 PRICED HIGHER, Piper single-engine pistons (US, N-number, seen in the last 7 days; numbers.sql §4b with
 # model_re '^PIPER '; DATA: campaign/numbers/DATA_20261115.md): 17 by query, 13 after row check, base 485 (placeholder N12345 out)
 "num_up_piper": dict(kind="PRICE HISTORY CHECK", q1="SHOPPING FOR A", q2="PIPER?", hook="hook.jpg", find="find.jpg",
                      subject="PIPER SINGLES FOR SALE", sub="US · NOV 15, 2026",
                      n=13, of=485, label="PRICED HIGHER THAN BEFORE", plain="ALMOST 3 IN 100", n_at=0,
                      second=("+$130,000", "ONE MALIBU MIRAGE CAME", "BACK ABOVE ITS LAST AD", 9), ask_at=19),
 # 2026-11-16 ONE DOLLAR FIGURE (lane, first edition), Cessna 182 family (US, N-number, piston_single, seen in the last 7 days,
 # one row per tail; DATA: campaign/numbers/DATA_20261116.md): 89 of 227 ask less than their first recorded ask in the current ad
 # (cuts > 35% dropped as data glitches: N2439B, N865JP, N34DW); median cut $15,000. dollar=True switches scene_num to the
 # dollar layout: share row first (n/of + dot grid), then the dollar figure (money) at money_at, then the stamp.
 # 2026-11-19 ONE DOLLAR FIGURE, Beechcraft Bonanza G36 model year 2008 (US, N-number, piston_single, seen in the last 7 days, one
 # row per tail; FAA year and serial match on all six; DATA: campaign/numbers/DATA_20261119.md): six for sale, asks $519,000,
 # $599,000, $599,500, $680,000, $699,000, $764,900 -> top minus bottom $245,900. range=... switches scene_num to the price-range
 # layout: count, a price axis with one dot per airplane (lowest and highest labelled), then the gap (money) and the stamp.
 # 2026-11-25 ONE DOLLAR FIGURE (post day Sun 2026-11-29), Cessna 182Q Skylane model year 1978 (US, N-number, piston_single,
 # seen in the last 4 days, one row per tail; FAA year and serial match on all eight; 182RG excluded; DATA:
 # campaign/numbers/DATA_20261125.md): eight for sale, asks $139,900 ... $379,000 -> top minus bottom $239,100.
 # 2026-12-06 ONE DOLLAR FIGURE (post day Sun 2026-12-13), Cessna 172M Skyhawk model year 1974 (US, N-number, piston_single,
 # seen in the last 4 days, one row per tail; FAA year and serial match on all six; N9903V dropped: ad says under contract;
 # DATA: campaign/numbers/DATA_20261206.md): six for sale, asks $110,000 ... $210,000 -> top minus bottom $100,000.
 # 2026-12-13 ONE DOLLAR FIGURE (post day Sun 2026-12-20), Cirrus SR22 (non-turbo; all G2) model year 2005 (US, N-number,
 # piston_single, seen in the last 4 days, one row per tail; FAA year and serial match on both end points; N605CD dropped: ad
 # says SOLD; DATA: campaign/numbers/DATA_20261213.md): sixteen for sale, asks $149,900 ... $424,000 -> top minus bottom $274,100.
 # 2026-12-20 ONE DOLLAR FIGURE (post day Sun 2026-12-27; Sat 12-26 skipped), Beechcraft V35 Bonanza model year 1966 (US,
 # N-number, piston_single, seen in the last 4 days, one row per tail; FAA year and serial match on both end points; N9050S dropped:
 # FAA year 1965; DATA: campaign/numbers/DATA_20261220.md): eight for sale, asks $80,000 ... $250,000 -> top minus bottom $170,000.
 # 2026-12-27 ONE DOLLAR FIGURE (post day Sun 2027-01-03; Sat 01-02 skipped), Beechcraft A36 Bonanza model year 1981 (US,
 # N-number, piston_single, seen in the last 4 days, one row per tail; A36TC excluded; FAA year and serial match on all six;
 # DATA: campaign/numbers/DATA_20261227.md): six for sale, asks $214,900 ... $375,000 -> top minus bottom $160,100.
 "num_dol_a36gap": dict(kind="WHAT SHOULD IT COST?", q1="BUYING A 1981", q2="A36 BONANZA?", hook="hook.jpg", find="find.jpg",
                        photo_note="PHOTO: REPRESENTATIVE A36 BONANZA", dollar=True,
                        subject="1981 A36 BONANZAS FOR SALE", sub="ASKING PRICES · US · DEC 27, 2026",
                        n=6, label="SAME MODEL · SAME YEAR", n_at=0,
                        range=[214900, 249900, 280000, 339900, 360000, 375000], axis=(200000, 400000, 50000),
                        money=160100, money_at=3, m1="APART", m2="LOWEST vs HIGHEST ASK",
                        stamp="SEE WHAT'S BEHIND YOURS", ask_at=10),
 "num_dol_v35gap": dict(kind="WHAT SHOULD IT COST?", q1="BUYING A 1966", q2="V35 BONANZA?", hook="hook.jpg", find="find.jpg",
                        photo_note="PHOTO: REPRESENTATIVE V-TAIL BONANZA", dollar=True,
                        subject="1966 V35 BONANZAS FOR SALE", sub="ASKING PRICES · US · DEC 20, 2026",
                        n=8, label="SAME MODEL · SAME YEAR", n_at=0,
                        range=[80000, 105500, 129900, 135000, 145000, 219900, 229900, 250000], axis=(50000, 300000, 50000),
                        money=170000, money_at=3, m1="APART", m2="LOWEST vs HIGHEST ASK",
                        stamp="SEE WHAT'S BEHIND YOURS", ask_at=9),
 "num_dol_sr22gap": dict(kind="WHAT SHOULD IT COST?", q1="BUYING A 2005", q2="CIRRUS SR22?", hook="hook.jpg", find="find.jpg",
                         photo_note="PHOTO: REPRESENTATIVE SR22", dollar=True,
                         subject="2005 CIRRUS SR22s FOR SALE", sub="ASKING PRICES · US · DEC 13, 2026",
                         n=16, label="SAME MODEL · SAME YEAR", n_at=0,
                         range=[149900, 255000, 264900, 279900, 289900, 294900, 294900, 304900, 329900, 344900, 344900,
                                354900, 369900, 374900, 379000, 424000], axis=(100000, 450000, 50000),
                         money=274100, money_at=3, m1="APART", m2="LOWEST vs HIGHEST ASK",
                         stamp="SEE WHAT'S BEHIND YOURS", ask_at=10),
 "num_dol_c172mgap": dict(kind="WHAT SHOULD IT COST?", q1="BUYING A 1974", q2="CESSNA 172M?", hook="hook.jpg", find="find.jpg",
                          photo_note="PHOTO: REPRESENTATIVE SKYHAWK", dollar=True,
                          subject="1974 CESSNA 172Ms FOR SALE", sub="ASKING PRICES · US · DEC 6, 2026",
                          n=6, label="SAME MODEL · SAME YEAR", n_at=0,
                          range=[110000, 119500, 124900, 129900, 159900, 210000], axis=(100000, 225000, 25000),
                          money=100000, money_at=3, m1="APART", m2="LOWEST vs HIGHEST ASK",
                          stamp="SEE WHAT'S BEHIND YOURS", ask_at=8),
 "num_dol_c182qgap": dict(kind="WHAT SHOULD IT COST?", q1="BUYING A 1978", q2="CESSNA 182Q?", hook="hook.jpg", find="find.jpg",
                          photo_note="PHOTO: REPRESENTATIVE SKYLANE", dollar=True,
                          subject="1978 CESSNA 182Qs FOR SALE", sub="ASKING PRICES · US · NOV 25, 2026",
                          n=8, label="SAME MODEL · SAME YEAR", n_at=0,
                          range=[139900, 163200, 167500, 199000, 209000, 219000, 234900, 379000], axis=(100000, 400000, 100000),
                          money=239100, money_at=5, m1="APART", m2="LOWEST vs HIGHEST ASK",
                          stamp="SEE WHAT'S BEHIND YOURS", ask_at=12),
 "num_dol_g36gap": dict(kind="WHAT SHOULD IT COST?", q1="BUYING A 2008", q2="BONANZA G36?", hook="hook.jpg", find="find.jpg",
                        photo_note="PHOTO: REPRESENTATIVE G36", dollar=True,
                        subject="2008 BONANZA G36s FOR SALE", sub="ASKING PRICES · US · NOV 19, 2026",
                        n=6, label="SAME MODEL · SAME YEAR", n_at=0,
                        range=[519000, 599000, 599500, 680000, 699000, 764900], axis=(500000, 800000, 100000),
                        money=245900, money_at=5, m1="APART", m2="LOWEST vs HIGHEST ASK",
                        stamp="SEE WHAT'S BEHIND YOURS", ask_at=12),
 "num_dol_pa46cut": dict(kind="HOW MUCH DO SELLERS CUT?", q1="SHOPPING FOR A", q2="PIPER MALIBU?", hook="hook.jpg", find="find.jpg",
                         photo_note="PHOTO: REPRESENTATIVE MALIBU MIRAGE",
                         subject="PA-46 MALIBU · MIRAGE · MATRIX · M350", sub="ASKING PRICES · US · NOV 20, 2026", dollar=True,
                         n=17, of=57, label="HAVE CUT THE PRICE SINCE FIRST LISTED", plain="ALMOST 3 IN 10", n_at=0,
                         money=52000, money_at=11, m1="TYPICAL CUT", m2="(MEDIAN OF THE 17)",
                         grid_note="EACH DOT = 1% OF THE PA-46s FOR SALE · LIT = CUT", stamp="SEE EVERY CUT ON YOURS", ask_at=14),
 # 2026-12-11 ONE DOLLAR FIGURE (post day Sat 2026-12-12, Director slot empty and tomorrow): Cirrus SR22 Turbo (SR22T and
 # turbo-normalized SR22, US, N-number, seen in the last 7 days; SOLD ad, $200,000 placeholder ask and managed-ownership ad dropped):
 # 80 of 200 ask less than their first recorded ask; median cut $30,000. campaign/numbers/DATA_20261211.md
 "num_dol_sr22tcut": dict(kind="HOW MUCH DO SELLERS CUT?", q1="SHOPPING FOR A", q2="CIRRUS SR22T?", hook="hook.jpg", find="find.jpg",
                          photo_note="PHOTO: REPRESENTATIVE SR22T",
                          subject="CIRRUS SR22 TURBOs FOR SALE", sub="ASKING PRICES · US · DEC 11, 2026", dollar=True,
                          n=80, of=200, label="HAVE CUT THE PRICE SINCE FIRST LISTED", plain="4 IN 10", n_at=0,
                          money=30000, money_at=10, m1="TYPICAL CUT", m2="(MEDIAN OF THE 80)",
                          grid_note="EACH DOT = 1% OF THE SR22Ts FOR SALE · LIT = CUT", stamp="SEE EVERY CUT ON YOURS", ask_at=13),
 # 2026-11-27 ONE DOLLAR FIGURE (post day Sat 2026-11-28): Beechcraft A36 Bonanza (incl. A36TC / turbo-normalized), US, N-number,
 # seen in the last 7 days: 38 of 77 ask less than their first recorded ask; median cut $25,000. campaign/numbers/DATA_20261127.md
 "num_dol_a36cut": dict(kind="HOW MUCH DO SELLERS CUT?", q1="SHOPPING FOR A", q2="BONANZA A36?", hook="hook.jpg", find="find.jpg",
                        photo_note="PHOTO: REPRESENTATIVE BONANZA 36",
                        subject="BEECHCRAFT BONANZA A36s FOR SALE", sub="ASKING PRICES · US · NOV 27, 2026", dollar=True,
                        n=38, of=77, label="HAVE CUT THE PRICE SINCE FIRST LISTED", plain="ABOUT HALF", n_at=0,
                        money=25000, money_at=9, m1="TYPICAL CUT", m2="(MEDIAN OF THE 38)",
                        grid_note="EACH DOT = 1% OF THE A36s FOR SALE · LIT = CUT", stamp="SEE EVERY CUT ON YOURS", ask_at=12),
 # 2027-01-02 ONE DOLLAR FIGURE (post day Sat 2027-01-02, Director slot empty and today): Mooney M20 family (US, N-number,
 # seen in the last 7 days; 2 AUCTION ads dropped): 70 of 181 ask less than their first recorded ask; median cut $13,750
 # (median 7.8% of the first ask). campaign/numbers/DATA_20270102.md
 "num_dol_m20cut": dict(kind="HOW MUCH DO SELLERS CUT?", q1="SHOPPING FOR A", q2="MOONEY?", hook="hook.jpg", find="find.jpg",
                        photo_note="PHOTO: REPRESENTATIVE MOONEY M20",
                        subject="MOONEY M20s FOR SALE", sub="ASKING PRICES · US · JAN 2, 2027", dollar=True,
                        n=70, of=181, label="HAVE CUT THE PRICE SINCE FIRST LISTED", plain="ALMOST 4 IN 10", n_at=0,
                        money=13750, money_at=11, m1="TYPICAL CUT", m2="(MEDIAN OF THE 70)",
                        grid_note="EACH DOT = 1% OF THE M20s FOR SALE · LIT = CUT", stamp="SEE EVERY CUT ON YOURS", ask_at=15),
 # 2026-12-25 ONE DOLLAR FIGURE (post day Sat 2026-12-26, Director slot empty and tomorrow): Cessna 172 family (US, N-number,
 # seen in the last 7 days; 12 ads with SOLD / UNDER CONTRACT / AUCTION text dropped): 71 of 181 ask less than their first
 # recorded ask; median cut $15,000 (median 10% of the first ask). campaign/numbers/DATA_20261225.md
 "num_dol_c172cut": dict(kind="HOW MUCH DO SELLERS CUT?", q1="SHOPPING FOR A", q2="CESSNA 172?", hook="hook.jpg", find="find.jpg",
                         photo_note="PHOTO: REPRESENTATIVE SKYHAWK",
                         subject="CESSNA 172s FOR SALE", sub="ASKING PRICES · US · DEC 25, 2026", dollar=True,
                         n=71, of=181, label="HAVE CUT THE PRICE SINCE FIRST LISTED", plain="ALMOST 4 IN 10", n_at=0,
                         money=15000, money_at=11, m1="TYPICAL CUT", m2="(MEDIAN OF THE 71)",
                         grid_note="EACH DOT = 1% OF THE 172s FOR SALE · LIT = CUT", stamp="SEE EVERY CUT ON YOURS", ask_at=14),
 "num_dol_c182cut": dict(kind="HOW MUCH DO SELLERS CUT?", q1="SHOPPING FOR A", q2="CESSNA 182?", hook="hook.jpg", find="find.jpg",
                         subject="CESSNA 182s FOR SALE", sub="ASKING PRICES · US · NOV 16, 2026", dollar=True,
                         n=89, of=227, label="HAVE CUT THE PRICE SINCE FIRST LISTED", plain="ALMOST 4 IN 10", n_at=0,
                         money=15000, money_at=11, m1="TYPICAL CUT", m2="(MEDIAN OF THE 89)",
                         grid_note="EACH DOT = 1% OF THE 182s FOR SALE · LIT = CUT", stamp="SEE EVERY CUT ON YOURS", ask_at=14),
 "num_up_single": dict(kind="PRICE HISTORY CHECK", q1="SHOPPING FOR A", q2="SINGLE?", hook="hook.jpg", find="find.jpg",
                       subject="SINGLE-ENGINE PISTONS FOR SALE", sub="US · NOV 8, 2026",
                       n=64, of=2374, label="PRICED HIGHER THAN BEFORE", plain="ALMOST 3 IN 100", n_at=0,
                       second=("34", "RELISTED ABOVE", "THEIR LAST AD", 9), ask_at=14),
}

def dot_grid(d, x0, y0, lit, tt, t0, a, cols=20, rows=5, gap=40, r=13):
    """100-dot share grid: dots light up left-to-right, row by row, starting at t0."""
    k = 0
    for row in range(rows):
        for col in range(cols):
            on = k < lit and tt >= t0 + 0.012 * k
            cx, cy = x0 + col * gap, y0 + row * gap
            fill = (*CYAN, int(255 * a)) if on else (90, 110, 126, int(150 * a))
            rr = r if on else r - 3
            d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=fill)
            k += 1

def scene_num(im, tt):
    c = NUM[V]
    hook = tt < T_B2 + 0.3
    im.alpha_composite(blur_backdrop(f"{PH}/{c['hook']}" if hook else f"{PH}/{c['find']}", 0.5 if hook else 0.34))
    im.alpha_composite(GRAD)
    d = ImageDraw.Draw(im, "RGBA")
    brand_bug(im)
    if tt < T_B2 + 0.25:
        fade = 1 - ease((tt - T_B2) / 0.25)
        chip(d, W / 2, 360, c["kind"], fade, anchor="c")
        shadow_text(d, (W / 2, 470), c["q1"], BCB(92), OFF, fade)
        punch(im, (W / 2, 640), c["q2"], BCB(210 if len(c["q2"]) <= 9 else 150 if len(c["q2"]) <= 13 else 118), tt, 0.0, fade)
        if fade > 0.02:
            card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            photo_card(card, f"{PH}/{c['hook']}", (70, 800, 1010, 1197), tt, 0, T_B2)
            if c.get("photo_note"):
                ImageDraw.Draw(card, "RGBA").text((990, 1182), c["photo_note"], font=SMR(20), fill=(*OFF, 220), anchor="rs")
            if fade < 1: card.putalpha(card.getchannel("A").point(lambda v: int(v * fade)))
            im.alpha_composite(card)
        return
    a = ease((tt - T_B2 - 0.1) / 0.3) * (1 - ease((tt - T_LOOK) / 0.2))
    if a <= 0: return
    yo = lerp(40, 0, eout((tt - T_B2 - 0.1) / 0.35))
    panel(d, (64, 330 + yo, 948, 1300 + yo), a, title="NEXTPLANE DATA", sub=c["sub"])
    d.text((110, 452 + yo), c["subject"], font=BCB(50), fill=(*OFF, int(255 * a)), anchor="lm")
    # main count: "479" + "OF 3,001"
    t0 = wt(2, c["n_at"]) - 0.1
    la = ease((tt - t0) / 0.25) * a
    if la > 0 and c.get("range"):   # price-range layout (ONE DOLLAR FIGURE "same model, same year" gap)
        drop_in(im, (104, 590 + yo), str(c["n"]), BCB(170), CYAN, tt, t0)
        d = ImageDraw.Draw(im, "RGBA")
        nx = 104 + d.textlength(str(c["n"]), font=BCB(170)) + 26
        d.text((nx, 612 + yo), "FOR SALE", font=BCB(64), fill=(*OFF, int(255 * la)), anchor="lm")
        d.text((110, 700 + yo), c["label"], font=SMB(32), fill=(*OFF, int(255 * la)), anchor="lm")
        lo, hi, step = c["axis"]; X0, X1, AY = 150, 870, 870 + yo
        px = lambda v: X0 + (v - lo) / (hi - lo) * (X1 - X0)
        d.line([X0, AY, X1, AY], fill=(*GREY, int(200 * la)), width=4)
        for v in range(lo, hi + 1, step):
            d.line([px(v), AY - 10, px(v), AY + 10], fill=(*GREY, int(200 * la)), width=3)
            d.text((px(v), AY + 34), f"${v // 1000}K", font=SMR(24), fill=(*GREY, int(255 * la)), anchor="mm")
        pr = sorted(c["range"]); placed = []
        _pl = []; [_pl.append(px(q)) for q in pr]
        maxlvl = max(sum(1 for q in _pl[:i] if abs(q - x) < 30) for i, x in enumerate(_pl))
        ly = AY - 36 - 40 * maxlvl - 44   # end labels sit above the tallest dot stack (2026-11-25: a stacked dot covered "$139,900")
        for k, v in enumerate(pr):
            tk = t0 + 0.25 + 0.16 * k
            pa = ease((tt - tk) / 0.18) * la
            if pa <= 0: continue
            x = px(v); lvl = sum(1 for q in placed if abs(q - x) < 30); placed.append(x)
            y = AY - 36 - 40 * lvl
            end = k in (0, len(pr) - 1)
            r = 17 if end else 14
            d.line([x, y + r, x, AY], fill=(*(CYAN if end else OFF), int(150 * pa)), width=2)
            d.ellipse([x - r, y - r, x + r, y + r], fill=(*(CYAN if end else OFF), int(255 * pa)))
            if end:   # 2026-12-13: label clears only the dot stacks under its own width (~80 px each side), not the tallest
                      # stack anywhere — with 16 dots (num_dol_sr22gap) the global rule pushed "$149,900" onto the label row
                loc = max([sum(1 for q in _pl[:i] if abs(q - xx) < 30) for i, xx in enumerate(_pl) if abs(xx - x) < 80] + [0])
                d.text((x, min(y - 44, AY - 36 - 40 * loc - 44)), money(v), font=SMB(30), fill=(*CYAN, int(255 * pa)), anchor="mm")
        d.text((W / 2, AY + 80), "ONE DOT = ONE AIRPLANE FOR SALE", font=SMR(24), fill=(*GREY, int(255 * la)), anchor="mm")
        t1 = wt(2, c["money_at"]) - 0.1   # bracket from lowest to highest when the gap is spoken
        ba = ease((tt - t1) / 0.3) * la
        if ba > 0:
            xa, xb = px(pr[0]), lerp(px(pr[0]), px(pr[-1]), eout((tt - t1) / 0.45))
            d.line([xa, AY + 122, xb, AY + 122], fill=(*CYAN, int(255 * ba)), width=6)
            for xx in (xa, xb): d.line([xx, AY + 108, xx, AY + 136], fill=(*CYAN, int(255 * ba)), width=6)
    elif la > 0:
        v = int(round(counter(c["n"], tt, t0, 0.5)))
        txt = f"{v:,}"
        drop_in(im, (104, 590 + yo), txt, BCB(170), CYAN, tt, t0)
        d = ImageDraw.Draw(im, "RGBA")
        nx = 104 + d.textlength(f"{c['n']:,}", font=BCB(170)) + 26
        d.text((nx, 612 + yo), f"OF {c['of']:,}", font=BCB(64), fill=(*OFF, int(255 * la)), anchor="lm")
        d.text((110, 700 + yo), c["label"], font=SMB(32), fill=(*OFF, int(255 * la)), anchor="lm")
        pa = ease((tt - t0 - 0.35) / 0.25) * a
        if pa > 0:
            tw =d.textlength(c["plain"], font=SMB(28)) + 44
            chip(d, 908 - tw, 548 + yo, c["plain"], pa, f=SMB(28))
        lit = round(100 * c["n"] / c["of"])
        dot_grid(d, 132, 790 + yo, lit, tt, t0 + 0.15, la)
        d.text((W / 2, 1002 + yo), c.get("grid_note", "EACH DOT = 1% OF THE AIRPLANES FOR SALE"), font=SMR(24), fill=(*GREY, int(255 * la)), anchor="mm")
    if c.get("dollar"):   # ONE DOLLAR FIGURE: exact dollars counted up on screen, plain dollars in the VO
        t1 = wt(2, c["money_at"]) - 0.1
        sa = ease((tt - t1) / 0.25) * a
        if sa > 0:
            _v = counter(c["money"], tt, t1, 0.55); val = money(c["money"]) if _v >= c["money"] else money(round(_v / 100) * 100)  # exact figure once landed (e.g. $13,750)
            my = 1078
            drop_in(im, (104, my + yo), val, BCB(128), CYAN, tt, t1)
            d = ImageDraw.Draw(im, "RGBA")
            lx = 104 + d.textlength(money(c["money"]), font=BCB(128)) + 26
            d.text((lx, my - 20 + yo), c["m1"], font=SMB(30), fill=(*OFF, int(255 * sa)), anchor="lm")
            d.text((lx, my + 20 + yo), c["m2"], font=SMB(26), fill=(*GREY, int(255 * sa)), anchor="lm")
    if c.get("second"):
        val, l1, l2, wi = c["second"]
        t1 = wt(2, wi) - 0.1
        sa = ease((tt - t1) / 0.25) * a
        if sa > 0:
            drop_in(im, (104, 1090 + yo), val, BCB(120), WHITE, tt, t1)
            d = ImageDraw.Draw(im, "RGBA")
            lx = 104 + d.textlength(val, font=BCB(120)) + 26
            d.text((lx, 1068 + yo), l1, font=SMB(28), fill=(*OFF, int(255 * sa)), anchor="lm")
            d.text((lx, 1108 + yo), l2, font=SMB(28), fill=(*OFF, int(255 * sa)), anchor="lm")
    stamp(im, W / 2, (1250 if c.get("range") else 1242 if c.get("dollar") else 1218) + yo, c.get("stamp", "IS YOURS ONE OF THEM?"), ease((tt - wt(2, c["ask_at"]) + 0.1) / 0.25) * a,
          ang=-3, col=WHITE, size=60)

# ---------------- REPORT DEMO (Alex, 2026-11-16): the live report on one airplane for sale right now ----------------
# Panels are crops of the captured report (lib/report_capture.py -> demo_crop.py, names/sources masked) in $WORK/rc/.
# Per clip: DEMO[slug] = hook photo, backdrop, on-screen labels, panel files and the word anchors of the callouts.
DEMO = {
 # 2004 Cirrus SR22 G2 N656CD (serial 1006, dealer UT). Two live ads, same dealer, both seen 2026-11-17: $360,000 (unchanged
 # since Jul 4) and $299,000 (three cuts: Jun 2 $360,000 -> Jul 9 $349,000 -> Sep 5 $329,000 -> Oct 31 $299,000).
 # Report "Listing history" -> "Live ads disagree on price"; "Estimated Market Value" $325,000 (range $279,900-$350,000, 161 comps).
 "demo_sr22n656": dict(hook="sr22-0b.jpg", back="g2-0b.jpg", label="2004 CIRRUS SR22 · FOR SALE NOW", price="$360,000",
     ask="IS THAT THE RIGHT PRICE?", ask_at=11, tail="N656CD",
     panels=[("ads.png", 0, "LISTING HISTORY"), ("chart.png", 4, None), ("value.png", 8, "ESTIMATED MARKET VALUE")],
     # callouts: (panel index, box in panel px at 940 wide, word index in beat 2, label)
     calls=[(0, (34, 94, 180, 140), 8, None), (2, (32, 72, 476, 158), 11, None)],
     chip1=("SAME AIRPLANE · SAME DEALER", 6), stamp=("$61,000 APART", 9)),
 # 2024 Cirrus SR22T G7 N772RG (serial 10037, dealer TN, 261 h). One continuous ad, first seen Apr 13 2026 at $1,139,900; cuts
 # May 6 -> $1,124,900, Jul 29 -> $1,099,900, Oct 9 -> $1,084,900 (-$55,000, -4.8%). Report captured 2026-11-18 ~15:10Z,
 # "Listing history": time on market "More than 6 months", 3 cuts. Est. value $1,129,900 (45 G7 comps) - not used on screen.
 "demo_sr22tn772": dict(hook="hook9.jpg", back="back1.jpg", label="2024 CIRRUS SR22T · FOR SALE NOW", price="$1,084,900",
     psize=168, ask="HOW LONG HAS IT BEEN FOR SALE?", ask_at=12, tail="N772RG",
     panels=[("tom.png", 1, "LISTING HISTORY"), ("chart.png", 5, None), ("cuts.png", 5, None)],
     calls=[(0, (20, 28, 249, 65), 2, None), (2, (158, 2, 425, 160), 6, None), (0, (640, 59, 758, 89), 7, None)],
     chip1=("3 CUTS SINCE MAY", 6), stamp=("$55,000 OFF", 8)),
 # 2023 Cirrus SR20 G6 N264HS (serial 9385, dealer). One ad, first seen Sep 11 2026 at $599,000; cuts Oct 15 -> $579,000,
 # Nov 11 -> $499,900 (-$99,100, -16.5%). Report captured 2026-11-21: "Listing history" (price since first seen, step chart),
 # "Price position vs. market" 74th percentile of 48 comps, "Estimated Market Value" $489,450 (G6 comps, range $449,975-$499,900).
 "demo_sr20n264": dict(hook="hook.jpg", back="back.jpg", label="2023 CIRRUS SR20 · FOR SALE NOW", price="$499,900",
     ask="IS IT A BARGAIN?", ask_at=11, tail="N264HS",
     panels=[("first.png", 1, "LISTING HISTORY"), ("pct.png", 8, "PRICE POSITION VS. MARKET"),
             ("value.png", 8, "ESTIMATED MARKET VALUE")],
     calls=[(0, (316, 124, 540, 166), 2, None), (1, (36, 52, 150, 112), 10, None), (2, (44, 92, 252, 148), 14, None)],
     chip1=("2 CUTS SINCE SEPTEMBER", 5), stamp=("STILL ABOVE MOST", 10)),
 # 2006 Cirrus SR22 G2 N25HW (serial 2021, dealer). One ad, first seen 2026-11-23 at $309,900. Federal accident record
 # CEN23LA017 (2022-10-23, substantial damage, serial 2021 matches). Report captured 2026-11-23: header tile "Report (Oct 23,
 # 2022)" (source word in the label removed, glyphs shifted), "Price position vs. market" 46th percentile of 80 G2 comps,
 # "Estimated Market Value" $317,750 (range $279,900-$360,024). Doubt: ACCIDENT RECORD.
 # 2014 Cirrus SR22T G5 N378WT (dealer). One ad, first seen Apr 16 2026 at $599,900; cuts Aug 5 -> $579,900, Sep 7 -> $569,900,
 # Sep 17 -> $559,900 (-$40,000). Report captured 2026-11-24, seller section "This listing vs. their usual": time on market 222 days,
 # dealer's typical sale (all aircraft) 55 days; 6.4 pts below their usual (their usual -0.2% vs market). Doubt: SELLER.
 # Panels from full.png (tom, norm) and sec_02 (cuts); dealer name, HQ city and map not shown.
 "demo_sr22tn378": dict(hook="hook.jpg", back="back.jpg", label="2014 CIRRUS SR22T · FOR SALE NOW", price="$559,900",
     ask="HOW DOES THIS SELLER NEGOTIATE?", ask_at=7, tail="N378WT",
     panels=[("tom.png", 2, "THIS LISTING VS. THE DEALER'S USUAL"), ("cuts.png", 14, "LISTING HISTORY"), ("norm.png", 15, None)],
     calls=[(0, (42, 118, 350, 142), 7, None), (0, (42, 76, 210, 116), 12, None), (1, (50, 76, 200, 122), 14, None),
            (2, (40, 78, 520, 120), 15, None)],
     chip1=("3 CUTS SINCE AUGUST \u00b7 $40,000 OFF", 14), stamp=("222 DAYS VS. 55", 12)),
 "demo_sr22n25": dict(hook="hook.jpg", back="back.jpg", label="2006 CIRRUS SR22 · FOR SALE NOW", price="$309,900",
     ask="HAS IT EVER BEEN IN AN ACCIDENT?", ask_at=12, tail="N25HW",
     panels=[("hdr.png", 3, "AT THE TOP OF THE REPORT"), ("pct.png", 10, "PRICE POSITION VS. MARKET"),
             ("value.png", 11, "ESTIMATED MARKET VALUE")],
     calls=[(0, (488, 50, 922, 106), 5, None), (1, (36, 62, 150, 116), 11, None), (2, (52, 50, 490, 148), 12, None)],
     chip1=("ACCIDENT RECORD · OCT 23, 2022", 7), stamp=("PRICED MID-MARKET", 12)),
 # 2020 Cirrus SR20 G6 N643LV (serial 2632). Two live ads: $419,000 (since Jul 4 2026) and $375,000 (dealer ad first seen Apr 18
 # 2026 at $419,000, cut Jul 9 2026 by $44,000). Report captured 2026-11-26: Listing history "Live ads disagree on price" (both
 # seller names masked), the Jul 9 cut row. Doubt: PRICE. campaign/demo/DATA_20261126_N643LV.md
 "demo_sr20n643": dict(hook="hook.jpg", back="back.jpg", label="2020 CIRRUS SR20 \u00b7 FOR SALE NOW", price="$419,000",
     ask="IS THAT THE RIGHT PRICE?", ask_at=12, tail="N643LV",
     panels=[("ads.png", 1, "LISTING HISTORY"), ("cut.png", 10, "THE OTHER AD")],
     calls=[(0, (36, 54, 156, 126), 7, None), (1, (172, 6, 512, 56), 11, None)],
     chip1=("SAME AIRPLANE \u00b7 TWO LIVE ADS", 7), stamp=("$44,000 LOWER", 11)),
 # 2010 Piper PA-46-350P Matrix N6093E (serial 4692136, dealer, 1,115 h since new). One ad (255092525), first seen Apr 16 2026 at
 # $720,000; cuts Jul 25 -> $700,000, Oct 17 -> $650,000 (-$70,000, -9.7%). Report captured 2026-11-29: Listing history "More than 6
 # months", 2 cuts; Estimated Market Value "value adjusted for this aircraft's hours" $604,813 (8 for sale + 8 ended Matrix comps,
 # Medium 65%). Doubt: TIME ON MARKET. First non-Cirrus demo. campaign/demo/DATA_20261129_N6093E.md
 # 2008 Cirrus SR22 G3 N188MA (serial 3096, dealer ad 261265931, first seen Oct 13 2026 at $359,900, no cut; 2,330 h on the
 # engine since new). Report captured 2026-11-30: value $343,812 adjusted for its hours (ask $16,088 above); value adjustments
 # "Engine condition (2,330 SMOH) - PAST TBO - OVERHAUL REQUIRED" -$72,250; "Engine overhaul required - Est cost $65,000 -
 # $110,000"; original specs IO-550-N, TBO 2,000 hr. Doubt: ENGINE. campaign/demo/DATA_20261130_N188MA.md
 "demo_sr22n188": dict(hook="hook.jpg", back="back.jpg", label="2008 CIRRUS SR22 \u00b7 FOR SALE NOW", price="$359,900",
     ask="HOW MUCH ENGINE IS LEFT?", ask_at=6, tail="N188MA",
     panels=[("eng.png", 3, "VALUE ADJUSTMENTS"), ("ovh.png", 9, None), ("val.png", 15, "PRICE")],
     calls=[(0, (418, 6, 832, 50), 5, None), (1, (264, 44, 522, 80), 11, None), (2, (10, 114, 152, 136), 16, None)],
     chip1=("2,330 HOURS \u00b7 OVERHAUL DUE AT 2,000", 6), stamp=("$16,088 ABOVE VALUE", 16)),
 "demo_pa46n6093": dict(hook="hook.jpg", back="back.jpg", label="2010 PIPER MATRIX \u00b7 FOR SALE NOW", price="$650,000",
     ask="HOW LONG HAS IT BEEN FOR SALE?", ask_at=6, tail="N6093E",
     panels=[("tom.png", 1, "LISTING HISTORY"), ("first.png", 6, None), ("value.png", 15, "ESTIMATED MARKET VALUE")],
     calls=[(0, (4, 62, 480, 128), 2, None), (1, (4, 130, 560, 178), 7, None), (2, (12, 56, 500, 150), 17, None)],
     chip1=("2 CUTS SINCE JULY", 5), stamp=("STILL ABOVE ITS ESTIMATE", 13)),
 # 1998 Beechcraft A36 Bonanza N256DB (serial E-3081, FAA 1998/E-3081, dealer). Ad 252957579 first seen Apr 18 2026 (history
 # $499,900 -> $479,900 Jun 2, -> $459,900 Aug 25; a 2-day $250,000 scan jitter in July is ignored); second ad tap_2452677 same
 # serial, $459,900. Neither ad mentions an accident ("truly exceptional"). Federal accident record ERA13CA100, 2012-12-31,
 # serial E-3081. Report captured 2026-12-03: Price tiles ask $459,900 "$42,800 above value", value $417,100, damage tile
 # "Report (Dec 31, 2012) - Federal accident database - Matched by serial number" (source word removed from the label).
 # Doubt: ACCIDENT RECORD. campaign/demo/DATA_20261203_N256DB.md
 # 1990 Piper PA-46-350P Malibu Mirage N345RP (serial 4622096 = FAA 1990/4622096, dealer, ad 261933591, only ad for the tail,
 # first seen Oct 31 2026, no price change). Ad text mentions no accident. Federal accident records ATL99LA052 (1999-03-14) and
 # NYC08CA169 (2008-04-22), both serial 4622096. Report captured 2026-12-17: Price tiles ask $474,900 "$41,700 above value", value
 # $433,200, damage tile "Report (Apr 22, 2008)" (source word removed from the label); accident section "2 records matched to this
 # airframe by serial number" (case numbers painted out). Doubt: ACCIDENT RECORD. campaign/demo/DATA_20261217_N345RP.md
 # 2004 Cirrus SR22 G2 N604HB (serial 1223, dealer ad tap_2459549, only ad for the tail, first seen Aug 21 2026 at $289,900, no
 # price change; 2,517 h on the engine since new; ad says "continue flying on free equity"). Report captured 2026-12-21: value
 # $236,300 (43 sold + 40 for sale G2 comps, groups agree within 1.2%), ask $53,600 above; line by line "Engine 2,517 hours against
 # 921 typical" -$70,700. Doubt: ENGINE. campaign/demo/DATA_20261221_N604HB.md
 # 2026-12-24 run (post day Thu 2026-12-31): 2008 G36 Bonanza N170RC, PRICE doubt; sec_00 ask/value tiles + sec_06 offer line.
    # 2026-12-26 run (post day Fri 2027-01-01): 2010 SR20 G3 N47TP, USAGE doubt (idle airplane). sec_18 "Flight Hours by Period"
    # rows (label + value crops pasted on one panel) and the sec_00 USE TYPE tile cut to its headline ("2.5 flights a month" is the
    # 24-month average and would read as a contradiction); value on screen as the stamp.
 # 2026-12-28 daily run: REPORT DEMO (post day Mon 2027-01-04), 2002 Cirrus SR22 (G1) N956C (serial 0387, dealer, ad 255105737,
    # $254,900). Listed since Apr 16 2026 at $284,900; cuts Oct 3 -> $269,900, Dec 3 -> $254,900 (-$30,000). Report: value $236,200,
    # ask $18,700 above. Doubt: TIME ON MARKET. campaign/demo/DATA_20261228_N956C.md
 "demo_sr22n956": dict(hook="hook.jpg", back="back.jpg", label="2002 CIRRUS SR22 \u00b7 FOR SALE NOW", price="$254,900",
     ask="HOW LONG HAS IT BEEN FOR SALE?", ask_at=6, tail="N956C",
     panels=[("tom.png", 2, None), ("first.png", 5, None), ("ask.png", 12, "PRICE")],
     calls=[(0, (12, 62, 476, 118), 3, None), (1, (12, 130, 570, 172), 7, None), (2, (14, 206, 300, 254), 15, None)],
     chip1=("2 CUTS \u00b7 $30,000 OFF", 7), stamp=("$18,700 ABOVE VALUE", 16)),
 "demo_sr20n47": dict(hook="hook.jpg", back="back.jpg", label="2010 CIRRUS SR20 \u00b7 FOR SALE NOW", price="$319,000",
     ask="WHEN DID IT LAST FLY?", ask_at=6, tail="N47TP",
     panels=[("periods.png", 2, "FLIGHT TRACKING"), ("use.png", 9, None)],
     calls=[(0, (540, 168, 880, 222), 4, None), (0, (540, 98, 880, 152), 9, None), (1, (12, 80, 610, 150), 11, None)],
     chip1=("2 FLIGHTS IN 12 MONTHS", 5), stamp=("$53,000 ABOVE VALUE", 15)),
 "demo_g36n170": dict(hook="hook.jpg", back="back.jpg", label="2008 BEECHCRAFT G36 BONANZA \u00b7 FOR SALE NOW", price="$660,000",
     ask="IS THAT THE RIGHT PRICE?", ask_at=11, tail="N170RC",
     panels=[("ask.png", 2, "PRICE"), ("val.png", 9, None), ("offer.png", 12, "WHAT TO OFFER")],
     calls=[(0, (44, 210, 318, 250), 5, None), (1, (48, 80, 380, 158), 10, None), (2, (16, 10, 393, 68), 13, None)],
     chip1=("LISTED SINCE AUGUST \u00b7 2 CUTS", 14), stamp=("$104,700 ABOVE VALUE", 16)),
 "demo_sr22n604": dict(hook="hook.jpg", back="back.jpg", label="2004 CIRRUS SR22 \u00b7 FOR SALE NOW", price="$289,900",
     ask="HOW MUCH ENGINE IS LEFT?", ask_at=6, tail="N604HB",
     panels=[("eng.png", 2, "WHY THE VALUE, LINE BY LINE"), ("ask.png", 13, "PRICE")],
     calls=[(0, (28, 158, 342, 194), 5, None), (0, (726, 136, 878, 176), 11, None), (1, (24, 224, 288, 258), 14, None)],
     chip1=("2,517 ENGINE HOURS \u00b7 921 TYPICAL", 7), stamp=("$53,600 ABOVE VALUE", 14)),
 "demo_sr22tn648": dict(hook="hook.jpg", back="back.jpg", label="2023 CIRRUS SR22T \u00b7 FOR SALE NOW", price="$980,000",
     ask="HOW LONG HAS IT BEEN FOR SALE?", ask_at=7, tail="N648RJ",
     panels=[("tom.png", 1, None), ("first.png", 4, None), ("ask.png", 10, "PRICE")],
     calls=[(0, (12, 62, 476, 118), 3, None), (1, (12, 130, 570, 172), 6, None), (2, (28, 214, 300, 258), 14, None)],
     chip1=("1 CUT \u00b7 $85,000 OFF", 6), stamp=("$84,800 ABOVE VALUE", 15)),
 "demo_pa28n686": dict(hook="hook.jpg", back="back.jpg", label="2022 PIPER ARCHER \u00b7 FOR SALE NOW", price="$295,000",
     ask="HAS IT EVER BEEN IN AN ACCIDENT?", ask_at=5, tail="N686JA",
     panels=[("hdr.png", 2, "AT THE TOP OF THE REPORT"), ("recs.png", 4, None)],
     calls=[(0, (24, 76, 470, 148), 3, None), (1, (14, 110, 216, 246), 6, None)],
     chip1=("2 RECORDS \u00b7 2024 AND 2025", 8), stamp=("NOT IN THE AD", 11)),
 "demo_pa46n345": dict(hook="hook.jpg", back="back.jpg", label="1990 MALIBU MIRAGE \u00b7 FOR SALE NOW", price="$474,900",
     ask="HAS IT EVER BEEN IN AN ACCIDENT?", ask_at=5, tail="N345RP",
     panels=[("hdr.png", 2, "AT THE TOP OF THE REPORT"), ("recs.png", 5, None)],
     calls=[(0, (24, 76, 500, 152), 4, None), (1, (12, 108, 230, 248), 6, None)],
     chip1=("2 RECORDS \u00b7 1999 AND 2008", 6), stamp=("$41,700 ABOVE VALUE", 10)),
 "demo_a36n256": dict(hook="hook.jpg", back="back.jpg", label="1998 BONANZA A36 \u00b7 FOR SALE NOW", price="$459,900",
     ask="HAS IT EVER BEEN IN AN ACCIDENT?", ask_at=4, tail="N256DB",
     panels=[("hdr.png", 3, "AT THE TOP OF THE REPORT"), ("ask.png", 9, "PRICE")],
     calls=[(0, (24, 76, 496, 152), 5, None), (1, (24, 215, 304, 258), 11, None)],
     chip1=("ACCIDENT RECORD \u00b7 DEC 31, 2012", 7), stamp=("$42,800 ABOVE VALUE", 13)),
    # 2004 Cirrus SR22 (G2, turbo-normalized per the ad) N509CE (serial 979, private seller, ad tap_2459424). First seen Aug 21 2026
    # at $489,000; cuts Sep 1 -> $449,000, Sep 9 -> $399,000, Sep 29 -> $375,000, Oct 13 -> $349,000, Nov 25 -> $325,000
    # (-$164,000, -33.5%). Report captured 2026-12-04: Listing history "Price since first seen" tile + the five cut rows (seller
    # name masked); the report's value tile reads "Not priced" (too few comparables), so no value on screen. Doubt: PRICE (history).
    # campaign/demo/DATA_20261204_N509CE.md
 "demo_sr22n509": dict(hook="hook.jpg", back="back.jpg", label="2004 CIRRUS SR22 \u00b7 FOR SALE NOW", price="$325,000",
     ask="WAS IT ALWAYS THAT PRICE?", ask_at=11, tail="N509CE",
     panels=[("first.png", 2, "LISTING HISTORY"), ("cuts.png", 11, None)],
     calls=[(0, (8, 132, 306, 172), 6, None), (1, (166, 6, 500, 312), 12, None)],
     chip1=("5 CUTS IN 105 DAYS", 12), stamp=("$164,000 OFF", 13)),
    # 2002 Cirrus SR20 (G1) N362HE (serial 1263, dealer, ad 228765871, only ad for the tail). First seen Apr 14 2026 at $219,000
    # (already listed when tracking began); cuts Apr 30 -> $209,000, Jun 13 -> $199,000, Nov 15 -> $189,000 (-$30,000, -13.7%).
    # Report captured 2026-12-07: Listing history "Time on market: More than 6 months", "Price since first seen" tile; Time to Sell
    # & Pricing Trends (SR20 G1) "90 days median days to sale, from 6 recent sales"; value tile = ask ("At value"), so no value
    # claim. Doubt: TIME ON MARKET. campaign/demo/DATA_20261207_N362HE.md
    # 2006 Cessna Turbo 182T Skylane N147AJ (serial T18208482 = FAA, dealer, ad 256449711, only ad for the tail). First seen May 19
    # 2026 at $389,000; cuts Jun 3 -> $379,000, Jun 16 -> $369,000. Report captured 2026-12-12: Price tiles ask $369,000 "$38,400
    # above value", value $330,600 (26 comparables, sold and for-sale groups agree within 1.1%), Estimated Market Value "$309,300 is
    # a low opening offer. $330,600 is the most a buyer should pay." Doubt: PRICE. campaign/demo/DATA_20261212_N147AJ.md
    # 2024 Cirrus SR22 G7 N710PG (serial 9903 = FAA, dealer, ad 258114221, only ad for the tail). Ad: "exclusively personal use -
    # never a leaseback, never a flight school". Report captured 2026-12-14: Recent tracked flights 144, annual utilization 236 hrs/yr
    # (tracked, last 280 days); flight mix 98% cross country / 2% short-haul-training; usage pattern Heavy; Price tile ask $994,900
    # "$64,100 above value" (value $930,800; on screen as the chip -- a third panel pushed the stamp onto the caption bar); listing history 3 cuts + 1 raise. Doubt: USAGE. campaign/demo/DATA_20261214_N710PG.md
 "demo_sr22n710": dict(hook="hook.jpg", back="back.jpg", label="2024 CIRRUS SR22 \u00b7 FOR SALE NOW", price="$994,900",
     ask="PERSONAL USE ONLY. WAS IT?", ask_at=6, tail="N710PG",
     panels=[("fly.png", 2, "FLIGHT TRACKING"), ("mix.png", 9, None)],
     calls=[(0, (505, 52, 750, 104), 5, None), (1, (400, 105, 830, 175), 11, None)],
     chip1=("ASKS $64,100 ABOVE VALUE", 13), stamp=("HEAVY USE \u00b7 236 HRS/YR", 15)),
 "demo_t182n147": dict(hook="hook.jpg", back="back.jpg", label="2006 CESSNA TURBO 182 \u00b7 FOR SALE NOW", price="$369,000",
     ask="IS THAT THE RIGHT PRICE?", ask_at=10, tail="N147AJ",
     panels=[("ask.png", 2, "PRICE"), ("val.png", 6, None), ("offer.png", 9, "WHAT TO OFFER")],
     calls=[(0, (44, 218, 312, 250), 4, None), (1, (48, 80, 380, 154), 8, None), (2, (16, 12, 397, 66), 11, None)],
     chip1=("LISTED SINCE MAY \u00b7 2 CUTS", 11), stamp=("$38,400 ABOVE VALUE", 13)),
 "demo_sr20n362": dict(hook="hook.jpg", back="back.jpg", label="2002 CIRRUS SR20 \u00b7 FOR SALE NOW", price="$189,000",
     ask="HOW LONG HAS IT BEEN FOR SALE?", ask_at=11, tail="N362HE",
     panels=[("tom.png", 1, None), ("first.png", 6, None), ("sell.png", 9, "TIME TO SELL \u00b7 SR20 G1")],
     calls=[(0, (8, 64, 470, 116), 3, None), (1, (8, 128, 548, 172), 7, None), (2, (8, 72, 282, 148), 13, None)],
     chip1=("3 CUTS \u00b7 $30,000 OFF", 8), stamp=("LISTED SINCE APRIL", 15)),
}
_DP = {}
def demo_panel(fn, w):
    k = (fn, w)
    if k not in _DP:
        p = Image.open(f"{ROOT}/rc/{fn}").convert("RGB")
        _DP[k] = p.resize((w, int(p.height * w / p.width)), Image.LANCZOS)
    return _DP[k]

def scene_demo(im, tt):
    c = DEMO[V]
    hook = tt < T_B2 + 0.3
    im.alpha_composite(blur_backdrop(f"{PH}/{c['hook'] if hook else c['back']}", 0.5 if hook else 0.3))
    im.alpha_composite(GRAD)
    d = ImageDraw.Draw(im, "RGBA")
    brand_bug(im)
    if tt < T_B2 + 0.25:
        fade = 1 - ease((tt - T_B2) / 0.25)
        chip(d, W / 2, 372, c["label"], fade, anchor="c", f=SMB(30))
        punch(im, (W / 2, 520), c["price"], BCB(c.get("psize", 210)), tt, 0.0, fade)
        if fade > 0.02:
            card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            photo_card(card, f"{PH}/{c['hook']}", (70, 660, 1010, 1160), tt, 0, T_B2)
            if fade < 1: card.putalpha(card.getchannel("A").point(lambda v: int(v * fade)))
            im.alpha_composite(card)
        d = ImageDraw.Draw(im, "RGBA")
        qa = ease((tt - wt(1, c["ask_at"]) + 0.05) / 0.2) * fade
        if qa > 0: shadow_text(d, (W / 2, 1245), c["ask"], BCB(76), CYAN, qa)
        return
    a = ease((tt - T_B2 - 0.05) / 0.3) * (1 - ease((tt - T_LOOK) / 0.2))
    if a <= 0: return
    PW, X0 = 860, 110 - 36
    chip(d, X0, 330, "NEXTPLANE REPORT · " + c["tail"], a, f=SMB(30))
    y = 390; boxes = []
    for i, (fn, wi, lab) in enumerate(c["panels"]):
        pa = ease((tt - wt(2, wi) + 0.1) / 0.3) * a
        p = demo_panel(fn, PW)
        if lab and pa > 0:
            d.text((X0 + 4, y + 6), lab, font=SMB(24), fill=(*CYAN, int(255 * pa)), anchor="lt"); 
        yy = y + (34 if lab else 0)
        if pa > 0:
            z = lerp(1.0, 1.035, min(max((tt - T_B2) / max(T_LOOK - T_B2, 0.1), 0), 1))   # gentle push-in
            cw, ch = int(p.width / z), int(p.height / z)
            fr = p.crop(((p.width - cw) // 2, (p.height - ch) // 2, (p.width - cw) // 2 + cw, (p.height - ch) // 2 + ch)).resize(p.size, Image.BILINEAR)
            fr = fr.convert("RGBA"); fr.putalpha(int(255 * pa))
            m = Image.new("L", fr.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, fr.width - 1, fr.height - 1], radius=18, fill=int(255 * pa))
            im.paste(fr, (X0, int(yy + lerp(30, 0, eout(pa)))), m)
            d = ImageDraw.Draw(im, "RGBA")
        boxes.append((yy, PW / 940))
        y = yy + p.height + 26
    for pi, (bx0, by0, bx1, by1), wi, lab in c["calls"]:
        ca = ease((tt - wt(2, wi)) / 0.2) * a
        if ca <= 0: continue
        yy, sc = boxes[pi]
        r = [X0 + bx0 * sc - 8, yy + by0 * sc - 8, X0 + bx1 * sc + 8, yy + by1 * sc + 8]
        g = lerp(14, 0, eout(ca))
        d.rounded_rectangle([r[0] - g, r[1] - g, r[2] + g, r[3] + g], radius=12, outline=(*CYAN, int(255 * ca)), width=6)
    t1, w1 = c["chip1"]
    ca = ease((tt - wt(2, w1)) / 0.25) * a
    if ca > 0: chip(d, W / 2, y + 30, t1, ca, anchor="c", f=SMB(30))
    st, w2 = c["stamp"]
    stamp(im, W / 2, y + 150, st, ease((tt - wt(2, w2)) / 0.25) * a, ang=-4, col=WHITE, size=72)

def scene_dlr182(im, tt):
    """SELLER SIDE (anonymous dealer): N735AB 1977 Cessna 182Q, dealer ad 248932121, $289,000 since Apr 18 2026, no price change
    (211 days at Nov 15). NextPlane estimate $218,894 (54 comps, high). Dealer (name withheld) dealer_stats_monthly 2026-11-01:
    29 listings, 15 sold, median 71 days to sell, 14.3% of listings cut, avg ask +26.69% vs market over 10 priced listings.
    Tail, price, dealer name and location are deliberately NOT shown. Model photos, registrations blurred."""
    hook = tt < T_B2 + 0.3
    im.alpha_composite(blur_backdrop(f"{PH}/dhook.jpg" if hook else f"{PH}/dbg.jpg", 0.5 if hook else 0.34))
    im.alpha_composite(GRAD)
    d = ImageDraw.Draw(im, "RGBA")
    brand_bug(im)
    if tt < T_B2 + 0.25:
        fade = 1 - ease((tt - T_B2) / 0.25)
        chip(d, W / 2, 360, "WHO'S SELLING IT?", fade, anchor="c")
        shadow_text(d, (W / 2, 460), "CESSNA 182 SKYLANE", BCB(84), OFF, fade)
        punch(im, (W / 2, 640), "7 MONTHS", BCB(230), tt, 0.0, fade)
        if fade > 0.02:
            card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            photo_card(card, f"{PH}/dhook.jpg", (70, 800, 1010, 1197), tt, 0, T_B2)
            if fade < 1: card.putalpha(card.getchannel("A").point(lambda v: int(v * fade)))
            im.alpha_composite(card)
        d = ImageDraw.Draw(im, "RGBA")
        la = ease((tt - wt(1, 8)) / 0.2) * fade
        if la > 0:
            chip(d, W / 2, 1250, "FOR SALE SINCE APRIL \u00b7 NO PRICE CUT", la, anchor="c", f=SMB(30), col=OFF, outline=GREY)
        return
    a = ease((tt - T_B2 - 0.1) / 0.3) * (1 - ease((tt - T_LOOK) / 0.2))
    if a <= 0: return
    yo = lerp(40, 0, eout((tt - T_B2 - 0.1) / 0.35))
    panel(d, (64, 330 + yo, 948, 1330 + yo), a, title="NEXTPLANE SELLER PROFILE", sub="DEALER \u00b7 NAME WITHHELD")
    rows = [("71 DAYS", "THEIR AIRPLANES USUALLY SELL IN", T_B2 + 0.35), ("+27%", "THEY ASK ABOVE MARKET, ON AVERAGE", wt(2, 3)),
            ("1 IN 7", "OF THEIR AIRPLANES GET A PRICE CUT", wt(2, 9))]
    for k, (val, lab, t0) in enumerate(rows):
        y0 = 450 + yo + k * 230
        la = ease((tt - t0 + 0.1) / 0.25) * a
        if la <= 0: continue
        d.text((110, y0), lab, font=SMB(30), fill=(*GREY, int(255 * la)), anchor="lm")
        drop_in(im, (104, y0 + 95), val, BCB(140), CYAN if k == 1 else WHITE, tt, t0 - 0.1)
        d = ImageDraw.Draw(im, "RGBA")
    sa = ease((tt - wt(2, 11)) / 0.25) * a
    stamp(im, W / 2, 1210 + yo, "THIS ONE: 211 DAYS, NO CUT", sa, ang=-4, col=CYAN, size=58)

def scene_llcf33(im, tt):
    """SELLER SIDE (one-airplane LLC): N781WC 1987 Beechcraft F33A Bonanza, private ad tap_2454525 listed Apr 20 2026.
    Registered to an LLC since Apr 18 2024 (cert_issue_date); that LLC name holds 1 aircraft in the FAA registry.
    Price history (aircraft_price_history): $385,000 -> $375,000 May 16 -> $369,500 May 29 -> $365,000 Jun 13
    -> $349,000 Aug 25 -> $339,000 Oct 21 (five cuts, -$46,000). Tail, LLC name and location deliberately not shown."""
    hook = tt < T_B2 + 0.3
    im.alpha_composite(blur_backdrop(f"{PH}/lhook.jpg" if hook else f"{PH}/lbg.jpg", 0.5 if hook else 0.34))
    im.alpha_composite(GRAD)
    d = ImageDraw.Draw(im, "RGBA")
    brand_bug(im)
    if tt < T_B2 + 0.25:
        fade = 1 - ease((tt - T_B2) / 0.25)
        chip(d, W / 2, 360, "WHO'S SELLING IT?", fade, anchor="c")
        shadow_text(d, (W / 2, 460), "BEECHCRAFT BONANZA F33A", BCB(80), OFF, fade)
        punch(im, (W / 2, 640), "$339,000", BCB(230), tt, 0.0, fade)
        if fade > 0.02:
            card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            photo_card(card, f"{PH}/lhook.jpg", (70, 800, 1010, 1197), tt, 0, T_B2)
            if fade < 1: card.putalpha(card.getchannel("A").point(lambda v: int(v * fade)))
            im.alpha_composite(card)
        d = ImageDraw.Draw(im, "RGBA")
        la = ease((tt - wt(1, 6)) / 0.2) * fade
        if la > 0:
            chip(d, W / 2, 1250, "SELLER: AN LLC \u00b7 OWNS 1 AIRPLANE", la, anchor="c", f=SMB(30), col=OFF, outline=GREY)
        return
    a = ease((tt - T_B2 - 0.1) / 0.3) * (1 - ease((tt - T_LOOK) / 0.2))
    if a <= 0: return
    yo = lerp(40, 0, eout((tt - T_B2 - 0.1) / 0.35))
    panel(d, (64, 330 + yo, 948, 1230 + yo), a, title="NEXTPLANE SELLER PROFILE", sub="LLC \u00b7 1 AIRPLANE")
    d.text((110, 455 + yo), "OWNED BY THE LLC SINCE 2024", font=SMB(28), fill=(*GREY, int(255 * a)), anchor="lm")
    pts = [(0.0, 385000, "APR"), (0.16, 375000, False), (0.26, 369500, False), (0.36, 365000, False), (0.62, 349000, False), (0.84, 339000, "OCT 21")]
    box = (120, 580 + yo, 880, 1000 + yo)
    ymin, ymax = 325000, 395000
    X, Y = step_chart(d, box, pts, wt(2, 0), wt(2, 10), tt, ymin, ymax, a)
    ba = ease((tt - wt(2, 10)) / 0.3) * a
    if ba > 0:
        v = counter(46000, tt, wt(2, 10), 0.5)
        yc = Y(377000)
        d.rounded_rectangle([590, yc - 42, 880, yc + 42], radius=12, fill=(8, 20, 31, int(230 * ba)), outline=(*CYAN, int(200 * ba)), width=3)
        d.text((735, yc), "-" + money(round(v / 100) * 100), font=BCB(64), fill=(*CYAN, int(255 * ba)), anchor="mm")
    stamp(im, W / 2, 1135 + yo, "5 CUTS SINCE APRIL", ease((tt - wt(2, 11)) / 0.25) * a, ang=-4, col=WHITE, size=52)

def scene_dlr3(im, tt):
    """SELLER SIDE v2 (dealer first): dealer (name withheld), dealer_stats_monthly 2026-11-01: first listing seen 2026-04-14,
    29 listings, 15 sold, median 71 days to sell, 14.3% cut, avg ask +26.69% vs market (10 priced). Example: N735AB Cessna 182Q,
    $289,000 since Apr 18 2026, no price change (211 days). Tail, price, name, location not shown."""
    hook = tt < T_B2 + 0.3
    im.alpha_composite(blur_backdrop(f"{PH}/dhook.jpg" if hook else f"{PH}/dbg.jpg", 0.5 if hook else 0.34))
    im.alpha_composite(GRAD)
    d = ImageDraw.Draw(im, "RGBA")
    brand_bug(im)
    if tt < T_B2 + 0.25:
        fade = 1 - ease((tt - T_B2) / 0.25)
        chip(d, W / 2, 360, "WHO'S SELLING IT?", fade, anchor="c")
        shadow_text(d, (W / 2, 460), "ONE DEALER, SINCE APRIL", BCB(84), OFF, fade)
        punch(im, (W / 2, 640), "29 AIRPLANES", BCB(165), tt, 0.0, fade)
        if fade > 0.02:
            card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            photo_card(card, f"{PH}/dhook.jpg", (70, 800, 1010, 1197), tt, 0, T_B2)
            if fade < 1: card.putalpha(card.getchannel("A").point(lambda v: int(v * fade)))
            im.alpha_composite(card)
        d = ImageDraw.Draw(im, "RGBA")
        la = ease((tt - wt(1, 4)) / 0.2) * fade
        if la > 0:
            chip(d, W / 2, 1250, "29 LISTED \u00b7 15 SOLD \u00b7 NAME WITHHELD", la, anchor="c", f=SMB(30), col=OFF, outline=GREY)
        return
    a = ease((tt - T_B2 - 0.1) / 0.3) * (1 - ease((tt - T_LOOK) / 0.2))
    if a <= 0: return
    yo = lerp(40, 0, eout((tt - T_B2 - 0.1) / 0.35))
    panel(d, (64, 330 + yo, 948, 1330 + yo), a, title="NEXTPLANE DEALER PROFILE", sub="NAME WITHHELD")
    rows = [("+27%", "THEY ASK ABOVE MARKET, ON AVERAGE", wt(2, 2)), ("1 IN 7", "OF THEIR AIRPLANES GET A PRICE CUT", wt(2, 5)),
            ("71 DAYS", "THEIR AIRPLANES USUALLY SELL IN", wt(2, 6, True))]
    for k, (val, lab, t0) in enumerate(rows):
        y0 = 450 + yo + k * 230
        la = ease((tt - t0 + 0.1) / 0.25) * a
        if la <= 0: continue
        d.text((110, y0), lab, font=SMB(30), fill=(*GREY, int(255 * la)), anchor="lm")
        drop_in(im, (104, y0 + 95), val, BCB(140), CYAN if k == 0 else WHITE, tt, t0 - 0.1)
        d = ImageDraw.Draw(im, "RGBA")
    sa = ease((tt - wt(2, 8)) / 0.25) * a
    stamp(im, W / 2, 1210 + yo, "THIS SKYLANE: 7 MONTHS, NO CUT", sa, ang=-4, col=CYAN, size=54)

def scene_llc3(im, tt):
    """SELLER SIDE v2 (one-airplane LLC): N9020G 1972 Cessna 182N Skylane, private ad tap_2457208 listed Jun 17 2026; the ad's
    seller name appears on 1 tail only in NextPlane listings (2026); registered owner an LLC since Sep 21 2023 holding 1 aircraft.
    Price history: $155,000 -> $150,000 Aug 1 -> $140,000 Sep 29 -> $125,000 Oct 25 (3 cuts, -$30,000). Still listed Nov 13.
    Tail, LLC name and location not shown."""
    hook = tt < T_B2 + 0.3
    im.alpha_composite(blur_backdrop(f"{PH}/lhook2.jpg" if hook else f"{PH}/dbg.jpg", 0.5 if hook else 0.34))
    im.alpha_composite(GRAD)
    d = ImageDraw.Draw(im, "RGBA")
    brand_bug(im)
    if tt < T_B2 + 0.25:
        fade = 1 - ease((tt - T_B2) / 0.25)
        chip(d, W / 2, 360, "WHO'S SELLING IT?", fade, anchor="c")
        shadow_text(d, (W / 2, 460), "ONE SELLER, ONE AD IN 2026", BCB(84), OFF, fade)
        punch(im, (W / 2, 640), "1 AIRPLANE", BCB(190), tt, 0.0, fade)
        if fade > 0.02:
            card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            photo_card(card, f"{PH}/lhook2.jpg", (70, 800, 1010, 1197), tt, 0, T_B2)
            if fade < 1: card.putalpha(card.getchannel("A").point(lambda v: int(v * fade)))
            im.alpha_composite(card)
        d = ImageDraw.Draw(im, "RGBA")
        la = ease((tt - wt(1, 7)) / 0.2) * fade
        if la > 0:
            chip(d, W / 2, 1250, "AN LLC \u00b7 OWNS 1 AIRPLANE \u00b7 1972 SKYLANE", la, anchor="c", f=SMB(30), col=OFF, outline=GREY)
        return
    a = ease((tt - T_B2 - 0.1) / 0.3) * (1 - ease((tt - T_LOOK) / 0.2))
    if a <= 0: return
    yo = lerp(40, 0, eout((tt - T_B2 - 0.1) / 0.35))
    panel(d, (64, 330 + yo, 948, 1230 + yo), a, title="NEXTPLANE SELLER PROFILE", sub="LLC \u00b7 1 AIRPLANE")
    d.text((110, 455 + yo), "ITS ONLY AD THIS YEAR \u00b7 PRICE HISTORY", font=SMB(28), fill=(*GREY, int(255 * a)), anchor="lm")
    pts = [(0.0, 155000, "JUN 17"), (0.25, 150000, False), (0.55, 140000, False), (0.78, 125000, "OCT 25")]
    box = (120, 580 + yo, 880, 1000 + yo)
    ymin, ymax = 115000, 165000
    X, Y = step_chart(d, box, pts, wt(2, 0), wt(2, 4, True), tt, ymin, ymax, a)
    ba = ease((tt - wt(2, 5)) / 0.3) * a
    if ba > 0:
        v = counter(30000, tt, wt(2, 5), 0.5)
        yc = Y(152000)
        d.rounded_rectangle([590, yc - 42, 880, yc + 42], radius=12, fill=(8, 20, 31, int(230 * ba)), outline=(*CYAN, int(200 * ba)), width=3)
        d.text((735, yc), "-" + money(round(v / 100) * 100), font=BCB(64), fill=(*CYAN, int(255 * ba)), anchor="mm")
    stamp(im, W / 2, 1135 + yo, "3 CUTS SINCE JUNE", ease((tt - wt(2, 3)) / 0.25) * a, ang=-4, col=WHITE, size=52)

def hook_question(im, d, tt, who, photo, chip_txt, chip_at):
    fade = 1 - ease((tt - T_B2) / 0.25)
    chip(d, W / 2, 360, "SELLER STRATEGY", fade, anchor="c")
    shadow_text(d, (W / 2, 470), "DO YOU KNOW THE", BCB(84), OFF, fade)
    punch(im, (W / 2, 610), who + " STRATEGY?", BCB(118), tt, 0.0, fade)
    if fade > 0.02:
        card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        photo_card(card, photo, (70, 760, 1010, 1157), tt, 0, T_B2)
        if fade < 1: card.putalpha(card.getchannel("A").point(lambda v: int(v * fade)))
        im.alpha_composite(card)
    d = ImageDraw.Draw(im, "RGBA")
    la = ease((tt - wt(1, chip_at)) / 0.2) * fade
    if la > 0:
        chip(d, W / 2, 1220, chip_txt, la, anchor="c", f=SMB(30), col=OFF, outline=GREY)

def scene_dlr5(im, tt):
    """SELLER STRATEGY v4 (question first): same facts as scene_dlr3 (dealer_stats_monthly 2026-11-01; N735AB example)."""
    hook = tt < T_B2 + 0.3
    im.alpha_composite(blur_backdrop(f"{PH}/dhook.jpg" if hook else f"{PH}/dbg.jpg", 0.5 if hook else 0.34))
    im.alpha_composite(GRAD)
    d = ImageDraw.Draw(im, "RGBA")
    brand_bug(im)
    if tt < T_B2 + 0.25:
        hook_question(im, d, tt, "DEALER'S", f"{PH}/dhook.jpg", "A DEALER \u00b7 NAME WITHHELD", 8)
        return
    a = ease((tt - T_B2 - 0.1) / 0.3) * (1 - ease((tt - T_LOOK) / 0.2))
    if a <= 0: return
    yo = lerp(40, 0, eout((tt - T_B2 - 0.1) / 0.35))
    panel(d, (64, 330 + yo, 948, 1330 + yo), a, title="NEXTPLANE DEALER PROFILE", sub="NAME WITHHELD")
    d.text((110, 450 + yo), "29 LISTED SINCE APRIL \u00b7 15 SOLD", font=SMB(30), fill=(*OFF, int(255 * a)), anchor="lm")
    rows = [("+27%", "THEY ASK ABOVE MARKET, ON AVERAGE", wt(2, 2)), ("1 IN 7", "OF THEIR AIRPLANES GET A PRICE CUT", wt(2, 8)),
            ("71 DAYS", "THEIR AIRPLANES USUALLY SELL IN", wt(2, 9, True))]
    for k, (val, lab, t0) in enumerate(rows):
        y0 = 540 + yo + k * 200
        la = ease((tt - t0 + 0.1) / 0.25) * a
        if la <= 0: continue
        d.text((110, y0), lab, font=SMB(28), fill=(*GREY, int(255 * la)), anchor="lm")
        drop_in(im, (104, y0 + 88), val, BCB(124), CYAN if k == 0 else WHITE, tt, t0 - 0.1)
        d = ImageDraw.Draw(im, "RGBA")
    sa = ease((tt - wt(2, 11)) / 0.25) * a
    stamp(im, W / 2, 1220 + yo, "THIS SKYLANE: 7 MONTHS, NO CUT", sa, ang=-4, col=CYAN, size=54)

def scene_llc6(im, tt):
    """SELLER STRATEGY v4 (question first): same facts as scene_llc3 (N9020G; owner LLC with 1 aircraft; ad seller name on 1 tail)."""
    hook = tt < T_B2 + 0.3
    im.alpha_composite(blur_backdrop(f"{PH}/lhook2.jpg" if hook else f"{PH}/dbg.jpg", 0.5 if hook else 0.34))
    im.alpha_composite(GRAD)
    d = ImageDraw.Draw(im, "RGBA")
    brand_bug(im)
    if tt < T_B2 + 0.25:
        hook_question(im, d, tt, "OWNER'S", f"{PH}/lhook2.jpg", "PRIVATE SELLER \u00b7 AN LLC", 8)
        return
    a = ease((tt - T_B2 - 0.1) / 0.3) * (1 - ease((tt - T_LOOK) / 0.2))
    if a <= 0: return
    yo = lerp(40, 0, eout((tt - T_B2 - 0.1) / 0.35))
    panel(d, (64, 330 + yo, 948, 1230 + yo), a, title="NEXTPLANE SELLER PROFILE", sub="NAME WITHHELD")
    tags = [("1 LLC", 1), ("1 AIRPLANE", 3), ("1 AD IN 2026", 7)]
    x = 110
    for txt, wi in tags:
        ca = ease((tt - wt(2, wi) + 0.05) / 0.2) * a
        if ca > 0: x += chip(d, x, 460 + yo, txt, ca, f=SMB(30)) + 16
        else: x += d.textlength(txt, font=SMB(30)) + 60
    pts = [(0.0, 155000, "JUN 17"), (0.25, 150000, False), (0.55, 140000, False), (0.78, 125000, "OCT 25")]
    box = (120, 600 + yo, 880, 1000 + yo)
    ymin, ymax = 115000, 165000
    X, Y = step_chart(d, box, pts, wt(2, 7), wt(2, 9, True), tt, ymin, ymax, a)
    ba = ease((tt - wt(2, 10)) / 0.3) * a
    if ba > 0:
        v = counter(30000, tt, wt(2, 10), 0.5)
        yc = Y(152000)
        d.rounded_rectangle([590, yc - 42, 880, yc + 42], radius=12, fill=(8, 20, 31, int(230 * ba)), outline=(*CYAN, int(200 * ba)), width=3)
        d.text((735, yc), "-" + money(round(v / 100) * 100), font=BCB(64), fill=(*CYAN, int(255 * ba)), anchor="mm")
    stamp(im, W / 2, 1135 + yo, "3 CUTS SINCE JUNE", ease((tt - wt(2, 9)) / 0.25) * a, ang=-4, col=WHITE, size=52)



# ---- SELLER STRATEGY — DEALER daily clips (sdl_<x>): copy scene_sdl_f33a, change only DLR numbers, word anchors, photos ----
# DLR[slug]: profile figures from dealer_stats_monthly (latest snapshot) vs the median US dealer meeting the same thresholds
# (scored_listings >= 5 for ask vs market and cut share, sold_total >= 5 for days to sell). Rows: (value, label, beat-2 word,
# typical-dealer value). Never the dealer's name/city/state, the tail, or the example airplane's asking price.
DLR = {
 # dealer c95bd3be-534a-4de4-ac63-35bcb07f9c17 (VOLUME DEALER; snapshot 2026-12-01 listings_total 202, sold_total 132), restated
 # per AIRPLANE (distinct US N-numbers across both data sources, query in campaign/seller/DATA_20261222_sdl_c182t.md): 120
 # airplanes since Apr 13 2026 (119 single-engine), 83 sold, median 37 days first seen -> sold, 81 of 120 (67.5%) never showed a
 # price in any ad. Typical dealer (238 dealers with >= 5 sold airplanes, same method): 13 airplanes, 64 days, 3.6% no price.
 # The table's 1.4% cut share is NOT used: with no price in most ads a cut cannot be recorded. Example: 2005 Cessna 182T N2131A
 # (s/n 18281649 = FAA), ads 223929713 (May 2) and tap_2417739 (Aug 13), no price in either, still listed Dec 21.
 "sdl_c182t": dict(hook="hook.jpg", back="back.jpg", head="83 OF THEIR AIRPLANES SOLD SINCE APRIL", hook_at=8,
     rows=[("68%", "OF THEIR AIRPLANES: NO PRICE IN THE AD", 0, "4%"), ("37 DAYS", "THEIR AIRPLANES USUALLY SELL IN", 10, "64 DAYS"),
           ("120", "AIRPLANES LISTED SINCE APRIL", 12, "13")],
     stamp=("THIS SKYLANE: NO PRICE SINCE MAY", 14), kind="VOLUME DEALER"),
 # dealer 1b741924-1c8f-41ee-a8f9-a7eb98e747e7, snapshot 2026-12-01: first listing Apr 14 2026, 43 listings, 20 sold,
 # avg ask +11.77% vs market (15 scored), 47.8% with a price cut, median 75.5 days to sell. Typical dealer (same snapshot):
 # +2.84% (n=53), 25% cut, 60.5 days (n=250). Example: 1976 Piper Arrow II N6999J (ad 259701799, s/n 28R-7635373), first
 # seen Aug 25 2026, cuts Sep 25, Oct 9, Nov 7 2026, still listed Dec 7. Type STARTS HIGH, THEN CUTS.
 "sdl_arrow": dict(hook="hook.jpg", back="back.jpg", head="43 LISTED SINCE APRIL \u00b7 20 SOLD", hook_at=8,
     rows=[("+12%", "THEY ASK ABOVE MARKET, ON AVERAGE", 3, "+3%"), ("1 IN 2", "OF THEIR AIRPLANES GET A PRICE CUT", 8, "1 IN 4"),
           ("76 DAYS", "THEIR AIRPLANES USUALLY SELL IN", 10, "61 DAYS")],
     stamp=("THIS ARROW: 3 CUTS SINCE SEPT.", 12), kind="STARTS HIGH, THEN CUTS"),
 # dealer 0254176e-1ff1-497a-9396-a95efd034bd8, snapshot 2026-11-01: first listing Apr 14 2026, 66 listings, 34 sold,
 # avg ask +16.00% vs market (16 scored), 50.0% with a price cut, median 67 days to sell. Typical dealer: +2.83%, 25.45%, 58 d.
 # Example: 1989 Bonanza F33A N57GW (ad 257530747), first seen Jun 20 2026, cuts Oct 27 and Nov 5 2026, still listed Nov 21.
 "sdl_f33a": dict(hook="hook.jpg", back="back.jpg", head="66 LISTED SINCE APRIL \u00b7 34 SOLD", hook_at=8,
     rows=[("+16%", "THEY ASK ABOVE MARKET, ON AVERAGE", 3, "+3%"), ("1 IN 2", "OF THEIR AIRPLANES GET A PRICE CUT", 8, "1 IN 4"),
           ("67 DAYS", "THEIR AIRPLANES USUALLY SELL IN", 10, "58 DAYS")],
     stamp=("THIS BONANZA: 5 MONTHS, 2 CUTS", 12), kind="STARTS HIGH, THEN CUTS"),
}

def scene_sdl(im, tt):
    c = DLR[V]
    hook = tt < T_B2 + 0.3
    im.alpha_composite(blur_backdrop(f"{PH}/{c['hook'] if hook else c['back']}", 0.5 if hook else 0.34))
    im.alpha_composite(GRAD)
    d = ImageDraw.Draw(im, "RGBA")
    brand_bug(im)
    if tt < T_B2 + 0.25:
        hook_question(im, d, tt, "DEALER'S", f"{PH}/{c['hook']}", "A DEALER \u00b7 NAME WITHHELD", c["hook_at"])
        return
    a = ease((tt - T_B2 - 0.1) / 0.3) * (1 - ease((tt - T_LOOK) / 0.2))
    if a <= 0: return
    yo = lerp(40, 0, eout((tt - T_B2 - 0.1) / 0.35))
    panel(d, (64, 330 + yo, 948, 1330 + yo), a, title="NEXTPLANE DEALER PROFILE", sub="NAME WITHHELD")
    d.text((110, 450 + yo), c["head"], font=SMB(30), fill=(*OFF, int(255 * a)), anchor="lm")
    for k, (val, lab, wi, typ) in enumerate(c["rows"]):
        t0 = wt(2, wi)
        y0 = 540 + yo + k * 200
        la = ease((tt - t0 + 0.1) / 0.25) * a
        if la <= 0: continue
        d.text((110, y0), lab, font=SMB(28), fill=(*GREY, int(255 * la)), anchor="lm")
        drop_in(im, (104, y0 + 88), val, BCB(124), CYAN if k == 0 else WHITE, tt, t0 - 0.1)
        d = ImageDraw.Draw(im, "RGBA")
        d.text((900, y0 + 66), "TYPICAL DEALER", font=SMB(24), fill=(*GREY, int(220 * la)), anchor="rm")
        d.text((900, y0 + 112), typ, font=BCB(56), fill=(*OFF, int(235 * la)), anchor="rm")
    st, w2 = c["stamp"]
    stamp(im, W / 2, 1220 + yo, st, ease((tt - wt(2, w2)) / 0.25) * a, ang=-4, col=CYAN, size=54)

# ---- SELLER STRATEGY — OWNER daily clips (sow_<x>): generic scene_sow() driven by SOW[slug] (from pilot scene_llc6) ----
# All three must hold (RUNBOOK §1b): ad seller_type private; registered owner (aircraft_master, LLC or individual) holds exactly
# 1 aircraft; the ad seller_name is on exactly 1 tail in aircraft_listings this year. Never the owner's name/city/state or the tail.
# chips: rows of (text, beat-2 word); pts: (xfrac, price, label) for the step chart (drawn from the start of beat 2);
# off: (total cut in dollars, beat-2 word); stamp: (text, beat-2 word).
SOW = {
 # N17988 1977 Beechcraft V35B Bonanza s/n D-10026 (FAA year+serial match), registrant type 1 (individual) with 1 aircraft;
 # ad tap_2461525 seller_type private, seller name on 1 tail; first seen Oct 17 2026 at $186,500, cuts Nov 5 -> $179,500 and
 # Nov 13 -> $164,500 (aircraft_price_history), still listed Nov 25. x axis Oct 17 -> Nov 28 (42 days).
 "sow_v35b": dict(hook="hook.jpg", back="back.jpg", hook_chip="PRIVATE SELLER \u00b7 NAME WITHHELD", hook_at=8,
     chips=[[("FOR SALE BY OWNER", 0), ("A PRIVATE OWNER", 1)], [("NO OTHER AIRPLANE FOR SALE IN 2026", 3)]],
     pts=[(0.0, 186500, "OCT 17"), (19 / 42, 179500, False), (27 / 42, 164500, "NOV 13")], ymin=155000, ymax=195000,
     off=(22000, 14), stamp=("2 CUTS IN NOVEMBER", 11)),
 # N7176T 1959 Cessna 172A s/n 46776 (FAA serial match), registrant type 1 (individual) with 1 aircraft; ad tap_2458450
 # seller_type private, seller name on 1 tail; first seen Jul 21 2026 at $130,000; cuts Sep 1 $129,000, Sep 9 $125,000,
 # Sep 21 $120,000, Sep 29 $115,000, Nov 9 $110,000, Dec 13 $105,000 (aircraft_price_history); last seen Dec 13.
 # x axis Jul 21 -> Dec 18 (150 days) so the last price label clears the panel edge; intermediate steps unlabelled.
 # N305VP 1977 Piper PA-32R-300 Lance s/n 32R-7780321 (FAA serial match), registrant type 1 (individual) with 1 aircraft;
 # ad tap_2458443 seller_type private, seller name on 1 ad / 1 tail, only ad for the serial; first seen Jul 21 2026 at $210,000;
 # cuts Aug 1 $195,000, Aug 17 $175,000, Aug 25 $165,000 (aircraft_price_history); no change since, last seen Dec 29.
 # x axis Jul 21 -> Jan 5 (168 days, the post day).
 "sow_lance": dict(hook="hook.jpg", back="back.jpg", hook_chip="PRIVATE SELLER \u00b7 NAME WITHHELD", hook_at=8,
     chips=[[("FOR SALE BY OWNER", 0), ("A PRIVATE OWNER", 1)], [("NO OTHER AIRPLANE FOR SALE IN 2026", 3)]],
     pts=[(0.0, 210000, "JUL 21"), (11 / 168, 195000, False), (27 / 168, 175000, False), (35 / 168, 165000, "AUG 25")],
     ymin=152000, ymax=220000, off=(45000, 14), stamp=("3 CUTS IN AUGUST", 11)),
 "sow_c172a": dict(hook="hook.jpg", back="back.jpg", hook_chip="PRIVATE SELLER \u00b7 NAME WITHHELD", hook_at=8,
     chips=[[("FOR SALE BY OWNER", 0), ("A PRIVATE OWNER", 1)], [("NO OTHER AIRPLANE FOR SALE IN 2026", 3)]],
     pts=[(0.0, 130000, "JUL 21"), (42 / 150, 129000, False), (50 / 150, 125000, False), (62 / 150, 120000, False),
          (70 / 150, 115000, False), (111 / 150, 110000, False), (145 / 150, 105000, "DEC 13")], ymin=96000, ymax=138000,
     off=(25000, 14), stamp=("6 CUTS SINCE SEPT.", 11)),
}

def scene_sow(im, tt):
    c = SOW[V]
    hook = tt < T_B2 + 0.3
    im.alpha_composite(blur_backdrop(f"{PH}/{c['hook'] if hook else c['back']}", 0.5 if hook else 0.34))
    im.alpha_composite(GRAD)
    d = ImageDraw.Draw(im, "RGBA")
    brand_bug(im)
    if tt < T_B2 + 0.25:
        hook_question(im, d, tt, "OWNER'S", f"{PH}/{c['hook']}", c["hook_chip"], c["hook_at"])
        return
    a = ease((tt - T_B2 - 0.1) / 0.3) * (1 - ease((tt - T_LOOK) / 0.2))
    if a <= 0: return
    yo = lerp(40, 0, eout((tt - T_B2 - 0.1) / 0.35))
    panel(d, (64, 330 + yo, 948, 1290 + yo), a, title="NEXTPLANE SELLER PROFILE", sub="NAME WITHHELD")
    for r, row in enumerate(c["chips"]):
        x = 110
        for txt, wi in row:
            ca = ease((tt - wt(2, wi) + 0.05) / 0.2) * a
            if ca > 0: x += chip(d, x, 460 + r * 76 + yo, txt, ca, f=SMB(30)) + 16
            else: x += d.textlength(txt, font=SMB(30)) + 60
    box = (120, 680 + yo, 880, 1060 + yo)
    X, Y = step_chart(d, box, c["pts"], T_B2 + 0.3, wt(2, c["off"][1] - 1, True), tt, c["ymin"], c["ymax"], a)
    off, wo = c["off"]
    ba = ease((tt - wt(2, wo)) / 0.3) * a
    if ba > 0:
        v = counter(off, tt, wt(2, wo), 0.5)
        yc = Y(c["ymax"] - (c["ymax"] - c["ymin"]) * 0.12)
        d.rounded_rectangle([590, yc - 42, 880, yc + 42], radius=12, fill=(8, 20, 31, int(230 * ba)), outline=(*CYAN, int(200 * ba)), width=3)
        d.text((735, yc), "-" + money(round(v / 100) * 100), font=BCB(64), fill=(*CYAN, int(255 * ba)), anchor="mm")
    st, ws = c["stamp"]
    stamp(im, W / 2, 1195 + yo, st, ease((tt - wt(2, ws)) / 0.25) * a, ang=-4, col=WHITE, size=52)

_EB = []
def endbg():
    if not _EB:
        g = Image.new("RGB", (1, H))
        for y in range(H):
            k = y / H
            g.putpixel((0, y), (int(lerp(18, 8, k)), int(lerp(48, 22, k)), int(lerp(72, 34, k))))
        _EB.append(g.resize((W, H)).convert("RGBA"))
    return _EB[0]

SCENE = scene_sdl if V.startswith("sdl_") else scene_sow if V.startswith("sow_") else scene_demo if V.startswith("demo_") else scene_liq if V.startswith("liq") else scene_cuts if V.startswith("cuts") else scene_num if V.startswith("num_") else {"sr20": scene_sr20, "a36": scene_a36, "mirage": scene_mirage, "pa32": scene_pa32, "m20k": scene_m20k, "sr22t": scene_sr22t, "a36cut": scene_a36cut, "sr20g6": scene_sr20g6, "arrow3": scene_arrow3, "c182n": scene_c182n, "c172s": scene_c172s, "c182p": scene_c182p, "sr20bm": scene_sr20bm, "f33a": scene_f33a, "g36up": scene_g36up, "sr22tup": scene_sr22tup, "a36eng": scene_a36eng, "dlr182": scene_dlr182, "llcf33": scene_llcf33, "dlr3": scene_dlr3, "llc3": scene_llc3, "dlr4": scene_dlr3, "llc4": scene_llc3, "dlr5": scene_dlr5, "llc6": scene_llc6}[V]
TAILS = ["YOUR N-NUMBER"] if V.startswith(("sdl_", "sow_")) else [DEMO[V]["tail"]] if V.startswith("demo_") else ["YOUR N-NUMBER"] if V.startswith(("liq", "cuts", "num_")) else {"sr20": ["N881PF"], "a36": ["N29DL", "N72MD"], "mirage": ["N27RZ"], "pa32": ["N123BE"], "m20k": ["N231HB", "N3594H"], "sr22t": ["N236CB"], "a36cut": ["N614MM"], "sr20g6": ["N665M", "N34AS"], "arrow3": ["N41GF", "N6089H"], "c182n": ["N9051G", "N9164G"], "c172s": ["N20818"], "c182p": ["N9802E"], "sr20bm": ["N190BM"], "f33a": ["N22099"], "g36up": ["N6980B"], "sr22tup": ["N784RJ"], "a36eng": ["N8088J", "N85BB"], "dlr182": ["YOUR N-NUMBER"], "llcf33": ["YOUR N-NUMBER"], "dlr3": ["YOUR N-NUMBER"], "llc3": ["YOUR N-NUMBER"], "dlr4": ["YOUR N-NUMBER"], "llc4": ["YOUR N-NUMBER"], "dlr5": ["YOUR N-NUMBER"], "llc6": ["YOUR N-NUMBER"]}[V]

def frame(i):
    global GRAD
    if GRAD is None: GRAD = gradient(None)
    tt = i / FPS
    im = Image.new("RGBA", (W, H), (*NAVY, 255))
    if tt < T_END:
        SCENE(im, tt)
        if tt >= T_LOOK:
            # darken + lookup
            ov = Image.new("RGBA", (W, H), (*NAVY, int(170 * ease((tt - T_LOOK) / 0.25))))
            im.alpha_composite(ov)
            brand_bug(im)
            lookup(im, tt, T_LOOK, TAILS)
        draw_caption(im, tt)
        # crossfade into end card
    else:
        te = tt - T_END
        im = draw_endcard(endbg().copy(), te, FD, LOGO)
    return im.convert("RGB")

if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[2] == "info":
        print(json.dumps({"total": TOTAL, "nf": NF, "offs": OFFS, "t_b2": T_B2, "t_look": T_LOOK, "t_end": T_END}))
        sys.exit()
    wk = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    nw = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    out = f"{ROOT}/frames_{V}"; os.makedirs(out, exist_ok=True)
    only = os.environ.get("ONLY")
    rng = [int(x) for x in only.split(",")] if only else range(wk, NF, nw)
    for i in rng:
        frame(i).save(f"{out}/f{i:05d}.jpg", quality=92)
