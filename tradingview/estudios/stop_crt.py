"""¿Stop en la mecha de la vela 2 (Liquidez) o justo detrás del CRT H/L (extremo de la vela 1)?
CRT 4H a favor del diario (oro solo velas clave). Entrada cierre vela 2. Colchón: 5% del rango de la vela 1."""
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
    G={}; tocaCRT=0; n=0
    for x in c4:
        st=mot.activo(cd,cf,x["conf"])
        if not st or st["dir"]!=x["dir"]: continue
        if clave and datetime.datetime.fromtimestamp(x["ini2"],C.NY).hour not in (1,5,9): continue
        d=x["dir"]; rango=x["crh"]-x["crl"]
        extremo = x["crl"] if d==1 else x["crh"]          # CRT L en compras, CRT H en ventas
        sl_crt = extremo - d*0.05*rango
        if (d==1 and sl_crt>=x["c2"]) or (d==-1 and sl_crt<=x["c2"]): continue
        tp3=st["tgt"]; tiene3=(d==1 and tp3>x["tgt"]) or (d==-1 and tp3<x["tgt"])
        n+=1
        for nom,sl in (("stop en la MECHA (Liquidez)",x["inv"]),("stop detrás del CRT H/L",sl_crt)):
            r2=mot.operar(x["conf"],d,x["c2"],sl,x["tgt"],hmax=240)
            if r2 is not None: G.setdefault((nom,"TP2"),[]).append((r2,x["conf"]))
            if tiene3:
                r3=mot.operar(x["conf"],d,x["c2"],sl,tp3,hmax=240)
                if r3 is not None: G.setdefault((nom,"TP3"),[]).append((r3,x["conf"]))
                g=gestion(mot,x["conf"],d,x["c2"],sl,x["tgt"],tp3)
                if g is not None: G.setdefault((nom,"50% TP2 + stop a entrada + 50% TP3"),[]).append((g,x["conf"]))
    print(f"\n== {sym}{' (velas clave)' if clave else ''} · {n} CRT 4H a favor del diario")
    for k in sorted(G,key=lambda k:(k[1],k[0])): print(fila(f"{k[0]} · {k[1]}",G[k],t0,t1))
