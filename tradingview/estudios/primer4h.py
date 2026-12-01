"""BTC · ¿qué significa 'primer CRT 4H'? A: el primer 4H alineado del CRT diario (si tiene barrido grande, ese día ya no hay trade).
B: el primer 4H alineado que además pasa el filtro de barrido (si el primero falla, vale el siguiente). Gestión 50/50."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "alertas")); sys.path.insert(0, os.path.dirname(__file__))
import crt_alerta as C, duka
from estudio_largo import Motor, tipos_crt, fila
from tp3_diario import gestion
from datetime import timezone
h1=duka.cargar(sys.argv[1],"BTCUSD"); mot=Motor(h1); ahora=h1[-1]["t"]+3600; t0,t1=h1[0]["t"],h1[-1]["t"]
c4=[x for x in tipos_crt(C.agrupar(h1,"4H",timezone.utc,0),ahora) if x["tipo"]=="3 velas"]
cd=[x for x in tipos_crt(C.agrupar(h1,"D",timezone.utc,0),ahora) if x["tipo"]=="3 velas"]; cf=mot.resolver(cd)
cntA={}; cntB={}; GA=[]; GB=[]
for x in c4:
    st=mot.activo(cd,cf,x["conf"])
    if not st or st["dir"]!=x["dir"]: continue
    d=x["dir"]; rng=x["crh"]-x["crl"]
    ok = rng>0 and abs(x["inv"]-(x["crl"] if d==1 else x["crh"]))/rng < 1/3
    k=st["conf"]; cntA[k]=cntA.get(k,0)+1
    tp3=st["tgt"] if ((d==1 and st["tgt"]>x["tgt"]) or (d==-1 and st["tgt"]<x["tgt"])) else x["tgt"]
    g=gestion(mot,x["conf"],d,x["c2"],x["inv"],x["tgt"],tp3)
    if g is None: continue
    if ok and cntA[k]==1: GA.append((g,x["conf"]))
    if ok and cntB.get(k,0)==0: GB.append((g,x["conf"])); cntB[k]=1
print(fila("A: primer alineado (si falla calidad, no hay trade)",GA,t0,t1))
print(fila("B: primer alineado que pasa la calidad",GB,t0,t1))
