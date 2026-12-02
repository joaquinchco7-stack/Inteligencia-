"""¿Sirven los FVG de 1H para reentrar a favor del CRT diario hacia su objetivo?
FVG bajista: mínimo de la vela i-2 > máximo de la vela i (zona = [máx i, mín i-2]); alcista al revés.
Reentrada: el FVG se forma con un CRT diario activo; la primera vez que el precio vuelve a la zona
se entra en el borde cercano (límite), stop más allá de las velas que formaron el FVG (costo ≤ 0.15R), objetivo = objetivo del CRT diario (o 2R fijo).
Conservador: si la vela del fill toca el stop → −1R; misma vela stop y objetivo → stop. Costos: oro 0.40 USD · BTC 0.04%.
Control: FVG en contra del CRT diario (mismo stop, objetivo 2R).
Uso: python3 fvg.py <carpeta_duka>"""
import sys, os, datetime, statistics
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "alertas")); sys.path.insert(0, os.path.dirname(__file__))
import crt_alerta as C, duka
from estudio_largo import Motor, tipos_crt
from fondeo import salida, CORTE
from datetime import timezone
def linea(n, rs):
    if len(rs)<15: return f"  {n:52s}: {len(rs)} ops (pocas)"
    w=sum(r>0 for r in rs); g=sum(r for r in rs if r>0); p=-sum(r for r in rs if r<0)
    return f"  {n:52s}: {len(rs):4d} ops · gana {100*w/len(rs):3.0f}% · Ø {statistics.mean(rs):+.3f}R · PF {g/p if p else 9:.2f} · R acum {sum(rs):+6.1f}"
for sym,tz,sh,costo in (("XAUUSD",C.NY,7,lambda p:0.40),("BTCUSD",timezone.utc,0,lambda p:p*0.0004)):
    h1=duka.cargar(sys.argv[1],sym); mot=Motor(h1); ahora=h1[-1]["t"]+3600
    cd=[x for x in tipos_crt(C.agrupar(h1,"D",tz,sh),ahora) if x["tipo"]=="3 velas"]; cf=mot.resolver(cd)
    R={}; rrs=[]
    for i in range(2,len(h1)-1):
        a,c=h1[i-2],h1[i]
        if a["l"]>c["h"]: d=-1; lo,hi=c["h"],a["l"]
        elif a["h"]<c["l"]: d=1; lo,hi=a["h"],c["l"]
        else: continue
        T=c["t"]+3600; st=mot.activo(cd,cf,T)
        if not st: continue
        ent = lo if d==-1 else hi
        b=h1[i-1]
        sl = max(a["h"],b["h"]) if d==-1 else min(a["l"],b["l"])   # stop más allá de las velas que formaron el FVG
        ries=abs(ent-sl)
        if ries<=0 or costo(ent)/ries>0.15: continue            # stop demasiado chico para el costo
        alin = st["dir"]==d
        # primer retorno a la zona (máx 48 velas, y mientras el CRT diario siga activo si está alineado)
        te=None
        for v in h1[i+1:i+49]:
            if alin and v["t"]>=st["fin_act"]: break
            if (v["h"]>=ent if d==-1 else v["l"]<=ent):
                te = -1 if (v["h"]>=sl if d==-1 else v["l"]<=sl) else v["t"]+3600
                break
        if te is None: continue
        per = "2023-26" if T>=CORTE else "desarrollo"
        cR = costo(ent)/ries
        objs = [("objetivo diario", st["tgt"])] if alin else []
        objs.append(("2R fijo", ent+d*2*ries))
        for on,tp in objs:
            if (d==1 and tp<=ent) or (d==-1 and tp>=ent): continue
            if te==-1: r=-1.0
            else:
                r,_=salida(mot,te,d,ent,sl,tp,hmax=240)
                if r is None: continue
            k=(("a favor del CRT D" if alin else "en contra (control)"),on,per)
            R.setdefault(k,[]).append(r-cR)
            if alin and on=="objetivo diario": rrs.append(abs(tp-ent)/ries)
    print(f"\n== {sym}  (costo medio y R:R teórico mediano hacia el objetivo diario: 1:{statistics.median(rrs):.1f})")
    for k in sorted(R): print(linea(" · ".join(k),R[k]))
