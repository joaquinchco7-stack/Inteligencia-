"""Entrada límite en un retroceso hacia la mecha (stop igual en la Liquidez) vs entrada al cierre de la vela 2.
Retroceso = % del camino entre el cierre de la vela 2 y la mecha. Válida 8 h; si toca TP2 antes de llenarse, se cancela."""
import sys, os, datetime
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "alertas")); sys.path.insert(0, os.path.dirname(__file__))
import crt_alerta as C, duka
from estudio_largo import Motor, tipos_crt, fila
from tp3_diario import gestion
from datetime import timezone
for sym,tz,sh,clave in (("XAUUSD",C.NY,7,True),("BTCUSD",timezone.utc,0,False)):
    h1=duka.cargar(sys.argv[1],sym); mot=Motor(h1); ahora=h1[-1]["t"]+3600; t0,t1=h1[0]["t"],h1[-1]["t"]
    c4=[x for x in tipos_crt(C.agrupar(h1,"4H",tz,sh),ahora) if x["tipo"]=="3 velas"]
    cd=[x for x in tipos_crt(C.agrupar(h1,"D",tz,sh),ahora) if x["tipo"]=="3 velas"]; cf=mot.resolver(cd)
    G={}; llen={}
    for x in c4:
        st=mot.activo(cd,cf,x["conf"])
        if not st or st["dir"]!=x["dir"]: continue
        if clave and datetime.datetime.fromtimestamp(x["ini2"],C.NY).hour not in (1,5,9): continue
        d=x["dir"]; tp3=st["tgt"] if ((d==1 and st["tgt"]>x["tgt"]) or (d==-1 and st["tgt"]<x["tgt"])) else x["tgt"]
        for pct in (0, 25, 50):
            ent = x["c2"] + (x["inv"]-x["c2"])*pct/100
            if pct==0: te=x["conf"]
            else:
                te=None; i=mot.idx(x["conf"])
                for v in mot.h1[i:i+8]:
                    if (v["h"]>=x["tgt"] if d==1 else v["l"]<=x["tgt"]): break
                    if (v["l"]<=ent if d==1 else v["h"]>=ent): te=v["t"]; break
                llen.setdefault(pct,[0,0]); llen[pct][1]+=1
                if te is None: continue
                llen[pct][0]+=1
                # si en la vela de llenado también toca el stop → pérdida (conservador)
                v=mot.h1[mot.idx(te)]
                if (v["l"]<=x["inv"] if d==1 else v["h"]>=x["inv"]):
                    G.setdefault((pct,"gestión 50/50"),[]).append((-1.0,te)); G.setdefault((pct,"TP2"),[]).append((-1.0,te)); continue
                te=te+3600
            r2=mot.operar(te,d,ent,x["inv"],x["tgt"],hmax=240); g=gestion(mot,te,d,ent,x["inv"],x["tgt"],tp3)
            if r2 is not None: G.setdefault((pct,"TP2"),[]).append((r2,te))
            if g is not None: G.setdefault((pct,"gestión 50/50"),[]).append((g,te))
    print(f"\n== {sym}{' (velas clave)' if clave else ''}")
    for p,(a,b) in llen.items(): print(f"  límite {p}%: se llena {100*a/b:.0f}% de las veces")
    for k in sorted(G): print(fila(f"entrada {'cierre vela 2' if k[0]==0 else f'límite {k[0]}% hacia la mecha'} · {k[1]}",G[k],t0,t1))
