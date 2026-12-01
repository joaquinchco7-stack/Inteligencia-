"""Reentrada con CRT de 1H a favor, mientras está activo un CRT de 4H alineado con el diario (oro: 4H en vela clave).
Entrada cierre vela 2 de 1H, stop en su mecha. Objetivos: TP del 1H, objetivo del 4H, objetivo diario, gestión 50/50 (TP 4H + obj D).
Control: CRT de 1H a favor del diario pero SIN 4H alineado activo."""
import sys, os, datetime
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "alertas")); sys.path.insert(0, os.path.dirname(__file__))
import crt_alerta as C, duka
from estudio_largo import Motor, tipos_crt, fila
from tp3_diario import gestion
from datetime import timezone
for sym,tz,sh,clave in (("XAUUSD",C.NY,7,True),("BTCUSD",timezone.utc,0,False)):
    h1=duka.cargar(sys.argv[1],sym); mot=Motor(h1); ahora=h1[-1]["t"]+3600; t0,t1=h1[0]["t"],h1[-1]["t"]
    V1=[{"ini":v["t"],"fin":v["t"]+3600,"o":v["o"],"h":v["h"],"l":v["l"],"c":v["c"]} for v in h1]
    c1=[x for x in tipos_crt(V1,ahora) if x["tipo"]=="3 velas"]
    c4=[x for x in tipos_crt(C.agrupar(h1,"4H",tz,sh),ahora) if x["tipo"]=="3 velas"]
    cd=[x for x in tipos_crt(C.agrupar(h1,"D",tz,sh),ahora) if x["tipo"]=="3 velas"]; cfd=mot.resolver(cd)
    # 4H "trade" válidos: alineados con el diario (y vela clave en oro)
    t4=[]
    for x in c4:
        st=mot.activo(cd,cfd,x["conf"])
        if not st or st["dir"]!=x["dir"]: continue
        if clave and datetime.datetime.fromtimestamp(x["ini2"],C.NY).hour not in (1,5,9): continue
        x["dtgt"]=st["tgt"]; t4.append(x)
    cf4=mot.resolver(t4)
    G={}
    for x in c1:
        d=x["dir"]
        a4=mot.activo(t4,cf4,x["conf"])
        if a4 and a4["dir"]==d and a4["conf"]<x["conf"]:
            g="REENTRADA (4H alineado activo)"
            tgt4=a4["tgt"]; tgD=a4["dtgt"]
        else:
            st=mot.activo(cd,cfd,x["conf"])
            if not st or st["dir"]!=d: continue
            g="control: 1H a favor del D, sin 4H activo"; tgt4=None; tgD=st["tgt"]
        for nom,tg in (("TP del 1H",x["tgt"]),("objetivo del 4H",tgt4),("objetivo diario",tgD)):
            if tg is None: continue
            r=mot.operar(x["conf"],d,x["c2"],x["inv"],tg,hmax=120)
            if r is not None: G.setdefault((g,nom),[]).append((r,x["conf"]))
        if tgt4 is not None:
            gg=gestion(mot,x["conf"],d,x["c2"],x["inv"],tgt4,tgD)
            if gg is not None: G.setdefault((g,"50% obj 4H + stop a entrada + 50% obj D"),[]).append((gg,x["conf"]))
    print(f"\n== {sym}{' (4H en vela clave)' if clave else ''}")
    for k in sorted(G): print(fila(f"{k[0]} · {k[1]}",G[k],t0,t1))
