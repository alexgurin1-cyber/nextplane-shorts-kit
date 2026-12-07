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
SM = "summary"; V = "valuation"
NAMES = ("JENKINS BLAKE T", "SHARP PAUL A II", "D & D AVIATION", "SOUTHERN SKY", "DYSTER", "YEAGER", "BOBERTZ")
def name_boxes(key, w=330):
    out = []
    for t in NAMES:
        n = 1
        while True:
            try: b = BX(key, t, n, pad=3); out.append((b[0], b[1], min(b[2], b[0] + w), b[3])); n += 1
            except KeyError: break
    return out
# Masking (Alex): owner names (people and LLCs), seller and dealer names, phone numbers, data-source labels and fine print.
RELABEL = {SM: [(BX(SM, "NTSB DAMAGE"), "ACCIDENT RECORD"), (BX(SM, "SERVICE REPORTS"), "MODEL-WIDE SERVICE PROBLEMS"), ((342, 521, 437, 537), "No accident record")],
           V: [(BX(V, "30 aircraft, 5 confirmed"), "30 aircraft")]}
EXTRA_BLUR = {SM: BXS(SM, "Previous: SHARP", "JENKINS BLAKE T", "Federal accident database", "Matched by serial number", "FAA document index", "Deregistration file", "Records searched"),
              V: BXS(V, "15 more for sale and 5"),
              "listhist": [(22, 462, 310, 485), (98, 535, 250, 556), (98, 568, 250, 589)] + BXS("listhist", "An ad that disappears"),
              "before": [(300, 58, 420, 80), (10, 220, 90, 242)],
              "reg": name_boxes("reg") + BXS("reg", "Built from FAA", "No security conveyance indexed in", "Derived from the FAA"),
              "ads": [(250, 270, 440, 318)],
              "opcost": BXS("opcost", "Region:"),
              "sellertop": [(110, 112, 580, 176)] + [(675, 225, 850, 290)],
              "sellerusual": []}

def rep_label(im, txt):
    d = ImageDraw.Draw(im, "RGBA"); d.text((70, 925), txt, font=MR(18), fill=(200, 210, 218, 190), anchor="lm")
def big_line(d, y, txt, f=None, fill=OFF, p=1.0):
    f = f or BB(62); d.text((W / 2, y), txt, font=f, fill=(*fill, int(255 * min(max(p, 0), 1))), anchor="mm")
def chip_c(d, y, txt, f=None, fill=CYAN, fg=NAVY):
    f = f or MB(26); tw = d.textlength(txt, font=f); chip(d, W / 2 - tw / 2 - 18, y, txt, fill=fill, fg=fg, f=f)
RED = (230, 120, 110); AMBER = (240, 170, 80)
REP = "REPRESENTATIVE PHOTO · MOONEY M20J · NOT THE AIRCRAFT FOR SALE"
P1, P2, P3, P4 = "m20j-2.jpg", "m20j-1.jpg", "m20j-6.jpg", "m20j-9.jpg"
def dimbg(im, t, s0, s1, ph=P3, blur=14, dark=0.84):
    im.paste(kb(photo_bg(ph, blur=blur, dark=dark), (t - s0) / max(s1 - s0, 1)))

def sc_title(im, t, s0, s1):
    bid = BID["title"]
    tt = trig(bid, "This", 2)
    if t < tt - 0.2:
        dimbg(im, t, s0, s1, P1, blur=8, dark=0.8)
        report_slide(im, t, SM, (90, 70, 960, 185), [(UNION(BX(SM, "ASKING PRICE"), BX(SM, "$26,400 above"))
                                                       , s0 + 0.6), (UNION(BX(SM, "VALUE", exact=True), BX(SM, "Adjusted for hours")), trig(bid, "values"))],
                     t0=s0, cy=290, maxh=300, maxw=1300)
        d = ImageDraw.Draw(im, "RGBA")
        tq = trig(bid, "right")
        if t > tq - 0.1: big_line(d, 620, "IS THAT THE RIGHT PRICE?", BB(110), CYAN, (t - tq + 0.1) / 0.4)
        if t > trig(bid, "values") - 0.2: chip_c(d, 740, "NEXTPLANE VALUE: $143,500 · THE ASK IS $26,400 HIGHER", f=MB(32))
    else:
        im.paste(kb(photo_bg(P1, dark=0.35, focus=(0.5, 0.5)), (t - s0) / (s1 - s0), 1.0, 1.08))
        d = ImageDraw.Draw(im, "RGBA"); d.rectangle([0, 0, W, H], fill=(8, 16, 26, 120))
        p = ease((t - tt) / 0.8)
        d.text((W / 2, 380), "HOW TO BUY A", font=BB(90), fill=(*OFF, int(255 * p)), anchor="mm")
        d.text((W / 2, 505), "MOONEY M20J", font=BB(170), fill=(*CYAN, int(255 * p)), anchor="mm")
        d.text((W / 2, 645), "ONE REAL AIRPLANE FOR SALE · ONE REAL REPORT · WHAT TO OFFER", font=MB(30), fill=(*OFF, int(220 * p)), anchor="mm")
        rep_label(im, REP)

# ---------- product demo: the lookup ----------
LK = f"{ROOT}/lookup"
LBLUR = {"home": [(1200, 762, 1390, 790)],
         "report": [(1474, 641, 1580, 668), (1127, 662, 1340, 689), (1127, 432, 1315, 480), (1127, 779, 1275, 824), (418, 1019, 1650, 1045)]}
LRELAB = {"report": [((1128, 364, 1300, 385), "ACCIDENT RECORD"), ((1476, 721, 1700, 742), "MODEL-WIDE SERVICE PROBLEMS")]}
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
        k = min(4, int((t - tty) / 0.35)); name, kind = (f"l1_type_{k}.png" if t - tty < 2.0 else "l2_typed.png"), "home"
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
    dimbg(im, t, s0, s1, P3)
    header_bar(im, "FIRST", "WHICH MOONEY IS THIS?")
    d = ImageDraw.Draw(im, "RGBA")
    p = ease((t - s0 - 0.3) / 0.5)
    panel(d, [110, 160, 1810, 300])
    d.text((960, 205), "MOONEY M20J  =  THE MOONEY 201", font=BB(64), fill=(*CYAN, int(255 * p)), anchor="mm")
    if t > trig(bid, "built") - 0.2: d.text((960, 265), "BUILT 1977 INTO THE LATE 1990s", font=MB(28), fill=(*OFF, int(255 * p)), anchor="mm")
    te0 = trig(bid, "two", 1)
    if t > te0 - 0.3:
        cos = [(BX("specs", "Lycoming IO-360"), trig(bid, "horsepower")), (UNION(BX("specs", "CRUISE"), BX("specs", "165 KTAS")), trig(bid, "cruises"))]
        report_slide(im, t, "specs", (0, 0, 568, 190), cos, t0=te0 - 0.3, cy=540, maxh=330, maxw=1100)
    te = trig(bid, "compares")
    if t > te - 0.2:
        panel(d := ImageDraw.Draw(im, "RGBA"), [380, 760, 1540, 910]); d.text((960, 805), "EVERY MARKET NUMBER IN THIS EPISODE", font=MB(26), fill=GREY, anchor="mm")
        d.text((960, 865), "MOONEY M20J 201 ONLY · BUILT UP TO 1981", font=BB(56), fill=CYAN, anchor="mm")

def sc_pick(im, t, s0, s1):
    bid = BID["pick"]
    im.paste(kb(photo_bg(P3, dark=0.45), (t - s0) / (s1 - s0), 1.0, 1.08))
    d = ImageDraw.Draw(im, "RGBA"); rep_label(im, REP)
    te = trig(bid, "engine")
    d.rectangle([0, 0, W, H], fill=(8, 16, 26, 120))
    if t < te - 0.3:
        p = (t - s0 - 0.3) / 1.2
        d.text((W / 2, 380), count(169900, p), font=MB(150), fill=WHITE, anchor="mm")
        d.text((W / 2, 500), "N33YZ · 1978 MOONEY M20J 201 · OFFERED BY A DEALER · LAKELAND, FLORIDA", font=MB(28), fill=CYAN, anchor="mm")
        if t > trig(bid, "glass"): chip_c(d, 590, "RETROFIT GLASS PANEL · MODERN GPS NAVIGATOR · AUTOPILOT", f=MB(28))
    else:
        p = ease((t - te + 0.3) / 0.6)
        panel(d, [410, 180, 1510, 560]); d.text((W / 2, 250), "ENGINE HOURS SINCE LAST OVERHAUL (PER THE AD)", font=MB(28), fill=GREY, anchor="mm")
        d.text((W / 2, 375), "883", font=MB(170), fill=(*CYAN, int(255 * p)), anchor="mm"); d.text((W / 2, 495), "RECOMMENDED OVERHAUL AT 2,000 HOURS", font=MB(28), fill=GREY, anchor="mm")
        if t > trig(bid, "turn") - 0.2: chip_c(d, 640, "THE AD: \"TURN KEY\" · \"EXCEPTIONAL MAINTENANCE HISTORY\"", fill=(15, 42, 63), fg=OFF, f=MB(30))
        if t > trig(bid, "really") - 0.3: chip_c(d, 730, "SO WHAT IS IT REALLY WORTH?", fill=AMBER, f=MB(36))

def sc_header(im, t, s0, s1):
    bid = BID["header"]
    dimbg(im, t, s0, s1)
    header_bar(im, "STEP 1", "READ THE SUMMARY")
    cos = [(UNION(BX(SM, "ASKING PRICE"), BX(SM, "$26,400 above")), trig(bid, "asking")),
           (UNION(BX(SM, "VALUE", exact=True), BX(SM, "Adjusted for hours")), trig(bid, "value")),
           (UNION(BX(SM, "NTSB DAMAGE"), BX(SM, "Matched by serial")), trig(bid, "accident")),
           (UNION(BX(SM, "OWNERSHIP TYPE"), BX(SM, "Registered owner")), trig(bid, "individual")),
           (UNION(BX(SM, "FINANCING"), BX(SM, "Not a title search")), trig(bid, "loan")),
           (UNION(BX(SM, "INVESTMENT GRADE"), BX(SM, "Solid (beta)")), trig(bid, "grade")),
           ((553, 519, 990, 539), trig(bid, "against"))]
    report_slide(im, t, SM, (90, 70, 1260, 620), cos, t0=s0, cy=520, maxh=800)

def sc_value(im, t, s0, s1):
    bid = BID["value"]
    dimbg(im, t, s0, s1, P1)
    header_bar(im, "STEP 2", "IS THE PRICE RIGHT?")
    cos = [((60, 200, 430, 285), trig(bid, "Most")),
           ((58, 356, 262, 382), trig(bid, "low")),
           ((270, 356, 545, 382), trig(bid, "most", 2)),
           ((185, 312, 330, 335), trig(bid, "twenty-six"))]
    report_slide(im, t, V, (25, 98, 1127, 500), cos, t0=s0, cy=470, maxh=620)
    d = ImageDraw.Draw(im, "RGBA")
    if t > trig(bid, "fifty-five") - 0.2: chip_c(d, 820, "BUILT FROM 55 SIMILAR M20J 201s · SOLD AND FOR SALE", fill=(15, 42, 63), fg=OFF, f=MB(26))
    if t > trig(bid, "twenty-six") - 0.2: chip_c(d, 900, "ASKING $169,900 · ABOUT $26,400 ABOVE THE VALUE", fill=AMBER, f=MB(30))

def sc_lineby(im, t, s0, s1):
    bid = BID["lineby"]
    dimbg(im, t, s0, s1, P2)
    header_bar(im, "STEP 2", "WHY THAT NUMBER? THE LINE BY LINE")
    row = lambda y0, y1: (50, y0, 1100, y1)
    cos = [(row(2552, 2600), trig(bid, "typical")),
           (row(2752, 2800), trig(bid, "glass")),
           (row(2820, 2868), trig(bid, "autopilot")),
           (row(2888, 2935), trig(bid, "damage")),
           (UNION(row(2620, 2668), row(2688, 2735)), trig(bid, "engine")),
           (row(3025, 3075), trig(bid, "barely") + 0.3)]
    report_slide(im, t, V, (25, 2445, 1127, 3085), cos, t0=s0, cy=520, maxh=800)

def sc_damage(im, t, s0, s1):
    bid = BID["damage"]
    dimbg(im, t, s0, s1, P3, dark=0.86)
    header_bar(im, "STEP 2", "WHAT DAMAGE?")
    d = ImageDraw.Draw(im, "RGBA")
    ta = trig(bid, "accident")
    tq = trig(bid, "questions")
    if t < ta - 0.3:
        p = ease((t - s0 - 0.2) / 0.5)
        panel(d, [160, 170, 1760, 640]); d.text((210, 220), "THE AD'S DAMAGE NOTES (NOT A NEXTPLANE FINDING)", font=MB(24), fill=GREY, anchor="lm")
        d.text((210, 300), "DAMAGE HISTORY: YES", font=BB(64), fill=(*AMBER, int(255 * p)), anchor="lm")
        if t > trig(bid, "wingtip") - 0.2: bullet(d, 220, 400, "2002 · left wingtip outer rib replaced (hangar rash)", BS(42), mark="dash")
        if t > trig(bid, "flap") - 0.2: bullet(d, 220, 470, "2011 · left flap replaced with new (hangar rash)", BS(42), mark="dash")
        if t > trig(bid, "major") - 0.2: bullet(d, 220, 560, "\"NO MAJOR DAMAGE HISTORY\"", BS(42), mark="dash")
    elif t < tq - 0.3:
        report_slide(im, t, SM, (96, 75, 1250, 182), [(UNION(BX(SM, "NTSB DAMAGE"), BX(SM, "Matched by serial")), ta + 0.2)], t0=ta - 0.3, cy=400, maxh=320, maxw=1600)
        chip_c(ImageDraw.Draw(im, "RGBA"), 700, "ACCIDENT RECORD: NONE FOR THIS AIRPLANE", f=MB(32))
    else:
        cos = [((22, 108, 520, 152), trig(bid, "repair"))]
        report_slide(im, t, "askseller", (0, 15, 543, 220), cos, t0=tq - 0.3, cy=500, maxh=640, maxw=1300)

def sc_comps(im, t, s0, s1):
    bid = BID["comps"]
    dimbg(im, t, s0, s1, P4, dark=0.86)
    header_bar(im, "STEP 2", "WHERE DOES THIS PRICE SIT?")
    tw = trig(bid, "checked")
    if t < tw - 0.3:
        cos = [((362, 1860, 610, 1905), trig(bid, "sold", 1)), ((362, 2138, 610, 2172), trig(bid, "five")),
               ((362, 2240, 610, 2278), trig(bid, "thirty-six")), ((852, 2138, 1100, 2172), trig(bid, "eighteen"))]
        report_slide(im, t, V, (25, 1765, 1127, 2290), cos, t0=s0, cy=520, maxh=790)
    else:
        d = ImageDraw.Draw(im, "RGBA"); panel(d, [100, 140, 1820, 930])
        d.text((W / 2, 185), "MOONEY M20J 201, 1977–1981 · FOR SALE NOW · NEXTPLANE LISTING DATA · ASKING PRICES", font=MB(22), fill=GREY, anchor="mm")
        A = [79000, 79900, 110000, 110000, 113400, 115000, 115000, 119000, 125000, 129000, 129500, 129500, 129900, 139000, 139900, 144000, 149000, 149000, 149900, 157000, 169900, 170000, 199995, 219000]
        X = lambda v: 200 + (v - 60000) / (230000 - 60000) * 1520
        d.line([200, 640, 1720, 640], fill=(90, 110, 128), width=4)
        for v in range(60000, 230001, 20000):
            d.line([X(v), 628, X(v), 652], fill=(90, 110, 128), width=3); d.text((X(v), 680), "${}K".format(v // 1000), font=MR(22), fill=GREY, anchor="mm")
        for i, v in enumerate(A):
            p = ease((t - tw - i * 0.06) / 0.3)
            if p <= 0: continue
            hero = v == 169900; above = v > 169900
            hgt = 300 if hero else 200
            col = CYAN if hero else (AMBER if above else (70, 92, 110))
            d.rounded_rectangle([X(v) - 9, 640 - hgt * p, X(v) + 9, 640], radius=4, fill=(*col, 255))
        if t > trig(bid, "only") - 0.2:
            d.text((X(169900), 640 - 300 - 30), "THIS AIRPLANE $169,900", font=MB(24), fill=CYAN, anchor="mm")
            d.text((1560, 405), "3 ASK MORE", font=MB(26), fill=AMBER, anchor="mm")
        if t > trig(bid, "typical", 2) - 0.2:
            d.line([X(129700), 315, X(129700), 640], fill=(*OFF, 200), width=3)
            d.text((X(129700), 245 + 50), "TYPICAL ASK ≈ $129,700", font=MB(24), fill=OFF, anchor="mm")
        chip_c(d, 760, "24 FOR SALE · ONLY 3 ASK MORE THAN THIS ONE", f=MB(30))

def sc_cohort(im, t, s0, s1):
    bid = BID["cohort"]
    dimbg(im, t, s0, s1, P3, dark=0.86)
    header_bar(im, "STEP 2", "IS THAT NORMAL FOR AN M20J?")
    cos = [((25, 598, 567, 700), trig(bid, "thirty", 1)), ((45, 755, 140, 808), trig(bid, "thirty-nine", 1)),
           ((212, 755, 330, 808), trig(bid, "one", 1)), ((380, 755, 470, 808), trig(bid, "five"))]
    report_slide(im, t, V, (25, 525, 1127, 870), cos, t0=s0, cy=360, maxh=480)
    d = ImageDraw.Draw(im, "RGBA")
    tw = trig(bid, "hundred")
    if t > tw - 0.3:
        report_slide(im, t, V, (25, 3150, 1127, 3300), [((30, 3225, 1110, 3265), trig(bid, "four"))], t0=tw - 0.3, cy=760, maxh=200, maxw=1500)
    chip_c(d, 905, "MOONEY M20J 201 BUILT UP TO 1981 ONLY · REPORT FIGURES", fill=(15, 42, 63), fg=OFF, f=MB(20))

def sc_pricehist(im, t, s0, s1):
    bid = BID["pricehist"]
    dimbg(im, t, s0, s1, P1)
    header_bar(im, "STEP 2", "HAS THE SELLER MOVED?")
    tf = trig(bid, "five")
    if t < tf - 0.3:
        cos = [((580, 95, 845, 175), trig(bid, "July", 1)), ((855, 95, 1125, 175), trig(bid, "cut")), ((30, 230, 1120, 430), trig(bid, "since"))]
        report_slide(im, t, "listhist", (0, 85, 1152, 600), cos, t0=s0, cy=520, maxh=780)
    else:
        d = ImageDraw.Draw(im, "RGBA")
        panel(d, [160, 200, 1760, 760]); d.text((200, 245), "THIS AD'S PRICE · NEXTPLANE LISTING DATA", font=MB(22), fill=GREY, anchor="lm")
        steps = [("JUL 2", "FIRST SEEN", "$179,000", OFF), ("JUL 25", "CUT −$9,100", "$169,900", CYAN), ("JUL 29", "SHOWN 5 DAYS", "$159,900", AMBER), ("AUG 3", "BACK UP", "$169,900", OFF)]
        for i, (dt_, lab, val, col) in enumerate(steps):
            p = ease((t - tf - 0.6 * i) / 0.4) if i >= 2 else 1
            if p <= 0: continue
            x = 330 + i * 420
            d.text((x, 360), dt_, font=MB(26), fill=(*GREY, int(255 * p)), anchor="mm")
            d.text((x, 430), val, font=MB(48), fill=(*col, int(255 * p)), anchor="mm")
            d.text((x, 495), lab, font=MB(24), fill=(*col, int(255 * p)), anchor="mm")
        if t > trig(bid, "noise") - 0.2: d.text((W / 2, 610), "THE REPORT IGNORES MOVES REVERSED WITHIN 7 DAYS", font=MB(26), fill=OFF, anchor="mm")
        if t > trig(bid, "asking") - 0.2: chip_c(d, 820, "ASK THE SELLER ABOUT THE $159,900 PRICE", fill=AMBER, f=MB(32))

def sc_flight(im, t, s0, s1):
    bid = BID["flight"]
    dimbg(im, t, s0, s1, P4, dark=0.84)
    header_bar(im, "STEP 2", "HOW HAS IT BEEN USED?")
    tc = trig(bid, "calls")
    if t < tc - 0.3:
        cos = [((25, 94, 199, 183), trig(bid, "seventy-three")), ((210, 94, 383, 183), trig(bid, "sixty-nine")),
               ((396, 94, 569, 183), trig(bid, "three", 2))]
        report_slide(im, t, "flight", (0, 0, 1152, 200), cos, t0=s0, cy=330, maxh=330)
        tm = trig(bid, "cross-country")
        if t > tm - 0.3:
            report_slide(im, t, "fl_how", (0, 70, 1152, 290), [((25, 85, 564, 140), tm + 0.1), ((588, 85, 1127, 290), tm + 0.4)], t0=tm - 0.3, cy=730, maxh=380, maxw=1500)
    else:
        tl = trig(bid, "last")
        if t < tl - 0.3:
            report_slide(im, t, "fl_how", (0, 70, 1152, 290), [((25, 220, 564, 275), tc + 0.2)], t0=tc - 0.3, cy=470, maxh=520, maxw=1700)
        else:
            cos = [((30, 757, 1122, 792), tl + 0.3), ((30, 831, 1122, 866), tl + 0.9)]
            report_slide(im, t, "flight", (20, 720, 1132, 945), cos, t0=tl - 0.3, cy=420, maxh=480)
            d = ImageDraw.Draw(im, "RGBA")
            if t > trig(bid, "Ask"): chip_c(d, 820, "ASK: HOW OFTEN WAS THE ENGINE RUN WHILE IT SAT?", f=MB(32))

def sc_owner(im, t, s0, s1):
    bid = BID["owner"]
    dimbg(im, t, s0, s1, P2)
    header_bar(im, "STEP 2", "WHO OWNS IT?")
    tb = trig(bid, "Before")
    if t < tb - 0.3:
        cos = [((22, 160, 232, 225), trig(bid, "Seven")),
               ((30, 365, 1135, 460), trig(bid, "December")),
               ((30, 475, 1135, 570), trig(bid, "seven", 2))]
        report_slide(im, t, "reg", (0, 80, 1152, 580), cos, t0=s0, cy=480, maxh=700)
        d = ImageDraw.Draw(im, "RGBA")
        if t > trig(bid, "twice") - 0.2: chip_c(d, 880, "CHANGED HANDS TWICE SINCE MAY 2025 · EACH HELD UNDER A YEAR", fill=AMBER, f=MB(28))
    else:
        tl = trig(bid, "loan")
        if t < tl - 0.3:
            report_slide(im, t, "before", (0, 0, 680, 90), [((18, 32, 425, 60), trig(bid, "ask") )], t0=tb - 0.3, cy=480, maxh=420, maxw=1700)
        else:
            report_slide(im, t, "reg", (25, 1140, 385, 1255), [((32, 1146, 380, 1256), tl + 0.2)], t0=tl - 0.3, cy=480, maxh=420, maxw=1300)
            chip_c(ImageDraw.Draw(im, "RGBA"), 800, "NOT A TITLE SEARCH · USE A TITLE SEARCH AND ESCROW", f=MB(28))

def sc_seller(im, t, s0, s1):
    bid = BID["seller"]
    dimbg(im, t, s0, s1, P3)
    header_bar(im, "STEP 2", "WHO ARE YOU DEALING WITH?")
    tb = trig(bid, "Before")
    if t < tb - 0.3:
        report_slide(im, t, "sellertop", (860, 218, 1235, 295), [((864, 224, 1040, 290), trig(bid, "fourteen"))], t0=s0, cy=290, maxh=260, maxw=1100)
        tt = trig(bid, "eighteen")
        if t > tt - 0.3:
            cos = [((376, 66, 738, 120), tt + 0.1), ((746, 66, 1108, 120), trig(bid, "points")), ((1118, 66, 1480, 120), trig(bid, "forty-seven"))]
            report_slide(im, t, "sellerusual", (373, 64, 1486, 122), cos, t0=tt - 0.3, cy=600, maxh=300, maxw=1780)
        d = ImageDraw.Draw(im, "RGBA")
        if t > trig(bid, "fifty-eight"): chip_c(d, 820, "FOR SALE 158 DAYS · THEIR TYPICAL SALE 47 DAYS", fill=AMBER, f=MB(30))
    else:
        cos = [((18, 142, 425, 168), trig(bid, "list", 3))]
        report_slide(im, t, "before", (0, 140, 680, 215), cos, t0=tb - 0.3, cy=500, maxh=420, maxw=1700)

def sc_safety(im, t, s0, s1):
    bid = BID["safety"]
    dimbg(im, t, s0, s1, P2)
    header_bar(im, "STEP 2", "WHAT SHOULD THE LOGBOOKS SHOW?")
    tr = trig(bid, "repeat")
    tn = trig(bid, "service")
    if t < tr - 0.3:
        cos = [((28, 245, 228, 340), trig(bid, "twelve"))]
        report_slide(im, t, "ads", (0, 100, 660, 350), cos, t0=s0, cy=500, maxh=640, maxw=1400)
    elif t < tn - 0.3:
        cos = [((22, 1890, 636, 1950), trig(bid, "alternate"))]
        report_slide(im, t, "ads", (0, 1885, 640, 1965), cos, t0=tr - 0.3, cy=400, maxh=420, maxw=1500)
        d = ImageDraw.Draw(im, "RGBA")
        if t > trig(bid, "signed") - 0.3: chip_c(d, 700, "ASK TO SEE EACH ONE SIGNED OFF IN THE LOGBOOKS", f=MB(32))
        if t > trig(bid, "September") - 0.3: chip_c(d, 790, "THE AD: ANNUAL INSPECTION DONE SEPTEMBER 2026", fill=(15, 42, 63), fg=OFF, f=MB(28))
    else:
        cos = [(UNION(BX(SM, "SERVICE REPORTS"), BX(SM, "This aircraft: 0")), tn + 0.2)]
        report_slide(im, t, SM, (965, 370, 1250, 470), cos, t0=tn - 0.3, cy=500, maxh=360, maxw=1200)

def sc_opcost(im, t, s0, s1):
    bid = BID["opcost"]
    dimbg(im, t, s0, s1, P3)
    header_bar(im, "STEP 2", "WHAT WILL IT COST TO KEEP?")
    te = trig(bid, "engine")
    if t < te - 0.3:
        cos = [((15, 450, 1137, 482), trig(bid, "twenty-four")), ((15, 485, 1137, 517), trig(bid, "ninety-seven"))]
        report_slide(im, t, "opcost", (0, 0, 1152, 530), cos, t0=s0, cy=500, maxh=760)
    else:
        cos = [((28, 135, 1130, 240), trig(bid, "eleven"))]
        report_slide(im, t, "cpm", (0, 0, 1152, 260), cos, t0=te - 0.3, cy=420, maxh=520)
        d = ImageDraw.Draw(im, "RGBA")
        if t > trig(bid, "eleven") - 0.2: chip_c(d, 790, "ABOUT 1,100 HOURS UNTIL THE ENGINE IS DUE FOR AN OVERHAUL", f=MB(30))

def sc_offer(im, t, s0, s1):
    bid = BID["offer"]
    dimbg(im, t, s0, s1, P1, dark=0.88)
    header_bar(im, "STEP 3", "WHAT TO OFFER")
    d = ImageDraw.Draw(im, "RGBA"); panel(d, [90, 140, 1830, 920])
    d.text((140, 185), "FROM THE NEXTPLANE REPORT ON N33YZ · NOT ADVICE", font=MB(22), fill=GREY, anchor="lm")
    X = lambda v: 200 + (v - 120000) / (180000 - 120000) * 1520
    d.line([200, 520, 1720, 520], fill=(90, 110, 128), width=4)
    for v in range(120000, 180001, 10000):
        d.line([X(v), 505, X(v), 535], fill=(90, 110, 128), width=3); d.text((X(v), 565), "${}K".format(v // 1000), font=MR(22), fill=GREY, anchor="mm")
    marks = [(143500, "VALUE", "$143,500", trig(bid, "value"), CYAN, 300),
             (169900, "ASKING", "$169,900", trig(bid, "ask", 1), WHITE, 300),
             (132000, "LOW OPENING OFFER", "$132,000", trig(bid, "low"), CYAN, 400),
             (161000, "MOST A BUYER SHOULD PAY", "$161,000", trig(bid, "most"), AMBER, 400)]
    for v, lab, val, ts, col, yy in marks:
        p = ease((t - ts) / 0.5)
        if p <= 0: continue
        xx = X(v)
        if lab == "ASKING": xx = X(v) - 40
        d.line([X(v), yy + 60, X(v), 520], fill=(*col, int(200 * p)), width=3)
        d.ellipse([X(v) - 12, 508, X(v) + 12, 532], fill=(*col, int(255 * p)))
        d.text((xx, yy), lab, font=MB(20), fill=(*col, int(255 * p)), anchor="mm"); d.text((xx, yy + 32), val, font=MB(28), fill=(*col, int(255 * p)), anchor="mm")
    tw = trig(bid, "waited")
    if t > tw: d.text((W / 2, 670), "FOR SALE 158 DAYS · TYPICAL SALE 39 DAYS · DEALER USUALLY LISTS ~14% ABOVE THE MARKET", font=MB(24), fill=OFF, anchor="mm")
    to = trig(bid, "near")
    if t > to - 0.2:
        p = ease((t - to + 0.2) / 0.5)
        d.rounded_rectangle([300, 715, 1620, 815], radius=16, fill=(*CYAN, int(255 * p)))
        d.text((W / 2, 765), "OPENING NEAR $132,000 · THE REPORT'S OWN LOW OPENING OFFER", font=MB(32), fill=(*NAVY, int(255 * p)), anchor="mm")
    tm = trig(bid, "subject")
    if t > tm: d.text((W / 2, 870), "SUBJECT TO: REPAIR RECORDS · COMPLETE LOGBOOKS · CLEAN TITLE", font=MB(26), fill=CYAN, anchor="mm")

def sc_verdict(im, t, s0, s1):
    bid = BID["verdict"]
    im.paste(kb(photo_bg(P1, dark=0.62, focus=(0.5, 0.5)), (t - s0) / (s1 - s0), 1.0, 1.06))
    rep_label(im, REP); header_bar(im, "VERDICT", "WHO IS IT RIGHT FOR?")
    d = ImageDraw.Draw(im, "RGBA")
    tb = trig(bid, "buyer")
    if t > tb - 0.2:
        panel(d, [110, 190, 940, 560], a=215); d.text((150, 245), "RIGHT FOR", font=MB(28), fill=CYAN, anchor="lm")
        bullet(d, 150, 325, "A classic M20J with glass installed", BS(38))
        if t > trig(bid, "negotiate"): bullet(d, 150, 405, "A buyer ready to negotiate", BS(38))
    if t > trig(bid, "not", 1):
        panel(d, [980, 190, 1810, 560], a=215); d.text((1020, 245), "NOT A GOOD BUY", font=MB(28), fill=RED, anchor="lm")
        bullet(d, 1020, 325, "At the asking price", BS(40), mark="no")
        if t > trig(bid, "twenty-six"): d.text((1066, 400), "≈ $26,400 above the value", font=BS(40), fill=WHITE, anchor="lm")
    tq = trig(bid, "Check")
    if t > tq: big_line(d, 680, "REPAIR RECORDS  ·  OWNERSHIP CHANGES  ·  HOW FAR THE SELLER MOVES", BB(46), CYAN, (t - tq) / 0.4)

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
