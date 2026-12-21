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
# Masking (Alex): owner names (people, LLCs, trustees), seller and dealer names, phone numbers, addresses/cities,
# data-source labels and fine print.
NAMES = ("VALIAIR", "Valiair", "AIRCRAFT GUARANTY", "Previous: AIRCRAFT", "TOBENAIR", "SWINSON", "HOLMAN", "Casper", "Onalaska",
         "Culver City", "Mount Olive", "Plano", "Listed by Valiair", "Wyoming")
def name_boxes(key, w=420):
    out = []
    for t in NAMES:
        n = 1
        while True:
            try: b = BX(key, t, n, pad=3); out.append((b[0], b[1], min(b[2], b[0] + w), b[3])); n += 1
            except KeyError: break
    return out
def tight(key, txt, wpx):
    b = BX(key, txt, pad=2); return (b[0], b[1], b[0] + wpx, b[3])
RELABEL = {SM: [(BX(SM, "NTSB DAMAGE"), "ACCIDENT RECORD"), (BX(SM, "SERVICE REPORTS"), "MODEL-WIDE SERVICE PROBLEMS"),
                ((261, 520, 840, 539), "For: No accident record, long ownership. Against: Engine near overhaul, no tracked flights.")],
           "listhist": [(BX("listhist", "Listed by Valiair"), "Listed by a dealer")]}
EXTRA_BLUR = {SM: name_boxes(SM, 300) + [tight(SM, "Federal accident database", 170), tight(SM, "Registration address", 140),
                                     tight(SM, "FAA document index", 130), tight(SM, "Deregistration file", 120), tight(SM, "2024-14-03", 100)] + BXS(SM, "Records searched"),
              "listhist": BXS("listhist", "NextPlane began tracking", "An ad that disappears"),
              "before": BXS("before", "see Who's Selling", "Tenure not verified", "FAA registration valid") + [(15, 226, 60, 246)],
              "reg": name_boxes("reg") + BXS("reg", "Built from FAA", "No security conveyance indexed in", "Derived from the FAA", "Repossession (REP)", "A dereg_removed"),
              "seller": name_boxes("seller", 300) + [tight("seller", "Headquarters:", 172)] + BXS("seller", "DEALER DIRECTORY", "Dealer stats as of", "FAA dealer certificate"),
              "opcost": BXS("opcost", "Region:"),
              "tts": BXS("tts", "56 Piper PA-32 sales")}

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
REP = "REPRESENTATIVE PHOTO · PIPER PA-32 FAMILY · NOT THE AIRCRAFT FOR SALE"
P1, P2, P3, P4 = "pa32r-0b.jpg", "pa32r-1b.jpg", "pa32r-2b.jpg", "pa32r-3b.jpg"
def dimbg(im, t, s0, s1, ph=P3, blur=14, dark=0.84):
    im.paste(kb(photo_bg(ph, blur=blur, dark=dark), (t - s0) / max(s1 - s0, 1)))

def sc_title(im, t, s0, s1):
    bid = BID["title"]
    tt = trig(bid, "This", 2)
    if t < tt - 0.2:
        im.paste(kb(photo_bg(P1, blur=0, dark=0.55), (t - s0) / (tt - s0), 1.0, 1.06))
        d = ImageDraw.Draw(im, "RGBA"); rep_label(im, REP)
        p0 = ease((t - s0) / 0.35)
        d.text((W / 2, 250), "1978 PIPER TURBO LANCE II · $105,000", font=BB(92), fill=(*OFF, int(255 * p0)), anchor="mm")
        th = trig(bid, "How")
        if t > th - 0.1:
            big_line(d, 400, "HOW MUCH ENGINE IS LEFT", BB(104), CYAN, (t - th + 0.1) / 0.4)
            big_line(d, 510, "FOR THE MONEY?", BB(104), CYAN, (t - th + 0.1) / 0.4)
        tn = trig(bid, "NextPlane's")
        if t > tn - 0.2:
            report_slide(im, t, "specs", (0, 85, 568, 140), [(BX("specs", "Lycoming TIO-540"), trig(bid, "seventy-seven"))], t0=tn - 0.2, cy=700, maxh=140, maxw=1300)
            if t > trig(bid, "seventy-seven") - 0.1:
                chip_c(ImageDraw.Draw(im, "RGBA"), 820, "1,723 H SINCE OVERHAUL · OVERHAUL DUE AT 1,800 H · ABOUT 77 H LEFT", f=MB(30))
    else:
        im.paste(kb(photo_bg(P1, dark=0.35), (t - s0) / (s1 - s0), 1.0, 1.08))
        d = ImageDraw.Draw(im, "RGBA"); d.rectangle([0, 0, W, H], fill=(8, 16, 26, 120))
        p = ease((t - tt) / 0.8)
        d.text((W / 2, 380), "HOW TO BUY A", font=BB(90), fill=(*OFF, int(255 * p)), anchor="mm")
        d.text((W / 2, 505), "PIPER LANCE", font=BB(170), fill=(*CYAN, int(255 * p)), anchor="mm")
        d.text((W / 2, 645), "ONE REAL AIRPLANE FOR SALE · ONE REAL REPORT · WHAT TO OFFER", font=MB(30), fill=(*OFF, int(220 * p)), anchor="mm")
        rep_label(im, REP)

# ---------- product demo: the lookup ----------
LK = f"{ROOT}/lookup"
LBLUR = {"home": [], "report": [(1131, 436, 1310, 457), (783, 614, 895, 643), (783, 645, 925, 666), (783, 667, 845, 686), (1131, 666, 1440, 687),
                                (1479, 645, 1625, 666), (783, 750, 905, 776), (1131, 781, 1270, 802), (1131, 802, 1245, 823), (420, 1022, 1650, 1045)]}
LRELAB = {"home": [((1296, 827, 1480, 853), "Accident record", 19)],
          "report": [((1129, 364, 1300, 385), "ACCIDENT RECORD", 15), ((1477, 721, 1700, 742), "MODEL-WIDE SERVICE PROBLEMS", 15),
                     ((619, 891, 1300, 913), "For: No accident record, long ownership. Against: Engine near overhaul, no tracked flights.", 15)]}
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
    header_bar(im, "FIRST", "WHICH PA-32 IS THIS?")
    d = ImageDraw.Draw(im, "RGBA")
    panel(d, [80, 150, 1840, 340])
    steps = [("CHEROKEE SIX", "FIXED GEAR", s0 + 0.3), ("LANCE", "1976 · RETRACTABLE GEAR", trig(bid, "Lance", 1)),
             ("LANCE II", "1978–79 · T-TAIL · TURBO OPTION", trig(bid, "Two", 1)), ("SARATOGA", "1980 · REPLACED IT", trig(bid, "Saratoga"))]
    for i, (a, b2, ts) in enumerate(steps):
        q = ease((t - ts + 0.2) / 0.4)
        if q <= 0: continue
        cx = 300 + i * 440; col = CYAN if i == 2 else OFF
        d.text((cx, 215), a, font=BB(58), fill=(*col, int(255 * q)), anchor="mm")
        d.text((cx, 280), b2, font=MB(20), fill=(*GREY, int(255 * q)), anchor="mm")
        if i:
            ax = cx - 220; d.line([(ax - 18, 240), (ax + 18, 240)], fill=(*GREY, int(255 * q)), width=5)
            d.line([(ax + 6, 229), (ax + 18, 240), (ax + 6, 251)], fill=(*GREY, int(255 * q)), width=5)
    te0 = trig(bid, "turbocharged")
    if t > te0 - 0.3:
        report_slide(im, t, "specs", (0, 0, 568, 290), [(BX("specs", "Lycoming TIO-540"), trig(bid, "horsepower"))], t0=te0 - 0.3, cy=560, maxh=330, maxw=1100)
    te = trig(bid, "compares")
    if t > te - 0.2:
        panel(d := ImageDraw.Draw(im, "RGBA"), [380, 760, 1540, 910]); d.text((960, 805), "EVERY MARKET NUMBER IN THIS EPISODE", font=MB(26), fill=GREY, anchor="mm")
        d.text((960, 865), "PIPER LANCE II ONLY · THE REPORT'S COMPARISON GROUP", font=BB(52), fill=CYAN, anchor="mm")

def sc_pick(im, t, s0, s1):
    bid = BID["pick"]
    im.paste(kb(photo_bg(P1, dark=0.45), (t - s0) / (s1 - s0), 1.0, 1.08))
    d = ImageDraw.Draw(im, "RGBA"); rep_label(im, REP)
    d.rectangle([0, 0, W, H], fill=(8, 16, 26, 120))
    p = (t - s0 - 0.3) / 1.2
    d.text((W / 2, 250), count(105000, p), font=MB(150), fill=WHITE, anchor="mm")
    d.text((W / 2, 370), "N318PK · 1978 PIPER TURBO LANCE II · OFFERED BY A SMALL DEALER · CALIFORNIA", font=MB(28), fill=CYAN, anchor="mm")
    if t > trig(bid, "airframe") - 0.4: chip_c(d, 430, "3,346 HOURS ON THE AIRFRAME", f=MB(28))
    if t > trig(bid, "panel") - 0.2: chip_c(d, 500, "GARMIN 430 GPS (NOT WAAS) · ANALOG GAUGES (PER THE AD)", f=MB(28), fill=(15, 42, 63), fg=OFF)
    ta = trig(bid, "open")
    if t > ta - 0.2:
        q = ease((t - ta + 0.2) / 0.5)
        quote(d, [330, 600, 1590, 800], "THE AD, ON THE ENGINE", "“TSMOH: 1,723 hrs · TBO: 1,800 hrs (77 hours remaining)”", q, BB(58))

def sc_header(im, t, s0, s1):
    bid = BID["header"]
    dimbg(im, t, s0, s1, P2)
    header_bar(im, "STEP 1", "THE SUMMARY · PRICE AND RECORD")
    cos = [(UNION(BX(SM, "ASKING PRICE"), BX(SM, "$6,400 above")), trig(bid, "asking")),
           (UNION(BX(SM, "VALUE", exact=True), BX(SM, "Adjusted for hours")), trig(bid, "value")),
           (UNION(BX(SM, "NTSB DAMAGE"), BX(SM, "Matched by serial")), trig(bid, "accident")),
           (UNION(BX(SM, "LAST SOLD"), BX(SM, "4.7 yrs, same")), trig(bid, "same")),
           (UNION(BX(SM, "INVESTMENT GRADE"), BX(SM, "Above average (beta)")), trig(bid, "grade")),
           ((255, 515, 845, 540), trig(bid, "Against"))]
    report_slide(im, t, SM, (90, 20, 1260, 615), cos, t0=s0, cy=560, maxh=820, maxw=1700)

def sc_value(im, t, s0, s1):
    bid = BID["value"]
    dimbg(im, t, s0, s1, P3)
    header_bar(im, "STEP 2", "IS THE PRICE RIGHT? · THE VALUATION")
    cos = [(BX(V, "$98,600", 1), trig(bid, "worth")), (BX(V, "$91,800"), trig(bid, "low")),
           (BX(V, "$98,600", 2), trig(bid, "most")), (UNION(BX(V, "$105,000"), BX(V, "$6,400 more")), trig(bid, "sixty-four"))]
    report_slide(im, t, V, (0, 0, 1152, 505), cos, t0=s0, cy=470, maxh=720, maxw=1700)
    tg = trig(bid, "sixty-four")
    if t > tg: chip_c(ImageDraw.Draw(im, "RGBA"), 880, "ASK $105,000 · MOST A BUYER SHOULD PAY $98,600 · 6.5% ABOVE", f=MB(30))

def sc_needs(im, t, s0, s1):
    bid = BID["needs"]
    dimbg(im, t, s0, s1, P4)
    header_bar(im, "STEP 2", "THE SAME AIRPLANE, PRICED THREE WAYS")
    cos = [(UNION(BX(V, "Fresh engine"), BX(V, "$128,200", 1), (592, 190, 700, 200)), trig(bid, "everything")),
           (UNION(BX(V, "Its own hours"), BX(V, "$98,600", 3), (592, 265, 700, 275)), trig(bid, "advertised")),
           (UNION(BX(V, "Engine at overhaul"), BX(V, "$69,000", 1), (592, 340, 700, 350)), trig(bid, "needs"))]
    report_slide(im, t, V, (560, 160, 1130, 400), cos, t0=s0, cy=470, maxh=640, maxw=1500)
    tl = trig(bid, "close")
    if t > tl - 0.3: chip_c(ImageDraw.Draw(im, "RGBA"), 860, "ABOUT 77 HOURS LEFT · CLOSE TO “ENGINE AT OVERHAUL”", f=MB(30))

def sc_engine(im, t, s0, s1):
    bid = BID["engine"]
    dimbg(im, t, s0, s1, P1, blur=16)
    header_bar(im, "THE ENGINE", "HOW MUCH ENGINE IS LEFT?")
    tm = trig(bid, "maintenance")
    tq = trig(bid, "first")
    if t < tm - 0.2:
        report_slide(im, t, "specs", (0, 85, 568, 140), [(BX("specs", "Lycoming TIO-540"), trig(bid, "eighteen"))], t0=s0, cy=330, maxh=150, maxw=1400)
        if t > trig(bid, "seventeen") - 0.2:
            d = ImageDraw.Draw(im, "RGBA"); q = ease((t - trig(bid, "seventeen") + 0.2) / 0.4); panel(d, [360, 520, 1560, 700])
            d.text((W / 2, 575), "ENGINE HOURS SINCE ITS LAST OVERHAUL", font=MB(26), fill=(*GREY, int(255 * q)), anchor="mm")
            d.text((W / 2, 645), "1,723 OF 1,800 · ABOUT 77 HOURS LEFT", font=BB(64), fill=(*CYAN, int(255 * q)), anchor="mm")
    elif t < tq - 0.3:
        report_slide(im, t, "ads", (0, 3232, 700, 3302), [((20, 3250, 260, 3302), trig(bid, "twelve"))], t0=tm - 0.2, cy=360, maxh=200, maxw=1500)
        ta = trig(bid, "ad")
        if t > ta - 0.2:
            quote(ImageDraw.Draw(im, "RGBA"), [330, 560, 1590, 760], "THE AD", "“Last major overhaul: 02/19/2010”", ease((t - ta + 0.2) / 0.4), BB(64))
    else:
        report_slide(im, t, "askseller", (0, 0, 543, 115), [(BX("askseller", "1. The engine"), trig(bid, "compressions"))], t0=tq - 0.3, cy=480, maxh=420, maxw=1500)

def sc_comps(im, t, s0, s1):
    bid = BID["comps"]
    dimbg(im, t, s0, s1, P2)
    header_bar(im, "THE MARKET", "WHERE DOES THIS PRICE SIT?")
    L = "wherecomps"
    cos = [(UNION(BX(L, "FOR SALE NOW"), BX(L, "$125,000")), trig(bid, "Every", 2)),
           (UNION(BX(L, "SOLD, LAST"), BX(L, "$134,900")), trig(bid, "three")),
           (UNION(BX(L, "$125,000"), BX(L, "$310,000")), trig(bid, "lowest"))]
    report_slide(im, t, L, (0, 90, 1102, 490), cos, t0=s0, cy=490, maxh=740, maxw=1700)
    tl = trig(bid, "lowest")
    if t > tl - 0.2: chip_c(ImageDraw.Draw(im, "RGBA"), 900, "THIS ONE ASKS $105,000 · THE LOWEST OF ITS GROUP", f=MB(30))

def sc_sellsit(im, t, s0, s1):
    bid = BID["sellsit"]
    dimbg(im, t, s0, s1, P3)
    header_bar(im, "THE MARKET", "WHAT IS SELLING, WHAT IS SITTING")
    L = "sellsit"
    cos = [(UNION(BX(L, "SELLING"), BX(L, "553")), trig(bid, "fifty")),
           (UNION(BX(L, "SITTING"), BX(L, "986")), trig(bid, "thousand")),
           (UNION(BX(L, "THIS AIRCRAFT"), BX(L, "1,723")), trig(bid, "seventeen")),
           (UNION(BX(L, "Time for sale"), BX(L, "214 days")), trig(bid, "fast"))]
    report_slide(im, t, L, (0, 0, 1102, 520), cos, t0=s0, cy=545, maxh=800, maxw=1700)

def sc_cohort(im, t, s0, s1):
    bid = BID["cohort"]
    dimbg(im, t, s0, s1, P4)
    header_bar(im, "THE MARKET", "IS THIS WAIT NORMAL FOR A LANCE II?")
    L = "tts"
    cos = [((22, 112, 290, 222), trig(bid, "Ten")), ((302, 112, 570, 222), trig(bid, "seventy-five")),
           ((582, 112, 850, 222), trig(bid, "four")), ((861, 112, 1130, 222), trig(bid, "nine"))]
    report_slide(im, t, L, (0, 100, 1152, 232), cos, t0=s0, cy=300, maxh=300, maxw=1700)
    tw = trig(bid, "waited")
    if t > tw - 0.4:
        report_slide(im, t, "howlong", (0, 95, 1102, 205), [((25, 100, 1075, 128), tw), ((25, 136, 1075, 164), trig(bid, "three"))], t0=tw - 0.4, cy=640, maxh=260, maxw=1500)
    tf = trig(bid, "guide")
    d = ImageDraw.Draw(im, "RGBA")
    if t > tf - 0.2: chip_c(d, 880, "FIGURES FOR THE REPORT'S GROUP: PIPER LANCE II ONLY · FEW SALES, A GUIDE", f=MB(26), fill=(15, 42, 63), fg=OFF)

def sc_pricehist(im, t, s0, s1):
    bid = BID["pricehist"]
    dimbg(im, t, s0, s1, P1)
    header_bar(im, "THE LISTING", "HAS THE SELLER MOVED?")
    L = "listhist"
    cos = [(BX(L, "Listed by Valiair"), trig(bid, "May")),
           (UNION(BX(L, "Dec 5, 2026"), BX(L, "Jun 29, 2026"), BX(L, "$145,000", 1)), trig(bid, "cut")),
           (UNION(BX(L, "PRICE SINCE FIRST SEEN"), BX(L, "First seen at")), trig(bid, "fifty-five")),
           (UNION(BX(L, "Dec 5, 2026"), BX(L, "Nov 21, 2026"), BX(L, "$115,000", 1)), trig(bid, "Two"))]
    report_slide(im, t, L, (0, 0, 1152, 595), cos, t0=s0, cy=520, maxh=780, maxw=1700)

def sc_flight(im, t, s0, s1):
    bid = BID["flight"]
    dimbg(im, t, s0, s1, P4)
    header_bar(im, "THE RECORD", "HOW MUCH DOES IT REALLY FLY?")
    report_slide(im, t, "flight", (0, 0, 1152, 160), [((20, 90, 1130, 142), trig(bid, "no"))], t0=s0, cy=300, maxh=260, maxw=1700)
    d = ImageDraw.Draw(im, "RGBA")
    ta = trig(bid, "Either")
    if t > ta - 0.2:
        quote(d, [240, 500, 1680, 700], "THE REPORT CANNOT TELL", "Did it sit, or fly where it could not be followed?", ease((t - ta + 0.2) / 0.4), BB(54))
    tk = trig(bid, "Ask")
    if t > tk - 0.2: chip_c(d, 770, "ASK: WHEN DID IT LAST FLY? HOW WAS THE ENGINE KEPT WHILE IT SAT?", f=MB(28))

def sc_owner(im, t, s0, s1):
    bid = BID["owner"]
    dimbg(im, t, s0, s1, P3)
    header_bar(im, "THE RECORD", "WHO OWNS IT?")
    L = "reg"
    tl = trig(bid, "loan")
    if t < tl - 0.3:
        cos = [(UNION(BX(L, "5", exact=True), BX(L, "owners on record")), trig(bid, "Five")),
               (UNION(BX(L, "Current owner"), BX(L, "Registered to a trustee", 1)), trig(bid, "trustee")),
               (BX(L, "Registered to a trustee", 1), trig(bid, "real"))]
        report_slide(im, t, L, (0, 75, 1152, 570), cos, t0=s0, cy=520, maxh=800, maxw=1700)
    else:
        report_slide(im, t, L, (0, 915, 1152, 1145), [((20, 925, 765, 1140), tl)], t0=tl - 0.3, cy=470, maxh=600, maxw=1700)
        tt = trig(bid, "title")
        if t > tt - 0.2: chip_c(ImageDraw.Draw(im, "RGBA"), 880, "NOT A TITLE SEARCH", f=MB(28))

def sc_seller(im, t, s0, s1):
    bid = BID["seller"]
    dimbg(im, t, s0, s1, P2)
    header_bar(im, "THE SELLER", "WHO ARE YOU DEALING WITH?")
    L = "seller"
    tb = trig(bid, "Before")
    if t < tb - 0.3:
        cos = [((20, 140, 300, 168), trig(bid, "small")), ((18, 1190, 1130, 1240), trig(bid, "only")),
               (UNION(BX(L, "Price cuts on current"), BX(L, "100%")), trig(bid, "every")),
               (UNION(BX(L, "Typical sale, all"), BX(L, "23 days")), trig(bid, "typical")),
               ((770, 1120, 1125, 1172), trig(bid, "nine"))]
        y_top = 1090 if t > trig(bid, "only") - 0.3 else 100
        if t < trig(bid, "only") - 0.3:
            report_slide(im, t, L, (0, 95, 1152, 290), cos[:1], t0=s0, cy=420, maxh=400, maxw=1700)
        elif t < trig(bid, "cut") - 0.3:
            report_slide(im, t, L, (0, 1085, 1152, 1245), cos[1:2], t0=trig(bid, "only") - 0.3, cy=460, maxh=330, maxw=1700)
        else:
            report_slide(im, t, L, (584, 530, 1132, 755), cos[2:4], t0=trig(bid, "cut") - 0.3, cy=360, maxh=420, maxw=1100)
            if t > trig(bid, "nine") - 0.4:
                report_slide(im, t, L, (0, 1085, 1152, 1180), cos[4:], t0=trig(bid, "nine") - 0.4, cy=760, maxh=200, maxw=1700)
    else:
        report_slide(im, t, "before", (0, 95, 1152, 220), [(BX("before", "They cut the price"), trig(bid, "says"))], t0=tb - 0.3, cy=500, maxh=420, maxw=1700)

def sc_safety(im, t, s0, s1):
    bid = BID["safety"]
    dimbg(im, t, s0, s1, P4)
    header_bar(im, "THE RECORD", "MANDATORY SAFETY FIXES")
    cos = [(UNION(BX(SM, "CRITICAL ITEMS"), BX(SM, "4 depend on installed")), trig(bid, "sixteen")),
           (UNION(BX(SM, "SERVICE REPORTS"), BX(SM, "This aircraft: 0")), trig(bid, "No"))]
    report_slide(im, t, SM, (100, 370, 1260, 470), cos, t0=s0, cy=380, maxh=330, maxw=1700)
    tl = trig(bid, "logbooks", 1)
    if t > tl - 0.2: chip_c(ImageDraw.Draw(im, "RGBA"), 700, "ASK TO SEE EACH ONE SIGNED OFF IN THE LOGBOOKS", f=MB(32))

def sc_opcost(im, t, s0, s1):
    bid = BID["opcost"]
    dimbg(im, t, s0, s1, P1)
    header_bar(im, "THE COST", "WHAT WILL IT COST TO KEEP?")
    tw = trig(bid, "cost", 2)
    if t < tw - 0.3:
        L = "opcost"
        cos = [(UNION(BX(L, "Total Annual Cost"), BX(L, "$32,903")), trig(bid, "thirty-three")),
               (UNION(BX(L, "Cost per Flight Hour"), BX(L, "$274/hr")), trig(bid, "seventy-five")),
               (UNION(BX(L, "Engine Overhaul Accrual"), BX(L, "$4,200")), trig(bid, "aside"))]
        report_slide(im, t, L, (0, 0, 1152, 520), cos, t0=s0, cy=500, maxh=740, maxw=1500)
    else:
        report_slide(im, t, "cpm", (16, 452, 560, 508), [((22, 460, 554, 502), trig(bid, "overhaul", 2))], t0=tw - 0.3, cy=400, maxh=200, maxw=1500)
        tn = trig(bid, "now")
        if t > tn - 0.3: chip_c(ImageDraw.Draw(im, "RGBA"), 600, "THE OVERHAUL BILL IS DUE NOW, NOT LATER", f=MB(34))

def sc_offer(im, t, s0, s1):
    bid = BID["offer"]
    dimbg(im, t, s0, s1, P2, dark=0.88)
    header_bar(im, "STEP 3", "WHAT TO OFFER · FROM THE REPORT")
    d = ImageDraw.Draw(im, "RGBA")
    rows = [("ASKING PRICE", "$105,000", OFF, trig(bid, "asking")),
            ("MOST A BUYER SHOULD PAY (REPORT)", "$98,600", CYAN, trig(bid, "most")),
            ("LOW OPENING OFFER (REPORT)", "$91,800", CYAN, trig(bid, "low"))]
    panel(d, [110, 150, 1000, 560])
    for i, (lab, val, col, ts) in enumerate(rows):
        q = ease((t - ts + 0.2) / 0.4)
        if q <= 0: continue
        y = 215 + i * 125
        d.text((150, y), lab, font=MB(24), fill=(*GREY, int(255 * q)), anchor="lm")
        d.text((150, y + 50), val, font=MB(64), fill=(*col, int(255 * q)), anchor="lm")
    facts = [("214 days for sale · typical sale 75", trig(bid, "waited")),
             ("4 price cuts · −$55,000 since May", trig(bid, "four")),
             ("Dealer cuts the price on every listing", trig(bid, "every")),
             ("Engine: about 77 h to overhaul", trig(bid, "pre-buy"))]
    panel(d, [1040, 150, 1810, 560])
    d.text((1080, 200), "WHY THE PRICE MAY MOVE", font=MB(24), fill=CYAN, anchor="lm")
    for i, (txt, ts) in enumerate(facts):
        q = ease((t - ts + 0.2) / 0.4)
        if q > 0: d.text((1080, 265 + i * 72), "· " + txt, font=BS(36), fill=(*OFF, int(255 * q)), anchor="lm")
    ts = trig(bid, "So")
    if t > ts - 0.2:
        q = ease((t - ts + 0.2) / 0.5); panel(d, [110, 600, 1810, 790])
        d.text((W / 2, 650), "AN OPENING NEAR THE REPORT'S LOW OFFER, ABOUT $92,000, IS SUPPORTED BY THE REPORT", font=BS(46), fill=(*CYAN, int(255 * q)), anchor="mm")
        tp = trig(bid, "If")
        if t > tp - 0.2:
            q2 = ease((t - tp + 0.2) / 0.4)
            d.text((W / 2, 725), "IF THE PRE-BUY SAYS OVERHAUL NOW: PRICE FROM THE REPORT'S NEEDS-WORK FIGURE, $69,000", font=MB(26), fill=(*OFF, int(255 * q2)), anchor="mm")
    tn = trig(bid, "advice")
    if t > tn - 1.5: chip_c(d, 830, "WHAT THE REPORT SUPPORTS · NOT ADVICE", f=MB(26), fill=(15, 42, 63), fg=OFF)

def sc_verdict(im, t, s0, s1):
    bid = BID["verdict"]
    im.paste(kb(photo_bg(P3, dark=0.5), (t - s0) / (s1 - s0), 1.0, 1.08))
    d = ImageDraw.Draw(im, "RGBA"); rep_label(im, REP); d.rectangle([0, 0, W, H], fill=(8, 16, 26, 110))
    header_bar(im, "VERDICT", "WHO IS THIS AIRPLANE RIGHT FOR?")
    panel(d, [220, 200, 1700, 760])
    items = [("ok", "A six-seat Lance for a buyer planning an overhaul anyway", trig(bid, "buyer")),
             ("ok", "That buyer chooses the shop and the engine", trig(bid, "choose")),
             ("no", "Not for flying for years without a big bill", trig(bid, "not")),
             ("arr", "Check: the engine · the last flight · who signs the sale", trig(bid, "Check"))]
    for i, (m, txt, ts) in enumerate(items):
        if t > ts - 0.2: bullet(d, 280, 290 + i * 120, txt, BS(46), mark=m)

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
    elif sys.argv[1] == "beat":
        for bid, sc, s0, s1 in SC: print(bid, sc, round(s0, 2), round(s1, 2))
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
