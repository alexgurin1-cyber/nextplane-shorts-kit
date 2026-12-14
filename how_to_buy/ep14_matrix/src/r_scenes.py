# ---------- card text boxes (CSS px) ----------
SEC = json.load(open(f"{CAP}/all.json"))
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
NAMES = ("ARNOLD", "Arnold", "CUMULUS", "Elite Aircraft", "Chapel Hill", "CHAPEL HILL", "Monroeville", "Previous: CUMULUS", "Listed by Elite")
def name_boxes(key, w=420):
    out = []
    for t in NAMES:
        n = 1
        while True:
            try: b = BX(key, t, n, pad=3); out.append((b[0], b[1], min(b[2], b[0] + w), b[3])); n += 1
            except KeyError: break
    return out
def tight(key, txt, wpx):  # blur only the first wpx CSS px of a full-width leaf
    b = BX(key, txt, pad=2); return (b[0], b[1], b[0] + wpx, b[3])
# Masking (Alex): owner names (people and LLCs), seller and dealer names, phone numbers, addresses, data-source labels and fine print.
RELABEL = {SM: [(BX(SM, "NTSB DAMAGE"), "ACCIDENT RECORD"), (BX(SM, "SERVICE REPORTS"), "MODEL-WIDE SERVICE PROBLEMS"),
                ((261, 521, 640, 538), "For: No accident record, engine life remaining, long ownership.")],
           "listhist": [(BX("listhist", "Listed by Elite"), "Listed by a dealer")]}
EXTRA_BLUR = {SM: name_boxes(SM) + [tight(SM, "Federal accident database", 170), tight(SM, "Registration address", 140),
                                     tight(SM, "FAA document index", 130), tight(SM, "Deregistration file", 120)] + BXS(SM, "Records searched"),
              "listhist": BXS("listhist", "NextPlane began tracking", "An ad that disappears"),
              "before": BXS("before", "see Who's Selling", "Tenure not verified", "FAA registration valid") + [(110, 170, 390, 196)],
              "reg": name_boxes("reg") + BXS("reg", "Built from FAA", "No security conveyance indexed in", "Derived from the FAA", "Repossession (REP)", "A dereg_removed"),
              "ads": name_boxes("ads") + [tight("ads", "ARNOLD DEAN C", 175)],
              "opcost": BXS("opcost", "Region:"),
              "sellertop": [tight("sellertop", "Elite Aircraft Services", 300), tight("sellertop", "Headquarters:", 240)],
              "sellerusual": BXS("sellerusual", "DEALER DIRECTORY", "Dealer stats as of"),
              "tts": BXS("tts", "8 Piper Matrix family sales")}

def rep_label(im, txt):
    d = ImageDraw.Draw(im, "RGBA"); d.text((70, 925), txt, font=MR(18), fill=(200, 210, 218, 190), anchor="lm")
def big_line(d, y, txt, f=None, fill=OFF, p=1.0):
    f = f or BB(62); d.text((W / 2, y), txt, font=f, fill=(*fill, int(255 * min(max(p, 0), 1))), anchor="mm")
def chip_c(d, y, txt, f=None, fill=CYAN, fg=NAVY):
    f = f or MB(26); tw = d.textlength(txt, font=f); chip(d, W / 2 - tw / 2 - 18, y, txt, fill=fill, fg=fg, f=f)
def quote(d, box, head, txt, p=1.0, f=None):
    panel(d, box); f = f or BS(48)
    d.text((box[0] + 40, box[1] + 40), head, font=MB(24), fill=(*CYAN, int(255 * p)), anchor="lm")
    y = box[1] + 95
    for line in txt.split("\n"):
        d.text((box[0] + 40, y), line, font=f, fill=(*OFF, int(255 * p)), anchor="lm"); y += 62
RED = (230, 120, 110)
REP = "REPRESENTATIVE PHOTO · PIPER PA-46 FAMILY · NOT THE AIRCRAFT FOR SALE"
P1, P2, P3, P4 = "m_mirage-2.jpg", "m_pa46-1.jpg", "m_mirage-3.jpg", "pa46-10.jpg"
def dimbg(im, t, s0, s1, ph=P3, blur=14, dark=0.84):
    im.paste(kb(photo_bg(ph, blur=blur, dark=dark), (t - s0) / max(s1 - s0, 1)))

def sc_title(im, t, s0, s1):
    bid = BID["title"]
    tt = trig(bid, "This", 2)
    if t < tt - 0.2:
        im.paste(kb(photo_bg(P1, blur=0, dark=0.55), (t - s0) / (tt - s0), 1.0, 1.06))
        d = ImageDraw.Draw(im, "RGBA"); rep_label(im, REP)
        p0 = ease((t - s0) / 0.35)
        d.text((W / 2, 250), "2011 PIPER MATRIX · $625,000", font=BB(96), fill=(*OFF, int(255 * p0)), anchor="mm")
        th = trig(bid, "How")
        if t > th - 0.1:
            big_line(d, 400, "HOW LONG HAS IT BEEN FOR SALE,", BB(100), CYAN, (t - th + 0.1) / 0.4)
            big_line(d, 510, "AND WHY?", BB(100), CYAN, (t - th + 0.1) / 0.4)
        tn = trig(bid, "NextPlane's")
        if t > tn - 0.2:
            report_slide(im, t, "listhist", (21, 95, 1131, 190), [(UNION(BX("listhist", "TIME ON MARKET"), BX("listhist", "More than 6 months")), trig(bid, "least")),
                                                                  (UNION(BX("listhist", "PRICE CUTS"), BX("listhist", "3 cuts")), trig(bid, "cuts"))],
                         t0=tn - 0.2, cy=740, maxh=230, maxw=1500)
            if t > trig(bid, "least") - 0.1: chip_c(d := ImageDraw.Draw(im, "RGBA"), 860, "AT LEAST 239 DAYS FOR SALE · 3 PRICE CUTS", f=MB(32))
    else:
        im.paste(kb(photo_bg(P1, dark=0.35, focus=(0.5, 0.5)), (t - s0) / (s1 - s0), 1.0, 1.08))
        d = ImageDraw.Draw(im, "RGBA"); d.rectangle([0, 0, W, H], fill=(8, 16, 26, 120))
        p = ease((t - tt) / 0.8)
        d.text((W / 2, 380), "HOW TO BUY A", font=BB(90), fill=(*OFF, int(255 * p)), anchor="mm")
        d.text((W / 2, 505), "PIPER MATRIX", font=BB(170), fill=(*CYAN, int(255 * p)), anchor="mm")
        d.text((W / 2, 645), "ONE REAL AIRPLANE FOR SALE · ONE REAL REPORT · WHAT TO OFFER", font=MB(30), fill=(*OFF, int(220 * p)), anchor="mm")
        rep_label(im, REP)

# ---------- product demo: the lookup ----------
LK = f"{ROOT}/lookup"
LBLUR = {"home": [], "report": [(1131, 436, 1300, 456), (783, 612, 925, 642), (783, 645, 935, 666), (1131, 666, 1390, 686), (1479, 645, 1600, 665),
                                (1131, 781, 1270, 801), (1131, 802, 1245, 822), (420, 1022, 1650, 1044)]}
LRELAB = {"home": [((1296, 827, 1480, 853), "Accident record", 19)],
          "report": [((1129, 364, 1300, 385), "ACCIDENT RECORD", 15), ((1477, 721, 1700, 742), "MODEL-WIDE SERVICE PROBLEMS", 15),
                     ((619, 891, 1060, 913), "For: No accident record, engine life remaining, long ownership.", 16)]}
_lk = {}
def lk_img(name, kind):
    if name in _lk: return _lk[name]
    im = Image.open(f"{LK}/{name}").convert("RGB")
    for bx in LBLUR.get(kind, []): im.paste(im.crop(bx).filter(ImageFilter.GaussianBlur(12)), bx[:2])
    dd = ImageDraw.Draw(im)
    for bx, txt, fs in LRELAB.get(kind, []):
        col = im.getpixel((bx[0] - 2, bx[1] + 2)); dd.rectangle(bx, fill=col)
        dd.text((bx[0] + 3, (bx[1] + bx[3]) / 2), txt, font=MB(fs), fill=(90, 102, 115), anchor="lm")
    im = im.resize((1600, 900), Image.LANCZOS); _lk[name] = im; return im
def sc_lookup(im, t, s0, s1):
    bid = BID["lookup"]
    dimbg(im, t, s0, s1, P2, blur=14, dark=0.86)
    header_bar(im, "THE LOOKUP", "NEXTPLANE.US · ENTER THE N-NUMBER")
    tty, top = trig(bid, "Type"), trig(bid, "Open")
    if t < tty: name, kind = "l0_home.png", "home"
    elif t < top:
        k = min(5, int((t - tty) / 0.35)); name, kind = (f"l1_type_{k}.png" if t - tty < 2.2 else "l2_typed.png"), "home"
    else: name, kind = "l4_report.png", "report"
    sim = lk_img(name, kind); x, y = 160, 130
    d = ImageDraw.Draw(im, "RGBA"); d.rounded_rectangle([x - 4, y - 4, x + 1604, y + 904], radius=8, outline=(*CYAN, 160), width=3)
    im.paste(sim, (x, y))
    d = ImageDraw.Draw(im, "RGBA")
    sc = 1600 / 1920
    if kind == "home" and t > tty - 0.3:
        d.rounded_rectangle([x + 438 * sc, y + 736 * sc, x + 1060 * sc, y + 806 * sc], radius=8, outline=CYAN, width=5)
    if kind == "report":
        d.rounded_rectangle([x + 420 * sc, y + 150 * sc, x + 1808 * sc, y + 274 * sc], radius=8, outline=(*CYAN, 220), width=4)
    tc = trig(bid, "costs")
    if t > tc: chip(d, 1360, 880, "$29 PER AIRPLANE", f=MB(30))

def sc_gen(im, t, s0, s1):
    bid = BID["gen"]
    dimbg(im, t, s0, s1, P3)
    header_bar(im, "FIRST", "WHICH PA-46 IS THIS?")
    d = ImageDraw.Draw(im, "RGBA")
    p = ease((t - s0 - 0.3) / 0.5)
    panel(d, [110, 150, 1810, 330])
    steps = [("MALIBU", "1984 · PRESSURIZED", s0), ("MALIBU MIRAGE", "PRESSURIZED", trig(bid, "Mirage")), ("MATRIX", "2008 · NOT PRESSURIZED", trig(bid, "Matrix", 1))]
    for i, (a, b2, ts) in enumerate(steps):
        q = ease((t - ts + 0.2) / 0.4)
        if q <= 0: continue
        cx = 400 + i * 560; col = CYAN if i == 2 else OFF
        d.text((cx, 215), a, font=BB(62), fill=(*col, int(255 * q)), anchor="mm")
        d.text((cx, 278), b2, font=MB(24), fill=(*GREY, int(255 * q)), anchor="mm")
        if i:
            ax = cx - 280; d.line([(ax - 22, 240), (ax + 22, 240)], fill=(*GREY, int(255 * q)), width=5)
            d.line([(ax + 8, 228), (ax + 22, 240), (ax + 8, 252)], fill=(*GREY, int(255 * q)), width=5)
    te0 = trig(bid, "turbocharged")
    if t > te0 - 0.3:
        cos = [(BX("specs", "Lycoming TIO-540"), trig(bid, "horsepower")), (UNION(BX("specs", "CRUISE"), BX("specs", "215 KTAS")), trig(bid, "cruises"))]
        report_slide(im, t, "specs", (0, 0, 568, 290), cos, t0=te0 - 0.3, cy=560, maxh=330, maxw=1100)
    te = trig(bid, "compares")
    if t > te - 0.2:
        panel(d := ImageDraw.Draw(im, "RGBA"), [380, 760, 1540, 910]); d.text((960, 805), "EVERY MARKET NUMBER IN THIS EPISODE", font=MB(26), fill=GREY, anchor="mm")
        d.text((960, 865), "PIPER MATRIX ONLY · BUILT 2008 TO 2014", font=BB(56), fill=CYAN, anchor="mm")

def sc_pick(im, t, s0, s1):
    bid = BID["pick"]
    im.paste(kb(photo_bg(P2, dark=0.45), (t - s0) / (s1 - s0), 1.0, 1.08))
    d = ImageDraw.Draw(im, "RGBA"); rep_label(im, REP)
    d.rectangle([0, 0, W, H], fill=(8, 16, 26, 120))
    p = (t - s0 - 0.3) / 1.2
    d.text((W / 2, 250), count(625000, p), font=MB(150), fill=WHITE, anchor="mm")
    d.text((W / 2, 370), "N7734A · 2011 PIPER MATRIX · OFFERED BY A DEALER · NORTH CAROLINA", font=MB(28), fill=CYAN, anchor="mm")
    if t > trig(bid, "seven") - 0.2: chip_c(d, 430, "730 HOURS SINCE NEW · AIRFRAME AND ENGINE", f=MB(28))
    if t > trig(bid, "panel") - 0.2: chip_c(d, 500, "FACTORY GARMIN GLASS PANEL · GARMIN AUTOPILOT (PER THE AD)", f=MB(28), fill=(15, 42, 63), fg=OFF)
    ta = trig(bid, "opens")
    if t > ta - 0.2:
        q = ease((t - ta + 0.2) / 0.5)
        quote(d, [330, 600, 1590, 800], "THE FIRST LINE OF THE AD", "“Must sell before the end of 2026.”", q, BB(70))

def sc_header(im, t, s0, s1):
    bid = BID["header"]
    dimbg(im, t, s0, s1, P1)
    header_bar(im, "STEP 1", "THE SUMMARY · PRICE AND RECORD")
    cos = [(UNION(BX(SM, "ASKING PRICE"), BX(SM, "$63,000 above")), trig(bid, "asking")),
           (UNION(BX(SM, "VALUE", exact=True), BX(SM, "Adjusted for hours")), trig(bid, "value")),
           (UNION(BX(SM, "NTSB DAMAGE"), BX(SM, "Matched by serial")), trig(bid, "accident")),
           (UNION(BX(SM, "OWNERSHIP PERIOD"), BX(SM, "Certificate Sep 8, 2018", 2)), trig(bid, "same")),
           (UNION(BX(SM, "INVESTMENT GRADE"), BX(SM, "Strong (beta)")), trig(bid, "grade")),
           ((255, 495, 1000, 540), trig(bid, "reasons"))]
    report_slide(im, t, SM, (90, 20, 1260, 610), cos, t0=s0, cy=560, maxh=820, maxw=1700)

def sc_value(im, t, s0, s1):
    bid = BID["value"]
    dimbg(im, t, s0, s1, P2)
    header_bar(im, "STEP 2", "IS THE PRICE RIGHT? · THE VALUATION")
    cos = [(BX(V, "$562,000", 1), trig(bid, "worth")), (BX(V, "$524,900"), trig(bid, "low")),
           (BX(V, "$562,000", 2), trig(bid, "most")), (UNION(BX(V, "$625,000"), BX(V, "$63,000 more")), trig(bid, "sixty-three"))]
    report_slide(im, t, V, (0, 0, 1152, 490), cos, t0=s0, cy=470, maxh=700, maxw=1700)
    tg = trig(bid, "sixty-three")
    if t > tg: chip_c(ImageDraw.Draw(im, "RGBA"), 870, "ASK $625,000 · MOST A BUYER SHOULD PAY $562,000 · 11.2% ABOVE", f=MB(30))

def sc_lineby(im, t, s0, s1):
    bid = BID["lineby"]
    dimbg(im, t, s0, s1, P3)
    header_bar(im, "STEP 2", "WHY THAT NUMBER · TWO LINES TAKE THE MOST OFF")
    L = "lineby"
    cos = [(UNION(BX(L, "Damage reported"), BX(L, "−$33,100")), trig(bid, "damage")),
           (UNION(BX(L, "Factory glass panel"), BX(L, "−$43,100")), trig(bid, "panel"))]
    report_slide(im, t, L, (0, 0, 1102, 440), cos, t0=s0, cy=470, maxh=650, maxw=1700)
    tl = trig(bid, "does", 2)
    if t > tl - 0.2:
        d = ImageDraw.Draw(im, "RGBA"); q = ease((t - tl + 0.2) / 0.4)
        panel(d, [260, 820, 1660, 940]); d.text((W / 2, 855), "THE AD LISTS", font=MB(22), fill=(*GREY, int(255 * q)), anchor="mm")
        d.text((W / 2, 900), "GARMIN G1000 GLASS PANEL · GFC 700 AUTOPILOT · NO WAAS GPS NAMED", font=BS(40), fill=(*OFF, int(255 * q)), anchor="mm")

def sc_damage(im, t, s0, s1):
    bid = BID["damage"]
    dimbg(im, t, s0, s1, P4, blur=16)
    header_bar(im, "THE RECORD", "WHAT DAMAGE?")
    d = ImageDraw.Draw(im, "RGBA")
    th = trig(bid, "thing")
    if t < th - 0.2:
        q = ease((t - s0 - 0.2) / 0.5)
        quote(d, [140, 170, 1780, 420], "THE AD'S DAMAGE NOTE", "“Various hail depressions from passing storm\nwhile tied down.”", q, BB(62))
        tr = trig(bid, "report's")
        if t > tr - 0.3:
            report_slide(im, t, "askseller", (0, 0, 543, 160), [(BX("askseller", "1. Ask for the repair"), trig(bid, "records"))], t0=tr - 0.3, cy=690, maxh=380, maxw=1300)
    else:
        q = ease((t - th + 0.2) / 0.5)
        panel(d, [180, 170, 1740, 450])
        d.text((W / 2, 230), "SEARCH THE TAIL NUMBER ALONE", font=MB(26), fill=(*GREY, int(255 * q)), anchor="mm")
        d.text((W / 2, 300), "1998 · HELICOPTER ACCIDENT · TAIL N7734A", font=BB(64), fill=(*RED, int(255 * q)), anchor="mm")
        tdf = trig(bid, "different")
        if t > tdf - 0.2: d.text((W / 2, 385), "A DIFFERENT AIRCRAFT THAT ONCE USED THE SAME NUMBER", font=BS(44), fill=(*OFF, int(255 * ease((t - tdf + 0.2) / 0.4))), anchor="mm")
        tm = trig(bid, "matches")
        if t > tm - 0.3:
            report_slide(im, t, SM, (680, 70, 960, 185), [(UNION(BX(SM, "None", 1), BX(SM, "Matched by serial")), trig(bid, "serial"))], t0=tm - 0.3, cy=700, maxh=330, maxw=900)
            if t > trig(bid, "serial"): chip_c(ImageDraw.Draw(im, "RGBA"), 880, "MATCHED BY SERIAL NUMBER 4692162 · NO ACCIDENT RECORD FOR THIS AIRPLANE", f=MB(26))

def sc_comps(im, t, s0, s1):
    bid = BID["comps"]
    dimbg(im, t, s0, s1, P2)
    header_bar(im, "THE MARKET", "WHAT IS SELLING, WHAT IS SITTING")
    L = "sellsit"
    cos = [(UNION(BX(L, "SELLING"), BX(L, "43 days")), trig(bid, "forty-three")),
           (UNION(BX(L, "SITTING"), BX(L, "194 days")), trig(bid, "hundred", 1)),
           (UNION(BX(L, "Cut the price"), BX(L, "6 in 10")), trig(bid, "six")),
           (UNION(BX(L, "Engine hours"), BX(L, "730", 2)), trig(bid, "Hours")),
           (UNION(BX(L, "THIS AIRCRAFT"), BX(L, "At least 239")), trig(bid, "eleven"))]
    report_slide(im, t, L, (0, 0, 1102, 520), cos, t0=s0, cy=545, maxh=800, maxw=1700)

def sc_cohort(im, t, s0, s1):
    bid = BID["cohort"]
    dimbg(im, t, s0, s1, P3)
    header_bar(im, "THE MARKET", "IS THAT NORMAL FOR A MATRIX?")
    L = "tts"
    cos = [(UNION(BX(L, "FOR SALE NOW"), BX(L, "aircraft advertised today")), trig(bid, "Eleven")),
           (UNION(BX(L, "TIME TO SELL"), BX(L, "few aircraft")), trig(bid, "eighty-eight")),
           (UNION(BX(L, "PRICE REDUCED"), BX(L, "have cut the asking")), trig(bid, "More")),
           (UNION(BX(L, "AVERAGE REDUCTION"), BX(L, "$49,500 off")), trig(bid, "seven"))]
    report_slide(im, t, L, (0, 0, 1152, 235), cos, t0=s0, cy=380, maxh=420, maxw=1700)
    d = ImageDraw.Draw(im, "RGBA")
    tw = trig(bid, "waited")
    if t > tw - 0.2:
        q = ease((t - tw + 0.2) / 0.5); panel(d, [360, 640, 1560, 790])
        d.text((W / 2, 690), "THIS AIRPLANE: AT LEAST 239 DAYS", font=BB(60), fill=(*CYAN, int(255 * q)), anchor="mm")
        d.text((W / 2, 750), "ALMOST 3 TIMES THE TYPICAL 88-DAY SALE", font=MB(28), fill=(*OFF, int(255 * q)), anchor="mm")
    tf = trig(bid, "figures")
    if t > tf - 0.2: chip_c(d, 830, "FIGURES FOR PIPER MATRIX, BUILT 2008–2014, ONLY", f=MB(28), fill=(15, 42, 63), fg=OFF)

def sc_pricehist(im, t, s0, s1):
    bid = BID["pricehist"]
    dimbg(im, t, s0, s1, P1)
    header_bar(im, "THE LISTING", "HAS THE SELLER MOVED?")
    L = "listhist"
    cos = [(BX(L, "Listed by Elite"), trig(bid, "April")),
           (UNION(BX(L, "May 1, 2026"), BX(L, "Nov 13, 2026"), BX(L, "Dec 7, 2026"), BX(L, "$625,000", 2)), trig(bid, "cut")),
           (UNION(BX(L, "PRICE SINCE FIRST SEEN"), BX(L, "First seen at")), trig(bid, "fifty-four")),
           (UNION(BX(L, "Nov 13, 2026"), BX(L, "Dec 7, 2026"), BX(L, "$625,000", 2)), trig(bid, "Two"))]
    report_slide(im, t, L, (0, 0, 1152, 590), cos, t0=s0, cy=520, maxh=780, maxw=1700)
    tm = trig(bid, "matches")
    if t > tm - 0.2: chip_c(ImageDraw.Draw(im, "RGBA"), 940, "THE AD: “MUST SELL BEFORE THE END OF 2026.”", f=MB(30))

def sc_flight(im, t, s0, s1):
    bid = BID["flight"]
    dimbg(im, t, s0, s1, P4)
    header_bar(im, "THE RECORD", "HOW MUCH DOES IT REALLY FLY?")
    tc = trig(bid, "calls")
    if t < tc - 0.2:
        L = "flight"
        cos = [((30, 98, 560, 200), trig(bid, "seven"))]
        report_slide(im, t, L, (0, 88, 1152, 215), cos, t0=s0, cy=300, maxh=260, maxw=1700)
        tp = trig(bid, "None")
        if t > tp - 0.5:
            report_slide(im, t, "fl_period", (0, 0, 1102, 222), [(UNION(BX("fl_period", "Last 12 months"), BX("fl_period", "~0.0", 3)), tp)], t0=tp - 0.5, cy=700, maxh=380, maxw=1500)
    else:
        report_slide(im, t, SM, (100, 258, 380, 360), [((105, 285, 380, 312), tc)], t0=tc - 0.2, cy=330, maxh=260, maxw=900)
        d = ImageDraw.Draw(im, "RGBA")
        ta = trig(bid, "annual")
        if t > ta - 0.2:
            quote(d, [240, 520, 1680, 720], "THE AD", "Annual inspection delayed by a parts delay", ease((t - ta + 0.2) / 0.4), BB(58))
        tk = trig(bid, "Ask")
        if t > tk - 0.2: chip_c(d, 790, "ASK: WHEN DID IT LAST FLY? HOW WAS THE ENGINE KEPT WHILE IT SAT?", f=MB(28))

def sc_owner(im, t, s0, s1):
    bid = BID["owner"]
    dimbg(im, t, s0, s1, P3)
    header_bar(im, "THE RECORD", "WHO OWNS IT?")
    L = "reg"
    cos = [(UNION(BX(L, "2", exact=True), BX(L, "owners on record")), trig(bid, "Two")),
           (UNION(BX(L, "First owner on record"), BX(L, "Monroeville")), trig(bid, "company")),
           (UNION(BX(L, "8 yr 3 mo", 1), BX(L, "with the current owner")), trig(bid, "current")),
           (UNION(BX(L, "FINANCING & LIENS"), BX(L, "None indexed")), trig(bid, "loan"))]
    report_slide(im, t, L, (0, 75, 1152, 740), cos, t0=s0, cy=545, maxh=820, maxw=1700)
    tt = trig(bid, "title")
    if t > tt - 0.2: chip_c(ImageDraw.Draw(im, "RGBA"), 960, "NOT A TITLE SEARCH", f=MB(28))

def sc_seller(im, t, s0, s1):
    bid = BID["seller"]
    dimbg(im, t, s0, s1, P2)
    header_bar(im, "THE SELLER", "WHO ARE YOU DEALING WITH?")
    tb = trig(bid, "Before")
    if t < trig(bid, "cut") - 0.3:
        report_slide(im, t, "sellertop", (100, 20, 1240, 290), [((117, 150, 360, 172), trig(bid, "small")), ((125, 225, 1230, 275), trig(bid, "small"))], t0=s0, cy=320, maxh=380, maxw=1700)
        report_slide(im, t, "sellerusual", (240, 135, 1360, 185), [((243, 158, 900, 182), trig(bid, "only"))], t0=s0 + 0.4, cy=720, maxh=200, maxw=1600)
    elif t < tb - 0.2:
        report_slide(im, t, "sellerusual", (240, 30, 1360, 125), [((990, 70, 1350, 116), trig(bid, "typical"))], t0=trig(bid, "cut") - 0.3, cy=300, maxh=260, maxw=1700)
        report_slide(im, t, "before", (0, 90, 1152, 170), [(BX("before", "They cut the price"), trig(bid, "cut"))], t0=trig(bid, "cut") - 0.3, cy=640, maxh=260, maxw=1700)
    else:
        report_slide(im, t, "before", (0, 0, 1152, 170), [(BX("before", "They cut the price"), trig(bid, "firm")), (BX("before", "This unit has sat"), tb)], t0=tb - 0.2, cy=520, maxh=420, maxw=1700)

def sc_safety(im, t, s0, s1):
    bid = BID["safety"]
    dimbg(im, t, s0, s1, P4)
    header_bar(im, "THE RECORD", "MANDATORY SAFETY FIXES")
    cos = [(UNION(BX(SM, "CRITICAL ITEMS"), BX(SM, "4 depend on installed")), trig(bid, "five")),
           (UNION(BX(SM, "SERVICE REPORTS"), BX(SM, "This aircraft: 0")), trig(bid, "No"))]
    report_slide(im, t, SM, (100, 370, 1260, 470), cos, t0=s0, cy=380, maxh=330, maxw=1700)
    tl = trig(bid, "logbooks", 1)
    if t > tl - 0.2: chip_c(ImageDraw.Draw(im, "RGBA"), 700, "ASK TO SEE EACH ONE SIGNED OFF IN THE LOGBOOKS", f=MB(32))

def sc_opcost(im, t, s0, s1):
    bid = BID["opcost"]
    dimbg(im, t, s0, s1, P1)
    header_bar(im, "THE COST", "WHAT WILL IT COST TO KEEP?")
    L = "opcost"
    cos = [(UNION(BX(L, "Total Annual Cost"), BX(L, "$38,442")), trig(bid, "thirty-eight")), (UNION(BX(L, "Cost per Flight Hour"), BX(L, "$320/hr")), trig(bid, "twenty", 2))]
    report_slide(im, t, L, (0, 0, 1152, 520), cos, t0=s0, cy=500, maxh=720, maxw=1500)
    te = trig(bid, "engine")
    if t > te - 0.2: chip_c(ImageDraw.Draw(im, "RGBA"), 900, "ENGINE: 730 H SINCE NEW · ABOUT 1,270 H TO RECOMMENDED OVERHAUL", f=MB(28))

def sc_offer(im, t, s0, s1):
    bid = BID["offer"]
    dimbg(im, t, s0, s1, P2, dark=0.88)
    header_bar(im, "STEP 3", "WHAT TO OFFER · FROM THE REPORT")
    d = ImageDraw.Draw(im, "RGBA")
    rows = [("ASKING PRICE", "$625,000", OFF, trig(bid, "asking")),
            ("MOST A BUYER SHOULD PAY (REPORT)", "$562,000", CYAN, trig(bid, "most")),
            ("LOW OPENING OFFER (REPORT)", "$524,900", CYAN, trig(bid, "low"))]
    panel(d, [110, 150, 1000, 560])
    for i, (lab, val, col, ts) in enumerate(rows):
        q = ease((t - ts + 0.2) / 0.4)
        if q <= 0: continue
        y = 215 + i * 125
        d.text((150, y), lab, font=MB(24), fill=(*GREY, int(255 * q)), anchor="lm")
        d.text((150, y + 50), val, font=MB(64), fill=(*col, int(255 * q)), anchor="lm")
    facts = [("At least 239 days for sale · typical sale 88", trig(bid, "waited")),
             ("3 price cuts · −$54,000 since April", trig(bid, "cut")),
             ("Ad: “Must sell before the end of 2026”", trig(bid, "must")),
             ("Ask is $63,000 (11.2%) above the report", trig(bid, "higher"))]
    panel(d, [1040, 150, 1810, 560])
    d.text((1080, 200), "WHY THE SELLER MAY MOVE", font=MB(24), fill=CYAN, anchor="lm")
    for i, (txt, ts) in enumerate(facts):
        q = ease((t - ts + 0.2) / 0.4)
        if q > 0: d.text((1080, 265 + i * 72), "· " + txt, font=BS(36), fill=(*OFF, int(255 * q)), anchor="lm")
    ts = trig(bid, "So")
    if t > ts - 0.2:
        q = ease((t - ts + 0.2) / 0.5); panel(d, [110, 600, 1810, 760])
        d.text((W / 2, 650), "AN OPENING NEAR THE REPORT'S LOW OFFER, ABOUT $525,000, IS SUPPORTED BY THE REPORT", font=BS(46), fill=(*CYAN, int(255 * q)), anchor="mm")
        d.text((W / 2, 715), "SUBJECT TO: HAIL REPAIR RECORDS · PROOF OF THE WAAS GPS · PRE-BUY OF AN ENGINE IDLE FOR A YEAR", font=MB(24), fill=(*OFF, int(255 * q)), anchor="mm")
    tn = trig(bid, "advice")
    if t > tn - 1.5: chip_c(d, 800, "WHAT THE REPORT SUPPORTS · NOT ADVICE", f=MB(26), fill=(15, 42, 63), fg=OFF)

def sc_verdict(im, t, s0, s1):
    bid = BID["verdict"]
    im.paste(kb(photo_bg(P3, dark=0.5), (t - s0) / (s1 - s0), 1.0, 1.08))
    d = ImageDraw.Draw(im, "RGBA"); rep_label(im, REP); d.rectangle([0, 0, W, H], fill=(8, 16, 26, 110))
    header_bar(im, "VERDICT", "WHO IS THIS AIRPLANE RIGHT FOR?")
    panel(d, [260, 200, 1660, 760])
    items = [("ok", "Low-time Matrix with a factory glass panel", trig(bid, "buyer")),
             ("ok", "For a buyer who can wait for the seller to move", trig(bid, "wait")),
             ("no", "Not a good buy at $625,000 — $63,000 above the report", trig(bid, "not")),
             ("arr", "Check: hail repairs · the GPS · how the engine was kept", trig(bid, "Check"))]
    for i, (m, txt, ts) in enumerate(items):
        if t > ts - 0.2: bullet(d, 320, 290 + i * 120, txt, BS(46), mark=m)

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
