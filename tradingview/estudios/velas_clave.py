"""Oro: frecuencia y rendimiento de los CRT de 4H en velas clave (vela 2 abre 1/5/9 NY)."""
import sys, os, datetime, collections
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "alertas")); sys.path.insert(0, os.path.dirname(__file__))
import crt_alerta as C, duka
from estudio_largo import Motor, tipos_crt, fila
NY=C.NY; AR=C.AR
h1=duka.cargar(sys.argv[1],"XAUUSD"); mot=Motor(h1); ahora=h1[-1]["t"]+3600; t0,t1=h1[0]["t"],h1[-1]["t"]
c4=[x for x in tipos_crt(C.agrupar(h1,"4H",NY,7),ahora) if x["tipo"]=="3 velas"]
cd=[x for x in tipos_crt(C.agrupar(h1,"D",NY,7),ahora) if x["tipo"]=="3 velas"]; cf=mot.resolver(cd)
dias=set(); semanas=set()
for v in h1:
    ny=datetime.datetime.fromtimestamp(v["t"],NY)
    if ny.weekday()<5: dias.add(ny.date()); semanas.add(ny.isocalendar()[:2])
cnt=collections.Counter(); G={}
dclave=set(); dali=set(); wali=set()
for x in c4:
    n=datetime.datetime.fromtimestamp(x["ini2"],NY); h=n.hour
    if h not in (1,5,9): continue
    dia=n.date(); dclave.add(dia)
    st=mot.activo(cd,cf,x["conf"]); ali=st is not None and st["dir"]==x["dir"]
    if ali: dali.add(dia); wali.add(n.isocalendar()[:2])
    har=datetime.datetime.fromtimestamp(x["ini2"],AR).hour
    r=mot.operar(x["conf"],x["dir"],x["c2"],x["inv"],x["tgt"]); r1=mot.operar(x["conf"],x["dir"],x["c2"],x["inv"],(x["crh"]+x["crl"])/2)
    for etiqueta in ([f"vela {h:02d}h NY", "todas"] + ([f"alineado · vela {h:02d}h NY","alineado · todas"] if ali else []) + ([f"alineado · {['lun','mar','mié','jue','vie','sáb','dom'][n.weekday()]}"] if ali else [])):
        if r is not None: G.setdefault((etiqueta,"TP2"),[]).append((r,x["conf"]))
        if r1 is not None: G.setdefault((etiqueta,"TP1"),[]).append((r1,x["conf"]))
nd=len(dias); ns=len(semanas)
print(f"Oro {datetime.date.fromtimestamp(t0)} → {datetime.date.fromtimestamp(t1)} · {nd} días hábiles · {ns} semanas")
print(f"Días con al menos un CRT 4H en vela clave: {len(dclave)} ({100*len(dclave)/nd:.0f}%)")
print(f"Días con CRT 4H en vela clave A FAVOR del diario: {len(dali)} ({100*len(dali)/nd:.0f}%) · semanas con al menos uno: {100*len(wali)/ns:.0f}% · promedio {len(dali)/ns:.1f} por semana")
for k in sorted(G): print(fila(f"{k[0]} · {k[1]}",G[k],t0,t1))
