import os,sys
from playwright.sync_api import sync_playwright
B="https://nextplane.us"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
    pg=b.new_page(viewport={"width":1600,"height":900})
    pg.goto(B+"/signin",wait_until="networkidle",timeout=90000)
    pg.fill("input[type=email]",os.environ["NEXTPLANE_CAPTURE_EMAIL"]); pg.fill("input[type=password]",os.environ["NEXTPLANE_CAPTURE_PASSWORD"])
    pg.click("button[type=submit]"); pg.wait_for_timeout(5000)
    for t in sys.argv[1:]:
        pg.goto(f"{B}/aircraft-report/{t}",wait_until="networkidle",timeout=120000); pg.wait_for_timeout(8000)
        txt=pg.inner_text("body"); open(f"scan/{t}.txt","w").write(txt)
        print(t,len(txt),"LOCKED" if "UNLOCK IN REPORT" in txt else "open")
