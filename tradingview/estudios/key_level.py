"""Key level: ¿rinde más el CRT de 4H (a favor del diario) si su barrido también tocó un nivel clave de temporalidad alta?
Nivel clave = máximo/mínimo del día anterior (PDH/PDL) o de la semana anterior (PWH/PWL), del lado barrido."""
import sys, os, datetime, bisect
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "alertas")); sys.path.insert(0, os.path.dirname(__file__))
import crt_alerta as C, duka
from estudio_largo import Motor, tipos_crt, fila
from tp3_diario import gestion
from datetime import timezone
for sym,tz,sh,clave in (("XAUUSD",C.NY,7,True),("BTCUSD",timezone.utc,0,False)):
    h1=duka.cargar(sys.argv[1],sym); mot=Motor(h1); ahora=h1[-1]["t"]+3600; t0,t1=h1[0]["t"],h1[-1]["t"]
    vd=C.agrupar(h1,"D",tz,sh); vw=C.agrupar(h1,"W",tz,sh); fd=[v["fin"] for v in vd]; fw=[v["fin"] for v in vw]
    c4=[x for x in tipos_crt(C.agrupar(h1,"4H",tz,sh),ahora) if x["tipo"]=="3 velas"]
    cd=[x for x in tipos_crt(vd,ahora) if x["tipo"]=="3 velas"]; cf=mot.resolver(cd)
    G={}
    for x in c4:
        st=mot.activo(cd,cf,x["conf"])
        if not st or st["dir"]!=x["dir"]: continue
        if clave and datetime.datetime.fromtimestamp(x["ini2"],C.NY).hour not in (1,5,9): continue
        d=x["dir"]; rng=x["crh"]-x["crl"]
        if rng<=0 or abs(x["inv"]-(x["crl"] if d==1 else x["crh"]))/rng>=1/3: continue   # mismo filtro de barrido del indicador
        kd=bisect.bisect_right(fd,x["ini2"])-1; kw=bisect.bisect_right(fw,x["ini2"])-1
        if kd<0 or kw<0: continue
        PD=vd[kd]; PW=vw[kw]
        tocaD = (x["inv"]<PD["l"]) if d==1 else (x["inv"]>PD["h"])
        tocaW = (x["inv"]<PW["l"]) if d==1 else (x["inv"]>PW["h"])
        tp3=st["tgt"] if ((d==1 and st["tgt"]>x["tgt"]) or (d==-1 and st["tgt"]<x["tgt"])) else x["tgt"]
        g=gestion(mot,x["conf"],d,x["c2"],x["inv"],x["tgt"],tp3)
        if g is None: continue
        for k in ["todos"]+(["barrió PDH/PDL (día anterior)"] if tocaD else ["NO barrió nivel del día anterior"])+(["barrió PWH/PWL (semana anterior)"] if tocaW else []):
            G.setdefault(k,[]).append((g,x["conf"]))
    print(f"\n== {sym}{' (vela clave)' if clave else ''} · 4H a favor del D con barrido < 1/3 · gestión 50/50")
    for k in G: print(fila(k,G[k],t0,t1))
