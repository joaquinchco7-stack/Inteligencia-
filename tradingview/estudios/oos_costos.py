"""Chequeo honesto: período de desarrollo (hasta 2022) vs fuera de muestra (2023-2026), con y sin costos.
Oro: vela clave + barrido < 1/3. BTC: barrido < 1/3 + primer 4H (def. A). Gestión 50/50, entrada al cierre y límite.
Costos (ida y vuelta, en precio): oro 0.40 USD; BTC 0.10% del precio."""
import sys, os, datetime
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "alertas")); sys.path.insert(0, os.path.dirname(__file__))
import crt_alerta as C, duka
from estudio_largo import Motor, tipos_crt
from tp3_diario import gestion
from datetime import timezone
CORTE = datetime.datetime(2023,1,1,tzinfo=timezone.utc).timestamp()
def resumen(n, v):
    if not v: return f"  {n:44s}: —"
    w=sum(1 for r in v if r>0); g=sum(r for r in v if r>0); p=-sum(r for r in v if r<0)
    eq=pk=dd=0
    for r in v: eq+=r; pk=max(pk,eq); dd=max(dd,pk-eq)
    return f"  {n:44s}: {len(v):4d} ops · gana {100*w/len(v):3.0f}% · Ø {sum(v)/len(v):+.2f}R · R acum {sum(v):+6.1f} · PF {g/p if p else float('inf'):.2f} · DD máx {dd:.1f}R"
for sym,tz,sh,clave,costo in (("XAUUSD",C.NY,7,True,lambda p:0.40),("BTCUSD",timezone.utc,0,False,lambda p:p*0.001)):
    h1=duka.cargar(sys.argv[1],sym); mot=Motor(h1); ahora=h1[-1]["t"]+3600
    c4=[x for x in tipos_crt(C.agrupar(h1,"4H",tz,sh),ahora) if x["tipo"]=="3 velas"]
    cd=[x for x in tipos_crt(C.agrupar(h1,"D",tz,sh),ahora) if x["tipo"]=="3 velas"]; cf=mot.resolver(cd)
    R={}; cnt={}
    for x in c4:
        st=mot.activo(cd,cf,x["conf"])
        if not st or st["dir"]!=x["dir"]: continue
        if clave and datetime.datetime.fromtimestamp(x["ini2"],C.NY).hour not in (1,5,9): continue
        d=x["dir"]; rng=x["crh"]-x["crl"]; k=st["conf"]; cnt[k]=cnt.get(k,0)+1
        if rng<=0 or abs(x["inv"]-(x["crl"] if d==1 else x["crh"]))/rng>=1/3: continue
        if not clave and cnt[k]!=1: continue
        tp3=st["tgt"] if ((d==1 and st["tgt"]>x["tgt"]) or (d==-1 and st["tgt"]<x["tgt"])) else x["tgt"]
        per = "desarrollo (hasta 2022)" if x["conf"]<CORTE else "fuera de muestra (2023-26)"
        pct = 25 if clave else 50
        for modo,p in (("cierre vela 2",0),(f"límite {pct}%",pct)):
            ent=x["c2"]+(x["inv"]-x["c2"])*p/100; te=x["conf"]
            if p:
                te=None; i=mot.idx(x["conf"])
                for v in mot.h1[i:i+8]:
                    if (v["h"]>=x["tgt"] if d==1 else v["l"]<=x["tgt"]): break
                    if (v["l"]<=ent if d==1 else v["h"]>=ent):
                        te=v["t"]+3600
                        if (v["l"]<=x["inv"] if d==1 else v["h"]>=x["inv"]): te=-1
                        break
                if te is None: continue
            r = -1.0 if te==-1 else gestion(mot,te,d,ent,x["inv"],x["tgt"],tp3)
            if r is None: continue
            rc = r - costo(ent)/abs(ent-x["inv"])
            R.setdefault((per,modo,"sin costos"),[]).append(r); R.setdefault((per,modo,"con costos"),[]).append(rc)
    print(f"\n== {sym}")
    for k in sorted(R): print(resumen(" · ".join(k),R[k]))
