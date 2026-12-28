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
# Masking (Alex): owner names (people, LLCs, corporations), seller names, phone numbers, addresses/cities,
# data-source labels and fine print.
NAMES = ("37PB INC", "37pb Inc", "John Yerke", "Listed by John Yerke", "Seattle", "Located in Auburn", "Auburn")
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
                ((259, 520, 870, 539), "For: No accident record, long ownership. Against: Engine time, critical maintenance item.")],
           "listhist": [(BX("listhist", "Listed by John Yerke"), "Listed privately")],
           "sellertop": [((392, 167, 600, 188), "Located in Washington")]}
EXTRA_BLUR = {SM: name_boxes(SM, 200) + [tight(SM, "Federal accident database", 170), tight(SM, "Registration address", 140), tight(SM, "Washington", 90),
                                     tight(SM, "FAA document index", 130), tight(SM, "Deregistration file", 120)] + BXS(SM, "Records searched"),
              "listhist": BXS("listhist", "NextPlane began tracking", "An ad that disappears"),
              "before": BXS("before", "see Who's Selling", "FAA registration valid"),
              "reg": name_boxes("reg", 200) + BXS("reg", "Built from FAA", "No security conveyance indexed in", "Derived from the FAA", "Repossession (REP)", "A dereg_removed"),
              "competes": BXS("competes", "1972 · Washington"),
              "lineby": [], "opcost": BXS("opcost", "Region:"),
              "flight": []}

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
REP = "REPRESENTATIVE PHOTO · CESSNA 210 CENTURION · NOT THE AIRCRAFT FOR SALE"
P1, P2, P3 = "c210-0b.jpg", "c210-1b.jpg", "c210-2b.jpg"
P4 = P1
def dimbg(im, t, s0, s1, ph=P3, blur=14, dark=0.84):
    im.paste(kb(photo_bg(ph, blur=blur, dark=dark), (t - s0) / max(s1 - s0, 1)))

def sc_title(im, t, s0, s1):
    bid = BID["title"]
    tt = trig(bid, "This", 2)
    if t < tt - 0.2:
        im.paste(kb(photo_bg(P1, blur=0, dark=0.55), (t - s0) / (tt - s0), 1.0, 1.06))
        d = ImageDraw.Draw(im, "RGBA"); rep_label(im, REP)
        p0 = ease((t - s0) / 0.35)
        d.text((W / 2, 230), "CESSNA TURBO CENTURION (T210L) · $199,000", font=BB(88), fill=(*OFF, int(255 * p0)), anchor="mm")
        th = s0 + 0.3
        if t > th - 0.1:
            big_line(d, 370, "IS THAT THE RIGHT PRICE?", BB(118), CYAN, (t - th + 0.1) / 0.4)
        tn = trig(bid, "NextPlane's")
        if t > tn - 0.2:
            report_slide(im, t, SM, (96, 72, 960, 186), [(UNION(BX(SM, "VALUE", exact=True), BX(SM, "Adjusted for hours")), trig(bid, "seventy-two"))],
                         t0=tn - 0.2, cy=640, maxh=230, maxw=1500)
            if t > trig(bid, "seventy-two") - 0.1:
                chip_c(ImageDraw.Draw(im, "RGBA"), 800, "ASKING $199,000 · REPORT VALUE $172,300 · $26,700 ABOVE", f=MB(30))
    else:
        im.paste(kb(photo_bg(P1, dark=0.35), (t - s0) / (s1 - s0), 1.0, 1.08))
        d = ImageDraw.Draw(im, "RGBA"); d.rectangle([0, 0, W, H], fill=(8, 16, 26, 120))
        p = ease((t - tt) / 0.8)
        d.text((W / 2, 380), "HOW TO BUY A", font=BB(90), fill=(*OFF, int(255 * p)), anchor="mm")
        d.text((W / 2, 505), "CESSNA 210", font=BB(170), fill=(*CYAN, int(255 * p)), anchor="mm")
        d.text((W / 2, 645), "ONE REAL AIRPLANE FOR SALE · ONE REAL REPORT · WHAT TO OFFER", font=MB(30), fill=(*OFF, int(220 * p)), anchor="mm")
        rep_label(im, REP)

# ---------- product demo: the lookup ----------
LK = f"{ROOT}/lookup"
LBLUR = {"home": [], "report": [(1131, 436, 1300, 457), (783, 614, 890, 643), (783, 645, 920, 666), (783, 667, 860, 686), (1479, 645, 1550, 666),
                                (1131, 781, 1268, 802), (1131, 802, 1245, 823), (420, 1022, 1650, 1045)]}
LRELAB = {"home": [((1296, 827, 1475, 853), "Accident record", 19)],
          "report": [((1129, 364, 1300, 385), "ACCIDENT RECORD", 15), ((1477, 721, 1700, 742), "MODEL-WIDE SERVICE PROBLEMS", 15),
                     ((619, 891, 1345, 913), "For: No accident record, long ownership. Against: Engine time, critical maintenance item.", 15)]}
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
        k = min(4, int((t - tty) / 0.35)); name, kind = (f"l1_type_{k}.png" if t - tty < 1.9 else "l2_typed.png"), "home"
    else: name, kind = "l4_report.png", "report"
    sim = lk_img(name, kind); x, y = 160, 130
    d = ImageDraw.Draw(im, "RGBA"); d.rounded_rectangle([x - 4, y - 4, x + 1604, y + 904], radius=8, outline=(*CYAN, 160), width=3)
    im.paste(sim, (x, y))
    d = ImageDraw.Draw(im, "RGBA")
    sc = 1600 / 1920
    if kind == "home" and t > tty - 0.3:
        d.rounded_rectangle([x + 438 * sc, y + 736 * sc, x + 1060 * sc, y + 806 * sc], radius=8, outline=CYAN, width=5)
    if kind == "report":
        d.rounded_rectangle([x + 420 * sc, y + 350 * sc, x + 1808 * sc, y + 492 * sc], radius=8, outline=(*CYAN, 220), width=4)
    tc = trig(bid, "costs")
    if t > tc: chip(d, 1360, 880, "$29 PER AIRPLANE", f=MB(30))

def sc_gen(im, t, s0, s1):
    bid = BID["gen"]
    dimbg(im, t, s0, s1, P3)
    header_bar(im, "FIRST", "WHICH 210 IS THIS?")
    d = ImageDraw.Draw(im, "RGBA")
    panel(d, [60, 150, 1860, 360])
    steps = [("210", "1960 · RETRACTABLE GEAR", s0 + 0.3), ("210G", "1967 · NO WING STRUTS", trig(bid, "sixty-seven")),
             ("T210", "TURBOCHARGED", trig(bid, "turbocharged")), ("T210L", "1972–76 · THIS ONE", trig(bid, "L,")),
             ("210M · 210N · P210", "LATER · P210 PRESSURIZED", trig(bid, "Later"))]
    for i, (a, b2, ts) in enumerate(steps):
        q = ease((t - ts + 0.2) / 0.4)
        if q <= 0: continue
        cx = 220 + i * 370; col = CYAN if i == 3 else OFF
        d.text((cx, 225), a, font=BB(58 if i < 4 else 44), fill=(*col, int(255 * q)), anchor="mm")
        d.text((cx, 295), b2, font=MB(19), fill=(*GREY, int(255 * q)), anchor="mm")
        if i:
            ax = cx - 185; d.line([(ax - 16, 250), (ax + 16, 250)], fill=(*GREY, int(255 * q)), width=5)
            d.line([(ax + 4, 239), (ax + 16, 250), (ax + 4, 261)], fill=(*GREY, int(255 * q)), width=5)
    te = trig(bid, "compares")
    if t > te - 0.3:
        report_slide(im, t, V, (40, 120, 1110, 165), [(BX(V, "ESTIMATE FROM LIMITED"), te)], t0=te - 0.3, cy=500, maxh=120, maxw=1500)
        report_slide(im, t, V, (20, 518, 1140, 590), [(BX(V, "Cessna T210L aircraft, model years"), trig(bid, "only"))], t0=te - 0.1, cy=640, maxh=150, maxw=1500)
    tg = trig(bid, "every")
    if t > tg - 0.2:
        panel(d := ImageDraw.Draw(im, "RGBA"), [330, 760, 1590, 905]); d.text((960, 805), "EVERY MARKET NUMBER IN THIS EPISODE", font=MB(26), fill=GREY, anchor="mm")
        d.text((960, 862), "CESSNA TURBO 210L ONLY · THE REPORT'S COMPARISON GROUP", font=BB(50), fill=CYAN, anchor="mm")

def sc_pick(im, t, s0, s1):
    bid = BID["pick"]
    im.paste(kb(photo_bg(P2, dark=0.45), (t - s0) / (s1 - s0), 1.0, 1.08))
    d = ImageDraw.Draw(im, "RGBA"); rep_label(im, REP)
    d.rectangle([0, 0, W, H], fill=(8, 16, 26, 120))
    p = (t - s0 - 0.3) / 1.2
    d.text((W / 2, 230), count(199000, p), font=MB(150), fill=WHITE, anchor="mm")
    d.text((W / 2, 345), "N37PB · CESSNA T210L TURBO CENTURION · PRIVATE SELLER · WASHINGTON", font=MB(28), fill=CYAN, anchor="mm")
    if t > trig(bid, "ad") - 0.3: chip_c(d, 400, "THE AD: 1973 · FEDERAL RECORD: BUILT DECEMBER 1972", f=MB(28), fill=(15, 42, 63), fg=OFF)
    if t > trig(bid, "airframe") - 0.4: chip_c(d, 470, "6,571 HOURS ON THE AIRFRAME", f=MB(28))
    if t > trig(bid, "panel") - 0.2: chip_c(d, 540, "GARMIN GTN 750Xi · GARMIN G5 · S-TEC 55X AUTOPILOT (PER THE AD)", f=MB(28), fill=(15, 42, 63), fg=OFF)
    if t > trig(bid, "ice") - 0.2: chip_c(d, 610, "WING ICE PROTECTION (TKS, PER THE AD)", f=MB(28), fill=(15, 42, 63), fg=OFF)
    ta = trig(bid, "engine")
    if t > ta - 0.2:
        q = ease((t - ta + 0.2) / 0.5)
        quote(d, [330, 690, 1590, 880], "THE AD, ON THE ENGINE", "2,628 hours since factory rebuild (SFRM)", q, BB(60))

def sc_header(im, t, s0, s1):
    bid = BID["header"]
    dimbg(im, t, s0, s1, P2)
    header_bar(im, "STEP 1", "THE SUMMARY · PRICE AND RECORD")
    cos = [(UNION(BX(SM, "ASKING PRICE"), BX(SM, "$26,700 above")), trig(bid, "asking")),
           (UNION(BX(SM, "VALUE", exact=True), BX(SM, "Adjusted for hours")), trig(bid, "value")),
           (UNION(BX(SM, "NTSB DAMAGE"), BX(SM, "Matched by serial")), trig(bid, "accident")),
           (UNION(BX(SM, "LAST SOLD"), BX(SM, "28.4 yrs, same")), trig(bid, "same")),
           (UNION(BX(SM, "INVESTMENT GRADE"), BX(SM, "Above average (beta)")), trig(bid, "grade")),
           ((255, 515, 875, 540), trig(bid, "against"))]
    report_slide(im, t, SM, (90, 20, 1260, 615), cos, t0=s0, cy=560, maxh=820, maxw=1700)

def sc_value(im, t, s0, s1):
    bid = BID["value"]
    dimbg(im, t, s0, s1, P3)
    header_bar(im, "STEP 2", "IS THE PRICE RIGHT? · THE VALUATION")
    cos = [(BX(V, "$172,300", 1), trig(bid, "worth")), (BX(V, "$165,000"), trig(bid, "low")),
           (BX(V, "$172,300", 2), trig(bid, "most")), (UNION(BX(V, "$199,000"), BX(V, "$26,700 more")), trig(bid, "twenty-seven"))]
    report_slide(im, t, V, (26, 110, 1127, 500), cos, t0=s0, cy=470, maxh=700, maxw=1700)
    tg = trig(bid, "fifteen")
    if t > tg - 0.2: chip_c(ImageDraw.Draw(im, "RGBA"), 880, "ASK $199,000 · MOST A BUYER SHOULD PAY $172,300 · 15.5% ABOVE", f=MB(30))

def sc_needs(im, t, s0, s1):
    bid = BID["needs"]
    dimbg(im, t, s0, s1, P1)
    header_bar(im, "STEP 2", "THE SAME AIRPLANE, PRICED THREE WAYS")
    cos = [(UNION(BX(V, "Fresh engine"), BX(V, "$190,500", 1)), trig(bid, "everything")),
           (UNION(BX(V, "Its own hours"), BX(V, "$172,300", 3)), trig(bid, "advertised")),
           (UNION(BX(V, "Engine at overhaul"), BX(V, "$154,000", 1)), trig(bid, "needs"))]
    report_slide(im, t, V, (575, 160, 1120, 395), cos, t0=s0, cy=460, maxh=620, maxw=1450)
    tl = trig(bid, "sits")
    if t > tl - 0.3: chip_c(ImageDraw.Draw(im, "RGBA"), 860, "ASKING $199,000 · ABOVE THE “EVERYTHING RIGHT” FIGURE, $190,500", f=MB(30))

def sc_lineby(im, t, s0, s1):
    bid = BID["lineby"]
    dimbg(im, t, s0, s1, P2)
    header_bar(im, "STEP 2", "WHY THAT VALUE? · LINE BY LINE")
    L = "lineby"
    cos = [((30, 105, 1072, 166), trig(bid, "forty")),
           ((30, 172, 1072, 233), trig(bid, "fifty-two")),
           ((30, 239, 1072, 300), trig(bid, "eleven"))]
    report_slide(im, t, L, (20, 20, 1082, 375), cos, t0=s0, cy=500, maxh=740, maxw=1700)
    te = trig(bid, "twenty-six")
    if t > te - 0.2: chip_c(ImageDraw.Draw(im, "RGBA"), 900, "ENGINE: 2,628 HOURS AGAINST 538 TYPICAL · −$51,800", f=MB(30))

def sc_engine(im, t, s0, s1):
    bid = BID["engine"]
    dimbg(im, t, s0, s1, P1, blur=16)
    header_bar(im, "THE ENGINE", "HOW WORRIED SHOULD YOU BE?")
    tq = trig(bid, "first")
    if t < tq - 0.3:
        report_slide(im, t, "grade", (55, 236, 560, 286), [((62, 241, 540, 281), trig(bid, "past"))], t0=s0, cy=330, maxh=170, maxw=1500)
        tp = trig(bid, "private")
        if t > tp - 0.2:
            d = ImageDraw.Draw(im, "RGBA"); q = ease((t - tp + 0.2) / 0.4); panel(d, [300, 520, 1620, 720])
            d.text((W / 2, 580), "FOR A PRIVATE OWNER, THE OVERHAUL TIME IS", font=MB(26), fill=(*GREY, int(255 * q)), anchor="mm")
            d.text((W / 2, 655), "A RECOMMENDATION, NOT A LEGAL LIMIT", font=BB(70), fill=(*CYAN, int(255 * q)), anchor="mm")
        tb = trig(bid, "buyer")
        if t > tb - 0.2: chip_c(ImageDraw.Draw(im, "RGBA"), 780, "BUT THE BUYER PAYS FOR IT EITHER WAY", f=MB(30))
    else:
        report_slide(im, t, "askseller", (0, 0, 543, 115), [(BX("askseller", "1. The engine"), trig(bid, "compressions"))], t0=tq - 0.3, cy=480, maxh=420, maxw=1500)

def sc_comps(im, t, s0, s1):
    bid = BID["comps"]
    dimbg(im, t, s0, s1, P2)
    header_bar(im, "THE MARKET", "WHERE DOES THIS PRICE SIT?")
    L = "wherecomps"
    cos = [(UNION(BX(L, "SOLD, LAST"), BX(L, "$174,000")), trig(bid, "Five")),
           (UNION(BX(L, "$174,000"), BX(L, "$295,000")), trig(bid, "ran")),
           ((800, 196, 1075, 330), trig(bid, "airframe"))]
    report_slide(im, t, L, (0, 90, 1102, 440), cos, t0=s0, cy=480, maxh=720, maxw=1700)
    tl = trig(bid, "younger")
    if t > tl - 0.2: chip_c(ImageDraw.Draw(im, "RGBA"), 900, "HOURS SHOWN ARE AIRFRAME HOURS · MOST HAD MUCH YOUNGER ENGINES", f=MB(26), fill=(15, 42, 63), fg=OFF)

def sc_competes(im, t, s0, s1):
    bid = BID["competes"]
    dimbg(im, t, s0, s1, P3)
    header_bar(im, "THE MARKET", "THE AIRPLANE IT COMPETES WITH")
    L = "competes"
    cos = [(BX(L, "$225,000"), trig(bid, "twenty-five")), (BX(L, "115 h"), trig(bid, "fifteen")),
           (BX(L, "$176,100"), trig(bid, "seventy-six")), (UNION(BX(L, "$199,000"), BX(L, "$172,300")), trig(bid, "Close"))]
    report_slide(im, t, L, (20, 20, 1082, 320), cos, t0=s0, cy=480, maxh=700, maxw=1700)

def sc_sellsit(im, t, s0, s1):
    bid = BID["sellsit"]
    dimbg(im, t, s0, s1, P1)
    header_bar(im, "THE MARKET", "WHAT IS SELLING, WHAT IS SITTING")
    L = "sellsit"
    cos = [(UNION(BX(L, "SELLING"), BX(L, "478")), trig(bid, "eighty")),
           (UNION(BX(L, "SITTING"), BX(L, "None over 120")), trig(bid, "None")),
           (UNION(BX(L, "Time for sale"), BX(L, "144 days")), trig(bid, "forty-four")),
           (UNION(BX(L, "THIS AIRCRAFT"), BX(L, "2,628")), trig(bid, "engine", 2))]
    report_slide(im, t, L, (20, 20, 1082, 520), cos, t0=s0, cy=520, maxh=780, maxw=1700)

def sc_cohort(im, t, s0, s1):
    bid = BID["cohort"]
    dimbg(im, t, s0, s1, P2)
    header_bar(im, "THE MARKET", "IS THIS WAIT NORMAL FOR A TURBO 210L?")
    cos = [(UNION(BX(V, "99 days"), BX(V, "typical time to sell")), trig(bid, "ninety-nine")),
           (UNION(BX(V, "2 in 3"), BX(V, "cut the price first")), trig(bid, "Two")),
           (UNION(BX(V, "16.2%"), BX(V, "average cut", 1)), trig(bid, "sixteen"))]
    report_slide(im, t, V, (25, 610, 1127, 810), cos, t0=s0, cy=300, maxh=330, maxw=1600)
    tw = trig(bid, "This", 2)
    if t > tw - 0.4:
        report_slide(im, t, "howlong", (20, 95, 1082, 205), [((25, 100, 1075, 132), trig(bid, "forty-four"))], t0=tw - 0.4, cy=660, maxh=240, maxw=1500)
    tf = trig(bid, "guide")
    d = ImageDraw.Draw(im, "RGBA")
    if t > tf - 0.2: chip_c(d, 890, "FIGURES FOR THE REPORT'S GROUP: TURBO 210L ONLY · FEW SALES, A GUIDE", f=MB(26), fill=(15, 42, 63), fg=OFF)

def sc_pricehist(im, t, s0, s1):
    bid = BID["pricehist"]
    dimbg(im, t, s0, s1, P3)
    header_bar(im, "THE LISTING", "HAS THE SELLER MOVED?")
    L = "listhist"
    cos = [(UNION(BX(L, "Aug 5, 2026"), BX(L, "$210,000", 1)), trig(bid, "August")),
           (UNION(BX(L, "Dec 9, 2026"), BX(L, "$205,000", 1)), trig(bid, "ninth")),
           (UNION(BX(L, "Dec 21, 2026"), BX(L, "$199,000", 2)), trig(bid, "twenty-first")),
           (UNION(BX(L, "PRICE SINCE FIRST SEEN"), BX(L, "First seen at")), trig(bid, "eleven"))]
    report_slide(im, t, L, (0, 0, 1152, 560), cos, t0=s0, cy=520, maxh=780, maxw=1700)

def sc_flight(im, t, s0, s1):
    bid = BID["flight"]
    dimbg(im, t, s0, s1, P1)
    header_bar(im, "THE RECORD", "HOW MUCH DOES IT REALLY FLY?")
    report_slide(im, t, "flight", (0, 0, 1152, 190), [((22, 95, 160, 182), trig(bid, "Eighty-eight")), ((945, 90, 1135, 180), trig(bid, "trips"))],
                 t0=s0, cy=300, maxh=300, maxw=1700)
    tq = trig(bid, "last")
    if t > tq - 0.4:
        report_slide(im, t, "fl_period", (0, 0, 1102, 222), [((12, 40, 1080, 68), trig(bid, "five")), ((12, 188, 1080, 216), tq)], t0=tq - 0.4, cy=680, maxh=320, maxw=1500)
    tg = trig(bid, "Regular")
    if t > tg - 0.2 and t < tq - 0.4: chip_c(ImageDraw.Draw(im, "RGBA"), 620, "88 TRACKED FLIGHTS IN 24 MONTHS · ABOUT 30 HOURS A YEAR", f=MB(30))

def sc_owner(im, t, s0, s1):
    bid = BID["owner"]
    dimbg(im, t, s0, s1, P3)
    header_bar(im, "THE RECORD", "WHO OWNS IT?")
    L = "reg"
    tb, tl = trig(bid, "Before"), trig(bid, "loan")
    if t < tb - 0.3:
        cos = [(UNION(BX(L, "OWNER TYPE"), BX(L, "Corporation", 1)), trig(bid, "corporation")),
               (UNION(BX(L, "CERTIFICATE DATE"), BX(L, "Jul 24, 1998", 1)), trig(bid, "ninety-eight"))]
        report_slide(im, t, L, (0, 75, 1152, 230), cos, t0=s0, cy=440, maxh=420, maxw=1700)
        tp = trig(bid, "person")
        if t > tp - 0.2: chip_c(ImageDraw.Draw(im, "RGBA"), 760, "THE AD IS PLACED BY A PERSON · THE RECORD SHOWS A CORPORATION", f=MB(28))
    elif t < tl - 0.3:
        report_slide(im, t, "before", (0, 0, 1152, 215), [(BX("before", "Verify the registered"), trig(bid, "confirm"))], t0=tb - 0.3, cy=480, maxh=420, maxw=1700)
    else:
        report_slide(im, t, L, (20, 540, 1132, 745), [((30, 545, 750, 740), tl)], t0=tl - 0.3, cy=460, maxh=560, maxw=1700)
        tt = trig(bid, "title")
        if t > tt - 0.2: chip_c(ImageDraw.Draw(im, "RGBA"), 880, "NOT A TITLE SEARCH", f=MB(28))

def sc_private(im, t, s0, s1):
    bid = BID["private"]
    dimbg(im, t, s0, s1, P2)
    header_bar(im, "THE SELLER", "WHO ARE YOU DEALING WITH?")
    report_slide(im, t, "sellertop", (365, 100, 1492, 268), [((385, 142, 1470, 168), trig(bid, "private"))], t0=s0, cy=270, maxh=260, maxw=1500)
    tb = trig(bid, "Before")
    if t > tb - 0.4:
        cos = [(BX("before", "Use a title search"), trig(bid, "title")), (BX("before", "Budget for"), trig(bid, "budget")),
               (BX("before", "Asking is above"), trig(bid, "notes"))]
        report_slide(im, t, "before", (0, 115, 1152, 215), cos, t0=tb - 0.4, cy=680, maxh=300, maxw=1700)

def sc_safety(im, t, s0, s1):
    bid = BID["safety"]
    dimbg(im, t, s0, s1, P1)
    header_bar(im, "THE RECORD", "MANDATORY SAFETY FIXES")
    cos = [(UNION(BX(SM, "CRITICAL ITEMS"), BX(SM, "15 applicable")), trig(bid, "fifteen")),
           (UNION(BX(SM, "SERVICE REPORTS"), BX(SM, "This aircraft: 0")), trig(bid, "No"))]
    report_slide(im, t, SM, (100, 370, 1260, 470), cos, t0=s0, cy=380, maxh=330, maxw=1700)
    tl = trig(bid, "logbooks", 1)
    if t > tl - 0.2: chip_c(ImageDraw.Draw(im, "RGBA"), 700, "ASK TO SEE EACH ONE SIGNED OFF IN THE LOGBOOKS", f=MB(32))

def sc_opcost(im, t, s0, s1):
    bid = BID["opcost"]
    dimbg(im, t, s0, s1, P3)
    header_bar(im, "THE COST", "WHAT WILL IT COST TO KEEP?")
    tw = trig(bid, "cost", 2)
    if t < tw - 0.3:
        L = "opcost"
        cos = [(UNION(BX(L, "Total Annual Cost"), BX(L, "$32,248")), trig(bid, "thirty-two")),
               (UNION(BX(L, "Cost per Flight Hour"), BX(L, "$269/hr")), trig(bid, "seventy"))]
        report_slide(im, t, L, (0, 0, 1152, 520), cos, t0=s0, cy=520, maxh=800, maxw=1700)
    else:
        report_slide(im, t, "cpm", (20, 460, 520, 504), [((26, 464, 512, 500), trig(bid, "overhaul"))], t0=tw - 0.3, cy=400, maxh=160, maxw=1500)
        tn = trig(bid, "now")
        if t > tn - 0.3: chip_c(ImageDraw.Draw(im, "RGBA"), 600, "THE OVERHAUL MONEY IS DUE NOW, NOT LATER", f=MB(34))

def sc_offer(im, t, s0, s1):
    bid = BID["offer"]
    dimbg(im, t, s0, s1, P2, dark=0.88)
    header_bar(im, "STEP 3", "WHAT TO OFFER · FROM THE REPORT")
    d = ImageDraw.Draw(im, "RGBA")
    rows = [("ASKING PRICE", "$199,000", OFF, trig(bid, "asking")),
            ("MOST A BUYER SHOULD PAY (REPORT)", "$172,300", CYAN, trig(bid, "most")),
            ("LOW OPENING OFFER (REPORT)", "$165,000", CYAN, trig(bid, "low"))]
    panel(d, [110, 150, 1000, 560])
    for i, (lab, val, col, ts) in enumerate(rows):
        q = ease((t - ts + 0.2) / 0.4)
        if q <= 0: continue
        y = 215 + i * 125
        d.text((150, y), lab, font=MB(24), fill=(*GREY, int(255 * q)), anchor="lm")
        d.text((150, y + 50), val, font=MB(64), fill=(*col, int(255 * q)), anchor="lm")
    facts = [("Ask is above “everything right”, $190,500", trig(bid, "everything")),
             ("144 days · longest of its group", trig(bid, "waited")),
             ("2 cuts in December · −$11,000", trig(bid, "cut")),
             ("Ice protection: no row in the value", trig(bid, "protection"))]
    panel(d, [1040, 150, 1810, 560])
    d.text((1080, 200), "WHY THE PRICE MAY MOVE", font=MB(24), fill=CYAN, anchor="lm")
    for i, (txt, ts) in enumerate(facts):
        q = ease((t - ts + 0.2) / 0.4)
        if q > 0: d.text((1080, 265 + i * 72), "· " + txt, font=BS(34), fill=(*(OFF if i < 3 else CYAN), int(255 * q)), anchor="lm")
    ts = trig(bid, "So")
    if t > ts - 0.2:
        q = ease((t - ts + 0.2) / 0.5); panel(d, [110, 600, 1810, 790])
        d.text((W / 2, 650), "AN OPENING NEAR THE REPORT'S LOW OFFER, $165,000, IS SUPPORTED BY THE REPORT", font=BS(46), fill=(*CYAN, int(255 * q)), anchor="mm")
        tp = trig(bid, "One")
        if t > tp - 0.2:
            q2 = ease((t - tp + 0.2) / 0.4)
            d.text((W / 2, 725), "THE AD LISTS WING ICE PROTECTION · THE LINE BY LINE HAS NO ROW FOR IT · EXPECT THE SELLER TO RAISE IT", font=MB(24), fill=(*OFF, int(255 * q2)), anchor="mm")
    tn = trig(bid, "advice")
    if t > tn - 1.5: chip_c(d, 830, "WHAT THE REPORT SUPPORTS · NOT ADVICE", f=MB(26), fill=(15, 42, 63), fg=OFF)

def sc_verdict(im, t, s0, s1):
    bid = BID["verdict"]
    im.paste(kb(photo_bg(P1, dark=0.5), (t - s0) / (s1 - s0), 1.0, 1.08))
    d = ImageDraw.Draw(im, "RGBA"); rep_label(im, REP); d.rectangle([0, 0, W, H], fill=(8, 16, 26, 110))
    header_bar(im, "VERDICT", "WHO IS THIS AIRPLANE RIGHT FOR?")
    panel(d, [200, 200, 1720, 760])
    items = [("ok", "A turbo six-seater with a modern panel and ice protection", trig(bid, "buyer")),
             ("ok", "For a buyer who plans for an engine overhaul soon", trig(bid, "plans")),
             ("no", "Not for a buyer who wants to avoid a big engine bill", trig(bid, "not")),
             ("arr", "Check: the engine · the owner on the record · the logbooks", trig(bid, "Check"))]
    for i, (m, txt, ts) in enumerate(items):
        if t > ts - 0.2: bullet(d, 260, 290 + i * 120, txt, BS(44), mark=m)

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
