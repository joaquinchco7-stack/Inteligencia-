import sys, bisect, datetime
sys.path.insert(0, __import__("os").path.join(__import__("os").path.dirname(__file__), "..", "alertas")); sys.path.insert(0, __import__("os").path.dirname(__file__))
import crt_alerta as C
from casc import velas
from datetime import timezone
ahora=datetime.datetime.now(timezone.utc).timestamp()
def res(x,h1,i,tgt):
    ries=abs(x["c2"]-x["inv"])
    if ries<=0: return None
    for v in h1[i:]:
        s = v["l"]<=x["inv"] if x["dir"]==1 else v["h"]>=x["inv"]
        t = v["h"]>=tgt if x["dir"]==1 else v["l"]<=tgt
        if s: return -1.0
        if t: return abs(tgt-x["c2"])/ries
    return None
for a in C.ACTIVOS:
    h1=velas(a["yahoo"]); ts=[v["t"] for v in h1]
    v4=C.agrupar(h1,"4H",a["tz"],a["shift"]); vd=C.agrupar(h1,"D",a["tz"],a["shift"])
    c4=C.lista_crt(v4,ahora); cd=C.lista_crt(vd,ahora)
    grupos={}
    for x in c4:
        d=C.estado_en(cd,h1,x["conf"])
        ali = d is not None and d["dir"]==x["dir"]
        hny=datetime.datetime.fromtimestamp(x["ini2"],C.NY).hour
        i=bisect.bisect_left(ts,x["conf"])
        mid=(x["crh"]+x["crl"])/2
        tp1=mid if ((x["dir"]==1 and mid>x["c2"]) or (x["dir"]==-1 and mid<x["c2"])) else (x["c2"]+x["tgt"])/2
        rr2=abs(x["tgt"]-x["c2"])/max(abs(x["c2"]-x["inv"]),1e-9)
        for nombre,cond in [("alineado",ali),("alin+clave",ali and hny in (1,5,9)),("alin+no clave",ali and hny not in (1,5,9)),("alin+R:R>=1",ali and rr2>=1),("todos",True)]:
            if not cond: continue
            for tgtn,tg in [("TP2",x["tgt"]),("TP1",tp1)]:
                r=res(x,h1,i,tg)
                if r is not None: grupos.setdefault((nombre,tgtn),[]).append(r)
    print("==",a["nombre"])
    for k,v in grupos.items():
        print(f"  {k[0]:14s} {k[1]}: {len(v):4d} ops · acierto {100*sum(r>0 for r in v)/len(v):3.0f}% · Ø {sum(v)/len(v):+.2f}R")
