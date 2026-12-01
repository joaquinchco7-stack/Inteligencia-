"""CRT DIARIO a favor del CRT SEMANAL: entrada cierre vela 2 (o límite 25/50% hacia la mecha), stop en la mecha,
TP2 = objetivo del diario, TP3 = objetivo semanal. Gestión 50% TP2 + stop a entrada + 50% TP3. Dukascopy 1H."""
import sys, os, datetime
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "alertas")); sys.path.insert(0, os.path.dirname(__file__))
import crt_alerta as C, duka
from estudio_largo import Motor, tipos_crt, fila
from tp3_diario import gestion
from datetime import timezone
for sym,tz,sh in (("XAUUSD",C.NY,7),("BTCUSD",timezone.utc,0)):
    h1=duka.cargar(sys.argv[1],sym); mot=Motor(h1); ahora=h1[-1]["t"]+3600; t0,t1=h1[0]["t"],h1[-1]["t"]
    cd=[x for x in tipos_crt(C.agrupar(h1,"D",tz,sh),ahora) if x["tipo"]=="3 velas"]
    cw=[x for x in tipos_crt(C.agrupar(h1,"W",tz,sh),ahora) if x["tipo"]=="3 velas"]; cf=mot.resolver(cw)
    G={}; lleg=n=0
    for x in cd:
        st=mot.activo(cw,cf,x["conf"]); d=x["dir"]
        grupo = "a favor del semanal" if st and st["dir"]==d else ("en contra del semanal" if st else "sin CRT semanal")
        tp3 = st["tgt"] if st and st["dir"]==d and ((d==1 and st["tgt"]>x["tgt"]) or (d==-1 and st["tgt"]<x["tgt"])) else x["tgt"]
        r2=mot.operar(x["conf"],d,x["c2"],x["inv"],x["tgt"],hmax=24*15)
        if r2 is not None: G.setdefault((grupo,"cierre vela 2 · TP2 (obj D)"),[]).append((r2,x["conf"]))
        if grupo!="a favor del semanal": continue
        n+=1
        r3=mot.operar(x["conf"],d,x["c2"],x["inv"],tp3,hmax=24*15)
        if r3 is not None and r3>0 and tp3!=x["tgt"]: lleg+=1
        for pct in (0,25,50):
            ent=x["c2"]+(x["inv"]-x["c2"])*pct/100; te=x["conf"]
            if pct:
                te=None; i=mot.idx(x["conf"])
                for v in mot.h1[i:i+24]:
                    if (v["h"]>=x["tgt"] if d==1 else v["l"]<=x["tgt"]): break
                    if (v["l"]<=ent if d==1 else v["h"]>=ent): te=v["t"]+3600; break
                if te is None: continue
            g=gestion(mot,te,d,ent,x["inv"],x["tgt"],tp3)
            if g is not None: G.setdefault((grupo,f"{'cierre vela 2' if pct==0 else f'límite {pct}%'} · 50% TP2 + 50% TP3 (obj W)"),[]).append((g,te))
    print(f"\n== {sym} · {datetime.date.fromtimestamp(t0)} → {datetime.date.fromtimestamp(t1)} · CRT D a favor del W: {n} · llegan al objetivo semanal: {100*lleg/max(n,1):.0f}%")
    for k in sorted(G): print(fila(f"{k[0]} · {k[1]}",G[k],t0,t1))
