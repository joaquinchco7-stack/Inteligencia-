"""EURUSD / GBPUSD: CRT diario + CRT de 4H como dirección, entrada fina en la apertura de Nueva York, 1:1.
Reglas (mecánicas, fijadas ANTES de mirar resultados):
 · Contexto a las 07:00 NY: CRT diario activo (dirección d). Variante 'D+4H': además un CRT de 4H alineado activo.
 · Gatillo en M5 entre 07:00 y 11:00 NY: CRT de M5 a favor (la vela barre el extremo de la anterior y cierra adentro).
   Entrada al cierre de esa vela; stop en su mecha; objetivo 1R. Stop válido entre 3 y 20 pips. 1 trade por par y día.
 · Gestión en M1: misma vela de 1 minuto con stop y objetivo → stop. Cierre forzado 16:00 NY.
 · Costo ida y vuelta en pips (comisión 5 USD/lote = 0.5 pip + spread). Controles: dirección contraria y sin dirección.
Uso: python3 fx_ny.py <carpeta_duka>"""
import sys, os, datetime, statistics, random
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "alertas")); sys.path.insert(0, os.path.dirname(__file__))
import crt_alerta as C, duka
from estudio_largo import Motor, tipos_crt
from fondeo import desafio
from datetime import timezone
CORTE = datetime.datetime(2023,1,1,tzinfo=timezone.utc).timestamp()
PIP = 0.0001

def m5(m1):
    g={}
    for v in m1:
        k=v["t"]//300*300
        if k not in g: g[k]=dict(t=k,o=v["o"],h=v["h"],l=v["l"],c=v["c"])
        else: x=g[k]; x["h"]=max(x["h"],v["h"]); x["l"]=min(x["l"],v["l"]); x["c"]=v["c"]
    return [g[k] for k in sorted(g)]

def ny(fecha, h):
    return datetime.datetime(fecha.year,fecha.month,fecha.day,h,tzinfo=C.NY).timestamp()

def dia(m1, fecha, d, fijo=None):
    """Primer gatillo M5 a favor de d entre 07 y 11 NY; resultado en R bruto y stop en pips."""
    t7, t11, t16 = ny(fecha,7), ny(fecha,11), ny(fecha,16)
    vv=[v for v in m5(m1) if t7-300 <= v["t"] < t11]
    for a,b in zip(vv, vv[1:]):
        if b["t"]-a["t"]!=300: continue
        ok = (b["l"]<a["l"] and b["h"]<=a["h"] and a["l"]<b["c"]<a["h"]) if d==1 else (b["h"]>a["h"] and b["l"]>=a["l"] and a["l"]<b["c"]<a["h"])
        if not ok: continue
        ent=b["c"]; sl=b["l"] if d==1 else b["h"]; ries=abs(ent-sl)
        if not (3*PIP <= ries <= 20*PIP): continue
        if fijo: ries=fijo*PIP; sl=ent-d*ries          # stop fijo (como el trader de la captura: 10 pips)
        tp=ent+d*ries; te=b["t"]+300
        for v in m1:
            if v["t"]<te: continue
            if v["t"]>=t16: return d*(v["o"]-ent)/ries, ries/PIP, v["t"]
            if (v["l"]<=sl if d==1 else v["h"]>=sl): return -1.0, ries/PIP, v["t"]+60
            if (v["h"]>=tp if d==1 else v["l"]<=tp): return 1.0, ries/PIP, v["t"]+60
        return None
    return None

def ops_par(carpeta, sym):
    h1=duka.cargar(carpeta,sym); mot=Motor(h1); ahora=h1[-1]["t"]+3600
    c4=[x for x in tipos_crt(C.agrupar(h1,"4H",C.NY,7),ahora) if x["tipo"]=="3 velas"]; f4=mot.resolver(c4)
    cd=[x for x in tipos_crt(C.agrupar(h1,"D",C.NY,7),ahora) if x["tipo"]=="3 velas"]; fd=mot.resolver(cd)
    out=[]
    fecha=datetime.date(2020,1,1)
    while fecha<=datetime.date(2026,11,27):
        if fecha.weekday()<5:
            T=ny(fecha,7); st=mot.activo(cd,fd,T)
            m1=None
            for var in ("D","D+4H","contra","sin dirección"):
                if not st: break                        # solo días con CRT diario activo (los que se bajaron)
                if var=="sin dirección": dd=[1,-1]
                elif var=="contra": dd=[-st["dir"]]
                elif var=="D+4H":
                    h=mot.activo(c4,f4,T)
                    if not h or h["dir"]!=st["dir"]: continue
                    dd=[st["dir"]]
                else: dd=[st["dir"]]
                if m1 is None:
                    m1=duka.cargar_min(carpeta,sym,fecha)   # 07-16 NY cae dentro del mismo día UTC
                    if not m1: break
                for sm,fijo in (("mecha",None),("10 pips",10)):
                    res=[(dia(m1,fecha,d,fijo),d) for d in dd]
                    res=[(r,d) for r,d in res if r]
                    if not res: continue
                    (r,stop,tc),d=min(res,key=lambda z:z[0][2])   # sin dirección: el primer gatillo de cualquier lado
                    out.append(dict(sym=sym,var=var,sm=sm,t=T,tc=tc,r=r,stop=stop,oos=T>=CORTE))
        fecha+=datetime.timedelta(days=1)
    return out

def linea(n, ops, costo):
    if len(ops)<15: return f"  {n:34s}: {len(ops)} ops (pocas)"
    rs=[o["r"]-costo/o["stop"] for o in ops]; w=sum(r>0 for r in rs)
    g=sum(r for r in rs if r>0); p=-sum(r for r in rs if r<0)
    eq=pk=dd=0
    for r in rs: eq+=r; pk=max(pk,eq); dd=max(dd,pk-eq)
    return f"  {n:34s}: {len(rs):4d} ops · gana {100*w/len(rs):3.0f}% · Ø {statistics.mean(rs):+.3f}R · PF {g/p if p else 9:.2f} · DD {dd:.1f}R · stop medio {statistics.mean(o['stop'] for o in ops):.1f} pips"

def mc(rs, rk, n=5000):
    random.seed(1); p=f=0
    for _ in range(n):
        x=desafio([(k*86400,random.choice(rs)) for k in range(800)],rk)[0]; p+=x=="pasa"; f+=x=="falla"
    return 100*p/max(1,p+f)

if __name__=="__main__":
    ops=[]
    for sym in ("EURUSD","GBPUSD"): ops+=ops_par(sys.argv[1],sym)
    for sm in ("mecha","10 pips"):
      for costo in (0.0,0.7,1.2):
        print(f"\n===== stop {sm} · costo ida y vuelta {costo} pips (comisión 5 USD/lote = 0.5 + spread)")
        for sym in ("EURUSD","GBPUSD"):
            for var in ("D","D+4H","contra","sin dirección"):
                for per,fil in (("2020-22",lambda o:not o["oos"]),("2023-26 (fuera)",lambda o:o["oos"])):
                    print(linea(f"{sym} {var:14s} {per}", [o for o in ops if o["sym"]==sym and o["var"]==var and o["sm"]==sm and fil(o)], costo))
    print("\n===== Prueba de fondeo (F1 +10%, F2 +5%, diaria 5%, total 10%) · Monte Carlo, costo 0.7 pips")
    for sym in ("EURUSD","GBPUSD"):
      for sm in ("mecha","10 pips"):
        for var in ("D","D+4H","contra","sin dirección"):
            for per,fil in (("todo",lambda o:True),("2023-26",lambda o:o["oos"])):
                s=[o["r"]-0.7/o["stop"] for o in ops if o["sym"]==sym and o["var"]==var and o["sm"]==sm and fil(o)]
                if len(s)>=15: print(f"  {sym} stop {sm:7s} {var:14s} {per:8s}: riesgo 0.5% → pasa {mc(s,0.5):3.0f}% · 1% → {mc(s,1):3.0f}% · 2% → {mc(s,2):3.0f}%")
