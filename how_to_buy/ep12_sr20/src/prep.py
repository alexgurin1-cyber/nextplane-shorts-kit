"""Assemble /tmp/htb_sr20/cap: element captures (2x) + extras + clip captures, with one sections.json of text boxes (CSS px)."""
import json, shutil, os
R = "/tmp/htb_sr20"; C = f"{R}/cap"; os.makedirs(C, exist_ok=True)
S = {}
for sub in ("el", "ex", "cl"):
    X = json.load(open(f"{R}/{sub}/sections.json"))
    for k, v in X.items():
        if k in ("price", "records"): continue  # heading-only captures; the 'summary' clip covers them
        shutil.copy(f"{R}/{sub}/{k}.png", f"{C}/{k}.png"); S[k] = v
json.dump(S, open(f"{C}/sections.json", "w")); print("ok", len(S), sorted(S))
