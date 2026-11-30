import sys, bisect, datetime, io, contextlib, random
sys.path.insert(0, __import__("os").path.join(__import__("os").path.dirname(__file__), "..", "alertas")); sys.path.insert(0, __import__("os").path.dirname(__file__))
import crt_alerta as C
with contextlib.redirect_stdout(io.StringIO()):
    from casc import velas
from datetime import timezone, timedelta
NY=C.NY; random.seed(7)
def operar(h1,ts,t0,dirn,ent,stop,tgt,hmax=24,slip=0.0):
    ries=abs(ent-stop)+slip
    if ries<=0: return None
    i=bisect.bisect_left(ts,t0)
    for v in h1[i:]:
        if v["t"]>t0+hmax*3600: return (dirn*(v["c"]-ent)-slip)/ries
        if (v["l"]<=stop if dirn==1 else v["h"]>=stop): return -1.0
        if (v["h"]>=tgt if dirn==1 else v["l"]<=tgt): return (abs(tgt-ent)-slip)/ries
    return None
def resumen(nom,rs):
    if not rs: print(f"  {nom}: —"); return
    s=sorted(rs); n=len(rs)
    top=sum(sorted(rs,reverse=True)[:5])
    ms=[]
    for _ in range(2000):
        x=[random.choice(rs) for _ in rs]; ms.append(sum(x)/n)
    ms.sort()
    print(f"  {nom:44s} n={n:3d} acierto {100*sum(r>0 for r in rs)/n:3.0f}% · Ø {sum(rs)/n:+.2f}R IC95 [{ms[50]:+.2f},{ms[1949]:+.2f}] · mediana {s[n//2]:+.2f} · sin top5 Ø {(sum(rs)-top)/(n-5):+.2f}R")
for a in C.ACTIVOS:
    h1=velas(a["yahoo"]); ts=[v["t"] for v in h1]
    dias={}
    for v in h1:
        ny=datetime.datetime.fromtimestamp(v["t"],NY); dia=(ny+timedelta(hours=7)).date()
        d=dias.setdefault(dia,{"asia":[], "post":[]})
        if 20<=ny.hour<=23: d["asia"].append(v)
        elif 0<=ny.hour<17: d["post"].append(v)
    print("==",a["nombre"])
    res={}
    for dia,d in dias.items():
        if len(d["asia"])<3: continue
        H=max(x["h"] for x in d["asia"]); L=min(x["l"] for x in d["asia"])
        lado=None; ext=None
        for v in [v for v in d["post"] if datetime.datetime.fromtimestamp(v["t"],NY).hour<12]:
            if lado is None:
                if v["l"]<L: lado="L"; ext=v["l"]
                elif v["h"]>H: lado="H"; ext=v["h"]
                if lado is None: continue
            else: ext=min(ext,v["l"]) if lado=="L" else max(ext,v["h"])
            if (v["c"]>L if lado=="L" else v["c"]<H):
                dirn=1 if lado=="L" else -1; tg2=H if dirn==1 else L; mid=(H+L)/2
                if (dirn==1 and v["c"]>=mid) or (dirn==-1 and v["c"]<=mid): break
                t=v["t"]+3600; p=v["c"]
                for nombre,stop,slip in [("stop en el extremo",ext,0.0),
                                         ("stop extremo + colchón 0.05%",ext - dirn*p*0.0005,0.0),
                                         ("stop extremo + 0.05% + costo 0.02%",ext - dirn*p*0.0005,p*0.0002),
                                         ("stop mínimo 0.15% del precio", (p - dirn*max(abs(p-ext),p*0.0015)),0.0)]:
                    for tn,tg in [("otro lado",tg2),("50%",mid)]:
                        r=operar(h1,ts,t,dirn,p,stop,tg,24,slip)
                        if r is not None: res.setdefault((nombre,tn),[]).append(r)
                break
    for k in sorted(res): resumen(f"{k[0]} · TP {k[1]}",res[k])
