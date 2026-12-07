import sys; sys.argv=["x","none"]
exec(open("render.py").read().split('if __name__ == "__main__":')[0])
S={s[1]:(s[2],s[3]) for s in SC}
def T(sc): return S[sc][1]-S[sc][0]
rep=0
rep+= trig(BID["title"],"This",2)-0.2
for sc in ["lookup","header","value","lineby","cohort","flight","owner","seller","safety","opcost"]: rep+=T(sc)
d0,d1=S["damage"]; rep+= d1-(trig(BID["damage"],"accident")-0.3)
c0,c1=S["comps"]; rep+= (trig(BID["comps"],"checked")-0.3)-c0
p0,p1=S["pricehist"]; rep+= (trig(BID["pricehist"],"five")-0.3)-p0
print("report seconds",round(rep,1),"of",TOTAL,"share",round(100*rep/TOTAL,1))
for b,sc,s0,s1 in SCENES: print(sc, "%d:%02d"%(int(s0)//60,int(s0)%60))
