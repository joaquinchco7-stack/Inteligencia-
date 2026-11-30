"""Precio de apertura (Power of 3 / Judas): ¿el CRT de 4H rinde más si se confirma del lado 'caro' de la apertura diaria
(venta por encima de la apertura, compra por debajo)?"""
import sys, os, bisect, datetime, io, contextlib, random
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "alertas")); sys.path.insert(0, os.path.dirname(__file__))
import crt_alerta as C
with contextlib.redirect_stdout(io.StringIO()):
    from casc import velas
from smt import operar, fila
from datetime import timezone
ahora = datetime.datetime.now(timezone.utc).timestamp()
for a in C.ACTIVOS:
    h1=velas(a["yahoo"]); ts=[v["t"] for v in h1]; mitad=h1[0]["t"]+(h1[-1]["t"]-h1[0]["t"])/2
    vd=C.agrupar(h1,"D",a["tz"],a["shift"]); dini=[x["ini"] for x in vd]
    cd=C.lista_crt(vd,ahora); c4=C.lista_crt(C.agrupar(h1,"4H",a["tz"],a["shift"]),ahora)
    G={}
    for x in c4:
        k=bisect.bisect_right(dini,x["conf"]-1)-1
        if k<0: continue
        ap=vd[k]["o"]
        lado = "lado caro (venta>apertura / compra<apertura)" if (x["c2"]>ap if x["dir"]==-1 else x["c2"]<ap) else "lado barato"
        d=C.estado_en(cd,h1,x["conf"]); ali=d is not None and d["dir"]==x["dir"]
        mid=(x["crh"]+x["crl"])/2
        tp1=mid if ((x["dir"]==1 and mid>x["c2"]) or (x["dir"]==-1 and mid<x["c2"])) else (x["c2"]+x["tgt"])/2
        r1=operar(h1,ts,x["conf"],x["dir"],x["c2"],x["inv"],tp1); r2=operar(h1,ts,x["conf"],x["dir"],x["c2"],x["inv"],x["tgt"])
        if r1 is None or r2 is None: continue
        for pref,ok in (("todos · ",True),("alin.D · ",ali)):
            if ok:
                for e in ("base",lado):
                    G.setdefault((pref+e,"TP1"),[]).append((r1,x["conf"])); G.setdefault((pref+e,"TP2"),[]).append((r2,x["conf"]))
    print("=====",a["nombre"])
    for k in sorted(G,key=lambda k:(k[1],k[0])): print(fila(f"{k[0]} · {k[1]}",G[k],mitad))
