# ---------- card text boxes (CSS px) ----------
SEC = json.load(open(f"{CAP}/sections.json"))
def BX(key, txt, n=1, pad=0, x1=None, exact=False):
    k = 0
    for b in SEC[key]["boxes"]:
        if (b["t"] == txt) if exact else b["t"].startswith(txt):
            k += 1
            if k == n:
                return (b["x"] - pad, b["y"] - pad, (x1 if x1 is not None else b["x"] + b["w"]) + pad, b["y"] + b["h"] + pad)
    raise KeyError((key, txt))
def BXS(key, *txts, pad=2):
    out = []
    for t in txts:
        n = 1
        while True:
            try: out.append(BX(key, t, n, pad=pad)); n += 1
            except KeyError: break
    return out
def UNION(*bs): return (min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs))
SM = "summary"
# Masking (Alex): owner names (people and LLCs), seller and dealer names, phone numbers, data-source labels and fine print.
RELABEL = {SM: [(BX(SM, "NTSB DAMAGE"), "ACCIDENT RECORD"), (BX(SM, "SERVICE REPORTS"), "MODEL-WIDE SERVICE PROBLEMS")],
           "sdr": [(BX("sdr", "No Service Difficulty"), "No service problem reports on this aircraft.")]}
EXTRA_BLUR = {SM: BXS(SM, "BEACH RICHARD J", "Federal accident database", "Matched by serial number", "FAA document index", "Deregistration file", "Records searched"),
              "listhist": [(96, 262, 430, 304)],
              "reg": BXS("reg", "BEACH RICHARD J", "The FAA registry", "No security conveyance indexed in", "Repossession (REP)", "A dereg_removed",
                         "Derived from the FAA", "Engine and propeller securit", "Enter the engine"),
              "opcost": BXS("opcost", "Region:"),
              "before": BXS("before", "They have"),
              "sellerusual": BXS("sellerusual", "They have")}

def rep_label(im, txt):
    d = ImageDraw.Draw(im, "RGBA"); d.text((70, 925), txt, font=MR(18), fill=(200, 210, 218, 190), anchor="lm")
def big_line(d, y, txt, f=None, fill=OFF, p=1.0):
    f = f or BB(62); d.text((W / 2, y), txt, font=f, fill=(*fill, int(255 * min(max(p, 0), 1))), anchor="mm")
def chip_c(d, y, txt, f=None, fill=CYAN, fg=NAVY):
    f = f or MB(26); tw = d.textlength(txt, font=f); chip(d, W / 2 - tw / 2 - 18, y, txt, fill=fill, fg=fg, f=f)
RED = (230, 120, 110); AMBER = (240, 170, 80)
REP = "REPRESENTATIVE PHOTO · CIRRUS SR20 (EARLIER GENERATION) · NOT THE AIRCRAFT FOR SALE"
P1, P2, P3, P4 = "sr20-0.jpg", "sr20-1.jpg", "sr20-4.jpg", "sr20-5.jpg"
def dimbg(im, t, s0, s1, ph=P3, blur=14, dark=0.84):
    im.paste(kb(photo_bg(ph, blur=blur, dark=dark), (t - s0) / max(s1 - s0, 1)))

def sc_title(im, t, s0, s1):
    bid = BID["title"]
    tt = trig(bid, "This", 2)
    if t < tt - 0.2:
        dimbg(im, t, s0, s1, P1, blur=8, dark=0.8)
        report_slide(im, t, SM, (90, 70, 1260, 185), [(UNION(BX(SM, "ASKING PRICE"), BX(SM, "$15,719")), s0 + 0.6)], t0=s0, cy=290, maxh=300)
        d = ImageDraw.Draw(im, "RGBA")
        tq = trig(bid, "How")
        if t > tq - 0.1: big_line(d, 620, "HOW MUCH ENGINE IS LEFT FOR THE MONEY?", BB(96), CYAN, (t - tq + 0.1) / 0.4)
        if t > trig(bid, "hundred", 2) - 0.2: chip_c(d, 740, "ABOUT 110 HOURS UNTIL THE ENGINE IS DUE FOR AN OVERHAUL", f=MB(32))
    else:
        im.paste(kb(photo_bg(P1, dark=0.35, focus=(0.5, 0.5)), (t - s0) / (s1 - s0), 1.0, 1.08))
        d = ImageDraw.Draw(im, "RGBA"); d.rectangle([0, 0, W, H], fill=(8, 16, 26, 120))
        p = ease((t - tt) / 0.8)
        d.text((W / 2, 380), "HOW TO BUY A", font=BB(90), fill=(*OFF, int(255 * p)), anchor="mm")
        d.text((W / 2, 505), "CIRRUS SR20", font=BB(170), fill=(*CYAN, int(255 * p)), anchor="mm")
        d.text((W / 2, 645), "ONE REAL AIRPLANE FOR SALE · ONE REAL REPORT · WHAT TO OFFER", font=MB(30), fill=(*OFF, int(220 * p)), anchor="mm")
        rep_label(im, REP)

# ---------- product demo: the lookup ----------
LK = f"{ROOT}/lookup"
LBLUR = {"home": [(1200, 760, 1390, 792)],
         "report": [(1126, 432, 1330, 480), (1476, 644, 1700, 666), (1126, 804, 1330, 846), (418, 1046, 1820, 1066)]}
LRELAB = {"report": [((1128, 364, 1300, 384), "ACCIDENT RECORD"), ((1476, 720, 1700, 742), "MODEL-WIDE SERVICE PROBLEMS")]}
_lk = {}
def lk_img(name, kind):
    if name in _lk: return _lk[name]
    im = Image.open(f"{LK}/{name}").convert("RGB")
    for bx in LBLUR.get(kind, []): im.paste(im.crop(bx).filter(ImageFilter.GaussianBlur(12)), bx[:2])
    dd = ImageDraw.Draw(im)
    for bx, txt in LRELAB.get(kind, []):
        col = im.getpixel((bx[0] - 2, bx[1] + 2)); dd.rectangle(bx, fill=col)
        dd.text((bx[0] + 4, (bx[1] + bx[3]) / 2), txt, font=MB(15), fill=(110, 122, 135), anchor="lm")
    im = im.resize((1600, 900), Image.LANCZOS); _lk[name] = im; return im
def sc_lookup(im, t, s0, s1):
    bid = BID["lookup"]
    dimbg(im, t, s0, s1, P2, blur=14, dark=0.86)
    header_bar(im, "THE LOOKUP", "NEXTPLANE.US · ENTER THE N-NUMBER")
    tty, top = trig(bid, "Type"), trig(bid, "Open")
    if t < tty: name, kind = "l0_home.png", "home"
    elif t < top:
        k = min(5, int((t - tty) / 0.35)); name, kind = (f"l1_type_{k}.png" if t - tty < 2.3 else "l2_typed.png"), "home"
    else: name, kind = "l4_report.png", "report"
    sim = lk_img(name, kind); x, y = 160, 130
    d = ImageDraw.Draw(im, "RGBA"); d.rounded_rectangle([x - 4, y - 4, x + 1604, y + 904], radius=8, outline=(*CYAN, 160), width=3)
    im.paste(sim, (x, y))
    d = ImageDraw.Draw(im, "RGBA")
    if kind == "home" and t > tty - 0.3:
        sc = 1600 / 1920; d.rounded_rectangle([x + 425 * sc, y + 615 * sc, x + 1092 * sc, y + 690 * sc], radius=8, outline=CYAN, width=5)
    tc = trig(bid, "costs")
    if t > tc: chip(d, 1360, 880, "$29 PER AIRPLANE", f=MB(30))

def sc_gen(im, t, s0, s1):
    bid = BID["gen"]
    dimbg(im, t, s0, s1, P2)
    header_bar(im, "FIRST", "WHICH CIRRUS IS THIS?")
    d = ImageDraw.Draw(im, "RGBA")
    gens = ["G1", "G2", "G3", "G4", "G5", "G6", "G7", "G7+"]
    tg = trig(bid, "generations")
    if t > tg - 0.2:
        x = 110
        for i, g in enumerate(gens):
            p = ease((t - tg - i * 0.25) / 0.4)
            if p <= 0: continue
            hero = g == "G6" and t > trig(bid, "confirms")
            fill = CYAN if hero else (15, 42, 63)
            d.rounded_rectangle([x, 170, x + 190, 270], radius=14, fill=(*fill, int(255 * p)), outline=(*CYAN, int(160 * p)), width=2)
            d.text((x + 95, 220), g, font=BB(64), fill=(*(NAVY if hero else OFF), int(255 * p)), anchor="mm")
            if g == "G4" and t > trig(bid, "G4."):
                d.line([x + 20, 250, x + 170, 190], fill=RED, width=7)
            x += 218
    tc = trig(bid, "confirms")
    if t > tc - 0.4:
        report_slide(im, t, "specs", (0, 0, 568, 82), [(UNION(BX("specs", "G6 · 2017"), BX("specs", "Generation G6 per")), tc + 0.3)], t0=tc - 0.4, cy=420, maxh=220, maxw=1100)
    te0 = trig(bid, "entry")
    if t > te0 - 0.3:
        report_slide(im, t, "specs", (0, 100, 568, 155), [(BX("specs", "Lycoming IO-390"), trig(bid, "horsepower"))], t0=te0 - 0.3, cy=640, maxh=170, maxw=1100)
    te = trig(bid, "every")
    if t > te:
        panel(d, [480, 760, 1440, 910]); d.text((960, 805), "EVERY COMPARISON IN THIS EPISODE", font=MB(26), fill=GREY, anchor="mm")
        d.text((960, 865), "G6 SR20 ONLY · BUILT 2017–2023", font=BB(56), fill=CYAN, anchor="mm")

def sc_pick(im, t, s0, s1):
    bid = BID["pick"]
    im.paste(kb(photo_bg(P3, dark=0.45), (t - s0) / (s1 - s0), 1.0, 1.08))
    d = ImageDraw.Draw(im, "RGBA"); rep_label(im, REP)
    to = trig(bid, "Now")
    if t < to - 0.3:
        p = (t - s0 - 0.3) / 1.2
        d.rectangle([0, 0, W, H], fill=(8, 16, 26, 110))
        d.text((W / 2, 380), count(389000, p), font=MB(150), fill=WHITE, anchor="mm")
        d.text((W / 2, 500), "N427LJ · 2019 CIRRUS SR20 G6 · OFFERED BY A LARGE DEALER · NOVATO, CALIFORNIA", font=MB(28), fill=CYAN, anchor="mm")
        if t > trig(bid, "Garmin"): chip_c(d, 590, "GARMIN PERSPECTIVE+ GLASS · GFC 700 AUTOPILOT · AIR CONDITIONING", f=MB(28))
    else:
        d.rectangle([0, 0, W, H], fill=(8, 16, 26, 165))
        p = ease((t - to + 0.3) / 0.6)
        panel(d, [410, 200, 1510, 620]); d.text((W / 2, 280), "HOURS SINCE NEW (PER THE AD)", font=MB(30), fill=GREY, anchor="mm")
        d.text((W / 2, 410), "1,890", font=MB(170), fill=(*CYAN, int(255 * p)), anchor="mm"); d.text((W / 2, 540), "AIRFRAME AND ENGINE", font=MB(30), fill=GREY, anchor="mm")
        if t > trig(bid, "never") - 0.2: chip_c(d, 700, "THE ENGINE HAS NEVER BEEN OVERHAULED", fill=AMBER, f=MB(34))

def sc_header(im, t, s0, s1):
    bid = BID["header"]
    dimbg(im, t, s0, s1)
    header_bar(im, "STEP 1", "READ THE SUMMARY")
    cos = [(UNION(BX(SM, "VALUE", exact=True), BX(SM, "Adjusted for its hours")), trig(bid, "value")),
           (UNION(BX(SM, "NTSB DAMAGE"), BX(SM, "Matched by serial")), trig(bid, "accident")),
           (UNION(BX(SM, "OWNERSHIP PERIOD"), BX(SM, "Registered owner")), trig(bid, "individual")),
           (UNION(BX(SM, "FINANCING", exact=True), BX(SM, "Not a title search")), trig(bid, "loan")),
           (UNION(BX(SM, "INVESTMENT GRADE"), BX(SM, "Solid (beta)")), trig(bid, "grade")),
           ((560, 538, 905, 559), trig(bid, "against"))]
    report_slide(im, t, SM, (90, 10, 1260, 640), cos, t0=s0, cy=520, maxh=800)

def sc_value(im, t, s0, s1):
    bid = BID["value"]
    dimbg(im, t, s0, s1, P1)
    header_bar(im, "STEP 2", "IS THE PRICE RIGHT?")
    V = "valuation"
    cos = [((30, 275, 1120, 740), trig(bid, "twenty-one")),
           (UNION(BX(V, "MOST LIKELY"), BX(V, "The value of")), trig(bid, "Most", 1)),
           (UNION(BX(V, "AGGRESSIVE"), BX(V, "2 of 21")), trig(bid, "opening")),
           (UNION(BX(V, "CONSERVATIVE"), BX(V, "8 of 21")), trig(bid, "most", 2))]
    report_slide(im, t, V, (25, 88, 1127, 752), cos, t0=s0, cy=500, maxh=760)
    d = ImageDraw.Draw(im, "RGBA")
    if t > trig(bid, "sixteen") - 0.2: chip_c(d, 895, "ASKING $389,000 · ABOUT $16,000 UNDER THE MOST LIKELY VALUE", f=MB(28))

def sc_adjust(im, t, s0, s1):
    bid = BID["adjust"]
    dimbg(im, t, s0, s1, P1)
    header_bar(im, "STEP 2", "IS THAT A BARGAIN? READ THE ADJUSTMENTS")
    V = "valuation"
    cos = [(UNION(BX(V, "VALUE ADJUSTMENTS"), BX(V, "Net: −$29,446")), trig(bid, "already")),
           (BX(V, "Comparables average"), trig(bid, "eleven")),
           (UNION(BX(V, "Engine time (1,890"), BX(V, "−$23,887")), trig(bid, "twenty-four")),
           (UNION(BX(V, "Airframe time (1,890"), BX(V, "−$5,559")), trig(bid, "six"))]
    report_slide(im, t, V, (25, 990, 1127, 1262), cos, t0=s0, cy=470, maxh=640)
    d = ImageDraw.Draw(im, "RGBA")
    if t > trig(bid, "seven") - 0.2: chip_c(d, 850, "ENGINE: 735 HOURS MORE THAN THE COMPARABLES' AVERAGE", fill=AMBER, f=MB(28))

def sc_engine(im, t, s0, s1):
    bid = BID["engine"]
    dimbg(im, t, s0, s1, P4)
    header_bar(im, "STEP 2", "HOW MUCH ENGINE IS LEFT?")
    cos = [((350, 41, 434, 62), trig(bid, "thousand")),
           (BX("cpm", "1,890 hr since new"), trig(bid, "eighteen")),
           ((30, 140, 545, 234), trig(bid, "four")),
           ((587, 140, 1104, 234), trig(bid, "dollar", 2))]
    report_slide(im, t, "cpm", (0, 0, 1152, 292), cos, t0=s0, cy=420, maxh=560)
    d = ImageDraw.Draw(im, "RGBA")
    if t > trig(bid, "hundred") - 0.2: chip_c(d, 790, "ABOUT 110 HOURS UNTIL THE ENGINE IS DUE FOR AN OVERHAUL", f=MB(30))
    if t > trig(bid, "counts"): chip_c(d, 870, "THE REPORT SETS MONEY ASIDE FOR THAT OVERHAUL IN EVERY MILE", fill=AMBER, f=MB(26))

def sc_hours(im, t, s0, s1):
    bid = BID["hours"]
    dimbg(im, t, s0, s1, P3)
    header_bar(im, "STEP 2", "WHAT DO G6s NEAR THEIR OVERHAUL ASK?")
    V = "valuation"
    tc = trig(bid, "checked")
    if t < tc - 0.3:
        cos = [(UNION(BX(V, "$375,000"), BX(V, "$395,000", 1), (40, 310, 620, 320)), trig(bid, "comparables") + 0.2)] + [(UNION(BX(V, v), (40, BX(V, v)[1], 900, BX(V, v)[3])), trig(bid, "answer") + 0.3 * i) for i, v in enumerate(["$458,900", "$484,900", "$499,000"])]
        report_slide(im, t, V, (25, 225, 1127, 745), cos, t0=s0, cy=520, maxh=790)
    else:
        d = ImageDraw.Draw(im, "RGBA"); panel(d, [100, 140, 1820, 930])
        d.text((W / 2, 185), "2018–2020 CIRRUS SR20 G6 · NEXTPLANE LISTING DATA SINCE APRIL 2026 · ASKING PRICES, NOT SALE PRICES", font=MB(22), fill=GREY, anchor="mm")
        A = [("2020", "2,375 h on its first engine", 375000), ("2019", "1,799 h on its first engine", 385000), ("2019", "1,890 h on its first engine", 389000),
             ("2018", "2,470 h on its first engine", 395000), ("2020", "1,705 h on its first engine", 399900), ("2018", "1,850 h on its first engine", 409000),
             ("2019", "1,775 h on its first engine", 415000)]
        B = [("2018", "125 h since overhaul", 458900), ("2019", "51 h since overhaul", 484900), ("2020", "0 h since overhaul", 499000)]
        X = lambda v: 700 + (v - 360000) / (510000 - 360000) * 900
        ts = trig(bid, "Seven"); tb = trig(bid, "freshly")
        y0 = 238
        if t > ts - 0.3: d.text((140, y0), "FOR SALE NOW · FIRST ENGINE PAST 1,700 HOURS", font=MB(22), fill=CYAN, anchor="lm")
        for i, (yr, h, v) in enumerate(A):
            p = ease((t - ts - i * 0.15) / 0.4)
            if p <= 0: continue
            yy = y0 + 40 + i * 50; hero = v == 389000; col = CYAN if hero else OFF
            d.text((140, yy), yr, font=MB(24), fill=(*col, int(255 * p)), anchor="lm"); d.text((230, yy), h, font=MR(22), fill=(*GREY, int(255 * p)), anchor="lm")
            d.rounded_rectangle([700, yy - 15, X(v), yy + 15], radius=6, fill=(*((37, 197, 203) if hero else (70, 92, 110)), int(255 * p)))
            d.text((X(v) + 14, yy), money(v) + ("  ← THIS AIRPLANE" if hero else ""), font=MB(24), fill=(*col, int(255 * p)), anchor="lm")
        y1 = y0 + 40 + len(A) * 50 + 20
        if t > tb - 0.3: d.text((140, y1), "ADS SEEN JULY–NOVEMBER · ENGINE FRESHLY OVERHAULED", font=MB(22), fill=AMBER, anchor="lm")
        for i, (yr, h, v) in enumerate(B):
            p = ease((t - tb - i * 0.15) / 0.4)
            if p <= 0: continue
            yy = y1 + 40 + i * 50
            d.text((140, yy), yr, font=MB(24), fill=(*OFF, int(255 * p)), anchor="lm"); d.text((230, yy), h, font=MR(22), fill=(*GREY, int(255 * p)), anchor="lm")
            d.rounded_rectangle([700, yy - 15, X(v), yy + 15], radius=6, fill=(*AMBER, int(200 * p)))
            d.text((X(v) + 14, yy), money(v), font=MB(24), fill=(*OFF, int(255 * p)), anchor="lm")
        tf = trig(bid, "fair")
        if t > trig(bid, "reflects") - 0.2: chip_c(d, 870, "THE ASK ALREADY REFLECTS THE ENGINE · FAIR, NOT A BARGAIN" if t > tf else "THE ASK ALREADY REFLECTS THE ENGINE", f=MB(28))

def sc_flight(im, t, s0, s1):
    bid = BID["flight"]
    dimbg(im, t, s0, s1, P4, dark=0.84)
    header_bar(im, "STEP 2", "HOW HAS IT BEEN USED?")
    tc = trig(bid, "calls")
    if t < tc - 0.3:
        cos = [((25, 94, 199, 183), trig(bid, "sixty-three")), ((210, 94, 383, 183), trig(bid, "nine", 1)),
               ((396, 94, 569, 183), trig(bid, "nineteen")), ((582, 94, 755, 183), trig(bid, "half", 1)), ((953, 94, 1126, 183), trig(bid, "half", 2))]
        report_slide(im, t, "flight", (0, 0, 1152, 200), cos, t0=s0, cy=330, maxh=330)
        tm = trig(bid, "nineteen")
        if t > tm - 0.3:
            report_slide(im, t, "flight", (590, 1252, 1132, 1560), [], t0=tm - 0.3, cy=720, maxh=380, maxw=760, cx=1340)
            report_slide(im, t, "flight", (20, 1020, 1132, 1205), [((585, 1036, 1127, 1115), trig(bid, "same"))], t0=tm - 0.3, cy=720, maxh=330, maxw=860, cx=520)
    else:
        cos = [((25, 1579, 567, 1776), trig(bid, "training")), ((42, 1885, 400, 1930), tc + 0.2)]
        report_slide(im, t, "flight", (0, 1570, 1152, 1960), cos, t0=tc - 0.3, cy=470, maxh=620)
        d = ImageDraw.Draw(im, "RGBA")
        if t > trig(bid, "Ask"): chip_c(d, 860, "ASK: RENTED OUT? USED FOR LESSONS?", f=MB(32))

def sc_period(im, t, s0, s1):
    bid = BID["period"]
    dimbg(im, t, s0, s1, P2, dark=0.85)
    header_bar(im, "STEP 2", "IS IT STILL FLYING?")
    cos = [((30, 757, 1122, 792), trig(bid, "forty-four")), ((30, 831, 1122, 866), trig(bid, "eighty"))]
    report_slide(im, t, "flight", (20, 720, 1132, 945), cos, t0=s0, cy=380, maxh=420)
    d = ImageDraw.Draw(im, "RGBA")
    if t > trig(bid, "date") - 0.6: chip_c(d, 680, "THE ENGINE HOURS IN THE AD MAY ALREADY BE OUT OF DATE", fill=AMBER, f=MB(28))
    if t > trig(bid, "eighty") + 0.4: chip_c(d, 760, "≈ 82 HOURS IN THE LAST 12 MONTHS → 110 HOURS LAST A LITTLE OVER A YEAR", f=MB(26))
    if t > trig(bid, "Ask"): chip_c(d, 860, "ASK FOR TODAY'S ENGINE HOURS", f=MB(34))

def sc_pricehist(im, t, s0, s1):
    bid = BID["pricehist"]
    dimbg(im, t, s0, s1, P1)
    header_bar(im, "STEP 2", "HAS THE SELLER MOVED?")
    cos = [((580, 95, 845, 175), trig(bid, "April")), ((32, 218, 845, 304), trig(bid, "warning"))]
    report_slide(im, t, "listhist", (0, 85, 850, 310), cos, t0=s0, cy=330, maxh=390, maxw=1500)
    d = ImageDraw.Draw(im, "RGBA")
    tj = trig(bid, "cut", 1)
    if t > tj - 0.3:
        panel(d, [160, 560, 1760, 840]); d.text((200, 600), "PRICE CHANGES ON THIS AD · NEXTPLANE LISTING HISTORY", font=MB(22), fill=GREY, anchor="lm")
        steps = [("APR 14", "LISTED", "$449,000", tj - 0.3, OFF), ("JUL 11", "CUT −$10,000", "$439,000", trig(bid, "July"), OFF), ("AUG 7", "CUT −$50,000", "$389,000", trig(bid, "August", 1), CYAN)]
        for i, (dt_, lab, val, ts, col) in enumerate(steps):
            p = ease((t - ts) / 0.4)
            if p <= 0: continue
            x = 360 + i * 560
            if i: d.line([x - 400, 720, x - 170, 720], fill=(*GREY, int(200 * p)), width=4); d.polygon([(x - 170, 708), (x - 150, 720), (x - 170, 732)], fill=(*GREY, int(200 * p)))
            d.text((x, 665), dt_, font=MB(26), fill=(*GREY, int(255 * p)), anchor="mm")
            d.text((x, 720), val, font=MB(48), fill=(*col, int(255 * p)), anchor="mm")
            d.text((x, 780), lab, font=MB(24), fill=(*(CYAN if "CUT" in lab else GREY), int(255 * p)), anchor="mm")
        if t > trig(bid, "since"): d.text((W / 2, 818), "−$60,000 (−13.4%) · NO CUT SINCE AUGUST 7", font=MB(22), fill=AMBER, anchor="mm")
    if t > trig(bid, "lower"): chip_c(d, 880, "NEGOTIATE FROM $389,000, NOT $449,000", fill=AMBER, f=MB(30))

def sc_cohort(im, t, s0, s1):
    bid = BID["cohort"]
    dimbg(im, t, s0, s1, P3, dark=0.86)
    header_bar(im, "STEP 2", "IS THAT NORMAL FOR A G6?")
    cos = [((32, 112, 281, 216), trig(bid, "Forty-one")), ((311, 112, 560, 216), trig(bid, "seventy-three")),
           ((591, 112, 840, 216), trig(bid, "six", 1)), ((870, 112, 1119, 216), trig(bid, "percent"))]
    report_slide(im, t, "tts", (0, 0, 1152, 262), cos, t0=s0, cy=350, maxh=440)
    d = ImageDraw.Draw(im, "RGBA")
    tw = trig(bid, "waited")
    if t > tw - 0.2:
        p = ease((t - tw + 0.2) / 0.5)
        panel(d, [360, 640, 1560, 850]); d.text((W / 2, 685), "THIS AIRPLANE", font=MB(24), fill=GREY, anchor="mm")
        d.text((W / 2, 750), "≈ 230 DAYS FOR SALE", font=MB(56), fill=(*CYAN, int(255 * p)), anchor="mm")
        if t > trig(bid, "longer"): d.text((W / 2, 815), "4TH-LONGEST OF THE 41 G6 SR20s FOR SALE", font=MR(24), fill=OFF, anchor="mm")
    chip_c(d, 905, "CIRRUS SR20 G6 ONLY · REPORT FIGURES + NEXTPLANE LISTING DATA", fill=(15, 42, 63), fg=OFF, f=MB(20))

def sc_owner(im, t, s0, s1):
    bid = BID["owner"]
    dimbg(im, t, s0, s1, P2)
    header_bar(im, "STEP 2", "WHO OWNS IT? IS THERE A LOAN?")
    cos = [(UNION(BX("reg", "OWNER TYPE"), BX("reg", "Individual")), trig(bid, "individual")),
           (UNION(BX("reg", "CERTIFICATE DATE"), BX("reg", "Dec 19, 2022", 1)), trig(bid, "December")),
           (UNION(BX("reg", "FINANCING & LIENS"), BX("reg", "0 agreements")), trig(bid, "loan", 2))]
    report_slide(im, t, "reg", (0, 0, 1152, 520), cos, t0=s0, cy=470, maxh=700)
    d = ImageDraw.Draw(im, "RGBA")
    if t > trig(bid, "dealer") - 0.2: chip_c(d, 870, "OWNER: AN INDIVIDUAL · SELLER: A DEALER", fill=AMBER, f=MB(28))
    if t > trig(bid, "title", 2): chip_c(d, 940, "TITLE SEARCH + ESCROW", f=MB(28))

def sc_seller(im, t, s0, s1):
    bid = BID["seller"]
    dimbg(im, t, s0, s1, P3)
    header_bar(im, "STEP 2", "WHO ARE YOU DEALING WITH?")
    tb = trig(bid, "Before")
    if t < tb - 0.3:
        # the 'seller' element screenshot is offset +127 CSS px in x against its DOM boxes (measured); boxes below are image-space
        cos = [((523, 1220, 883, 1262), trig(bid, "usually")), ((152, 1220, 512, 1262), trig(bid, "line")), ((894, 1220, 1150, 1262), trig(bid, "fifty-eight"))]
        report_slide(im, t, "seller", (140, 1184, 1152, 1274), cos, t0=s0, cy=380, maxh=330, maxw=1740)
        d = ImageDraw.Draw(im, "RGBA")
        if t > trig(bid, "line") - 0.1: chip_c(d, 640, "PRICED IN LINE WITH THIS DEALER'S USUAL (ABOUT 3% UNDER THE MARKET)", f=MB(26))
        if t > trig(bid, "fifty-eight"): chip_c(d, 720, "FOR SALE ≈ 230 DAYS · THEIR TYPICAL SALE 58 DAYS", fill=AMBER, f=MB(30))
    else:
        cos = [(BX("before", "This unit has sat", x1=355), trig(bid, "sat"))]
        report_slide(im, t, "before", (18, 92, 650, 168), cos, t0=tb - 0.3, cy=500, maxh=420, maxw=1700)

def sc_safety(im, t, s0, s1):
    bid = BID["safety"]
    dimbg(im, t, s0, s1, P2)
    header_bar(im, "STEP 2", "WHAT SHOULD THE LOGBOOKS SHOW?")
    tp = trig(bid, "parachute")
    tn = trig(bid, "service")
    if t < tp - 0.3:
        cos = [((22, 780, 1128, 850), trig(bid, "mandatory")), ((26, 830, 150, 852), trig(bid, "repeat"))]
        report_slide(im, t, "ads", (0, 705, 1152, 1035), cos, t0=s0, cy=500, maxh=700)
    elif t < tn - 0.3:
        cos = [(UNION(BX(SM, "CRITICAL ITEMS"), BX(SM, "1 applicable FAA AD")), tp + 0.3)]
        report_slide(im, t, SM, (380, 360, 670, 492), cos, t0=tp - 0.3, cy=420, maxh=420, maxw=1000)
        d = ImageDraw.Draw(im, "RGBA")
        if t > trig(bid, "fifteen") - 0.2:
            chip_c(d, 720, "PARACHUTE REPACK · ABOUT $15,000 · EVERY 10 YEARS", f=MB(30))
    else:
        k = BX("sdr", "No Service Difficulty")
        report_slide(im, t, "sdr", (0, 515, 1152, 585), [(k, tn + 0.2)], t0=tn - 0.3, cy=540, maxh=220, maxw=1500)

def sc_opcost(im, t, s0, s1):
    bid = BID["opcost"]
    dimbg(im, t, s0, s1, P3)
    header_bar(im, "STEP 2", "WHAT WILL IT COST TO KEEP?")
    cos = [(UNION(BX("opcost", "Total Annual Cost"), BX("opcost", "$30,392")), trig(bid, "thirty")),
           (UNION(BX("opcost", "Cost per Flight Hour"), BX("opcost", "$253/hr")), trig(bid, "fifty-three")),
           (UNION(BX("opcost", "Engine Overhaul Accrual"), BX("opcost", "$2,709")), trig(bid, "overhaul"))]
    report_slide(im, t, "opcost", (0, 0, 1152, 525), cos, t0=s0, cy=470, maxh=720)
    d = ImageDraw.Draw(im, "RGBA")
    if t > trig(bid, "sooner") - 0.2: chip_c(d, 900, "A NORMAL YEAR · THIS ENGINE HAS ABOUT 110 HOURS LEFT", fill=AMBER, f=MB(28))

def sc_offer(im, t, s0, s1):
    bid = BID["offer"]
    dimbg(im, t, s0, s1, P1, dark=0.88)
    header_bar(im, "STEP 3", "WHAT TO OFFER")
    d = ImageDraw.Draw(im, "RGBA"); panel(d, [90, 140, 1830, 920])
    d.text((140, 185), "FROM THE NEXTPLANE REPORT ON N427LJ · NOT ADVICE", font=MB(22), fill=GREY, anchor="lm")
    X = lambda v: 200 + (v - 360000) / (440000 - 360000) * 1520
    d.line([200, 520, 1720, 520], fill=(90, 110, 128), width=4)
    for v in range(360000, 440001, 10000):
        d.line([X(v), 505, X(v), 535], fill=(90, 110, 128), width=3); d.text((X(v), 565), "${}K".format(v // 1000), font=MR(22), fill=GREY, anchor="mm")
    tb = trig(bid, "between")
    if t > tb - 0.2:
        p = ease((t - tb + 0.2) / 0.5)
        d.rounded_rectangle([X(375000), 590, X(415000), 620], radius=8, fill=(70, 92, 110, int(230 * p)))
        d.text(((X(375000) + X(415000)) / 2, 605), "G6s WITH 1,700+ ENGINE HOURS ASK $375K–$415K", font=MB(18), fill=(*OFF, int(255 * p)), anchor="mm")
    marks = [(404719, "MOST LIKELY VALUE", "$404,719", trig(bid, "likely"), CYAN, 300),
             (389000, "ASKING", "$389,000", trig(bid, "ask", 1), WHITE, 400),
             (386000, "LOW OPENING OFFER", "$386,000", trig(bid, "low"), CYAN, 300)]
    for v, lab, val, ts, col, yy in marks:
        p = ease((t - ts) / 0.5)
        if p <= 0: continue
        if lab.startswith("LOW"): xx = X(v) - 150
        elif lab == "ASKING": xx = X(v) + 40
        else: xx = X(v)
        d.line([X(v), yy + 60, X(v), 520], fill=(*col, int(200 * p)), width=3)
        d.ellipse([X(v) - 12, 508, X(v) + 12, 532], fill=(*col, int(255 * p)))
        d.text((xx, yy), lab, font=MB(20), fill=(*col, int(255 * p)), anchor="mm"); d.text((xx, yy + 32), val, font=MB(28), fill=(*col, int(255 * p)), anchor="mm")
    tw = trig(bid, "waited")
    if t > tw: d.text((W / 2, 670), "FOR SALE ≈ 230 DAYS · DEALER'S TYPICAL SALE 58 DAYS · NO CUT SINCE AUGUST 7", font=MB(26), fill=OFF, anchor="mm")
    to = trig(bid, "near")
    if t > to - 0.2:
        p = ease((t - to + 0.2) / 0.5)
        d.rounded_rectangle([300, 715, 1620, 815], radius=16, fill=(*CYAN, int(255 * p)))
        d.text((W / 2, 765), "OPENING NEAR $386,000 · THE REPORT'S OWN LOW OPENING OFFER", font=MB(32), fill=(*NAVY, int(255 * p)), anchor="mm")
    tm = trig(bid, "subject")
    if t > tm: d.text((W / 2, 870), "SUBJECT TO: TODAY'S ENGINE HOURS · ENGINE CHECK AT PRE-BUY · CLEAN TITLE", font=MB(24), fill=CYAN, anchor="mm")

def sc_verdict(im, t, s0, s1):
    bid = BID["verdict"]
    im.paste(kb(photo_bg(P1, dark=0.62, focus=(0.5, 0.5)), (t - s0) / (s1 - s0), 1.0, 1.06))
    rep_label(im, REP); header_bar(im, "VERDICT", "WHO IS IT RIGHT FOR?")
    d = ImageDraw.Draw(im, "RGBA")
    tb = trig(bid, "buyer")
    if t > tb - 0.2:
        panel(d, [110, 190, 940, 560], a=215); d.text((150, 245), "RIGHT FOR", font=MB(28), fill=CYAN, anchor="lm")
        bullet(d, 150, 325, "You want a G6 with Perspective+ and A/C", BS(38))
        if t > trig(bid, "plans"): bullet(d, 150, 405, "You plan to overhaul the engine soon", BS(38))
    if t > trig(bid, "not", 1):
        panel(d, [980, 190, 1810, 560], a=215); d.text((1020, 245), "NOT RIGHT IF", font=MB(28), fill=RED, anchor="lm")
        bullet(d, 1020, 325, "You want years of flying", BS(40), mark="no")
        d.text((1066, 380), "before a major engine bill", font=BS(40), fill=WHITE, anchor="lm")
    tp = trig(bid, "pay", 1)
    if t > tp: big_line(d, 650, "A FAIR PRICE FOR A TIRED ENGINE, NOT A BARGAIN", BB(60), OFF, (t - tp) / 0.4)
    tq = trig(bid, "Check")
    if t > tq: big_line(d, 745, "TODAY'S HOURS  ·  HOW IT WAS USED  ·  WHICH PRICE", BB(46), CYAN, (t - tq) / 0.4)

def sc_end(im, t, s0, s1):
    p = Image.new("RGB", (1080, 1920), NAVY)
    EC.draw_endcard(p, t - s0, FD, f"{ROOT}/assets/logo.png")
    p = p.crop((0, 380, 1080, 1480)).resize((1000, 1019), Image.LANCZOS)
    im.paste(NAVY, (0, 0, W, H)); im.paste(p, ((W - 1000) // 2, 0))
    d = ImageDraw.Draw(im, "RGBA"); a = ease((t - s0 - 2.6) / 0.5)
    if a > 0:
        d.text((W / 2, 1035), "KNOW WHAT TO OFFER BEFORE YOU CALL THE SELLER  ·  $29 PER AIRPLANE", font=MB(28), fill=(*CYAN, int(255 * a)), anchor="mm")

SCENE_FN = {k[3:]: v for k, v in list(globals().items()) if k.startswith("sc_")}
SC = [list(s) for s in SCENES]
for i in range(1, len(SC)): SC[i][2] = SC[i - 1][3]
SC[-1][3] = TOTAL + 1

def frame(t):
    im = Image.new("RGB", (W, H), NAVY)
    for bid, scene, s0, s1 in SC:
        if s0 <= t < s1:
            SCENE_FN[scene](im, t, s0, s1)
            if t - s0 < 0.25 and bid != BID["title"]:
                a = 1 - (t - s0) / 0.25
                im = Image.blend(im, Image.new("RGB", (W, H), NAVY), a * 0.6)
            break
    caption(im, t)
    return im

if __name__ == "__main__":
    if sys.argv[1] == "still":
        os.makedirs(f"{ROOT}/stills", exist_ok=True)
        for ts in sys.argv[2:]:
            frame(float(ts)).save(f"{ROOT}/stills/still_{float(ts):07.2f}.png")
    elif sys.argv[1] == "words":
        for s, e, w, b in WORDS:
            if b == sys.argv[2]: print(round(s, 2), w)
    elif sys.argv[1] == "seg":
        i, n = int(sys.argv[2]), int(sys.argv[3])
        os.makedirs(f"{ROOT}/segs", exist_ok=True)
        NF = int(math.ceil(TOTAL * FPS)); a, b = NF * i // n, NF * (i + 1) // n
        out = f"{ROOT}/segs/seg_{i:02d}.mp4"
        pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                               "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", out + ".part.mp4"], stdin=subprocess.PIPE)
        for f in range(a, b):
            pr.stdin.write(frame(f / FPS).tobytes())
        pr.stdin.close(); pr.wait(); os.replace(out + ".part.mp4", out); print("seg", i, "frames", a, b, "done")
