"""6 filtros sobre el CRT de 4H a favor del diario (oro: vela clave). Métrica: gestión 50% TP2 + stop a entrada + 50% obj D.
1 tamaño del barrido · 2 dónde cierra la vela 2 · 3 rango de la vela 1 vs ATR · 4 edad del CRT diario · 5 salida por tiempo · 6 día."""
import sys, os, datetime, statistics
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "alertas")); sys.path.insert(0, os.path.dirname(__file__))
import crt_alerta as C, duka
from estudio_largo import Motor, tipos_crt, fila
from tp3_diario import gestion
from datetime import timezone
def gestion_t(mot,t0,d,ent,stop,tp2,tp3,horas):
    ries=abs(ent-stop); tomado=False; res=0.0
    for v in mot.h1[mot.idx(t0):]:
        if not tomado and v["t"]>=t0+horas*3600: return d*(v["o"]-ent)/ries        # sale a mercado si no llegó al TP2
        if v["t"]>t0+240*3600: return res+(0.5 if tomado else 1)*d*(v["c"]-ent)/ries
        sl=ent if tomado else stop
        if (v["l"]<=sl if d==1 else v["h"]>=sl): return res+(0 if tomado else -1.0)
        if not tomado and (v["h"]>=tp2 if d==1 else v["l"]<=tp2): res+=0.5*abs(tp2-ent)/ries; tomado=True
        if tomado and (v["h"]>=tp3 if d==1 else v["l"]<=tp3): return res+0.5*abs(tp3-ent)/ries
    return None
def terciles(vals):
    s=sorted(vals); return s[len(s)//3], s[2*len(s)//3]
for sym,tz,sh,clave in (("XAUUSD",C.NY,7,True),("BTCUSD",timezone.utc,0,False)):
    h1=duka.cargar(sys.argv[1],sym); mot=Motor(h1); ahora=h1[-1]["t"]+3600; t0,t1=h1[0]["t"],h1[-1]["t"]
    v4=C.agrupar(h1,"4H",tz,sh); ini4=[v["ini"] for v in v4]
    c4=[x for x in tipos_crt(v4,ahora) if x["tipo"]=="3 velas"]
    cd=[x for x in tipos_crt(C.agrupar(h1,"D",tz,sh),ahora) if x["tipo"]=="3 velas"]; cf=mot.resolver(cd)
    T=[]; previos={}
    for x in c4:
        st=mot.activo(cd,cf,x["conf"])
        if not st or st["dir"]!=x["dir"]: continue
        hny=datetime.datetime.fromtimestamp(x["ini2"],C.NY)
        if clave and hny.hour not in (1,5,9): continue
        d=x["dir"]; rango=x["crh"]-x["crl"]
        if rango<=0: continue
        ext = x["crl"] if d==1 else x["crh"]
        k=ini4.index(x["ini2"]) if x["ini2"] in ini4 else None
        if k is None or k<31: continue
        atr=statistics.mean(v["h"]-v["l"] for v in v4[k-31:k-1])
        tp3=st["tgt"] if ((d==1 and st["tgt"]>x["tgt"]) or (d==-1 and st["tgt"]<x["tgt"])) else x["tgt"]
        key=st["conf"]; previos[key]=previos.get(key,0)+1
        f={"barrido":abs(x["inv"]-ext)/rango,
           "cierre":(x["c2"]-x["crl"])/rango if d==-1 else (x["crh"]-x["c2"])/rango,   # 0 = cerca del extremo barrido... 1 = cerca del objetivo
           "rango":rango/atr, "edad":previos[key], "horas":(x["conf"]-st["conf"])/3600,
           "dia":["lun","mar","mié","jue","vie","sáb","dom"][hny.weekday()]}
        r=gestion(mot,x["conf"],d,x["c2"],x["inv"],x["tgt"],tp3); r2=mot.operar(x["conf"],d,x["c2"],x["inv"],x["tgt"],hmax=240)
        if r is None or r2 is None: continue
        rt={h:gestion_t(mot,x["conf"],d,x["c2"],x["inv"],x["tgt"],tp3,h) for h in (8,16,24,48)}
        T.append((f,r,r2,rt,x["conf"]))
    print(f"\n================ {sym}{' (vela clave)' if clave else ''} · {len(T)} trades · base gestión 50/50")
    print(fila("BASE",[(r,t) for _,r,_,_,t in T],t0,t1))
    for nom,etq in (("barrido","1) tamaño del barrido (mecha más allá del CRT H/L, en % del rango)"),
                    ("cierre","2) dónde cierra la vela 2 (0 = pegado al extremo barrido, 1 = cerca del objetivo)"),
                    ("rango","3) rango de la vela 1 vs su ATR")):
        a,b=terciles([f[nom] for f,*_ in T]); print(f" {etq} · cortes {a:.2f} / {b:.2f}")
        for lab,cond in ((f"bajo (<{a:.2f})",lambda v:v<a),("medio",lambda v:a<=v<b),(f"alto (≥{b:.2f})",lambda v:v>=b)):
            print(fila("   "+lab,[(r,t) for f,r,_,_,t in T if cond(f[nom])],t0,t1))
    print(" 4) edad del CRT diario")
    for lab,cond in (("1er 4H a favor del CRT diario",lambda f:f["edad"]==1),("2do",lambda f:f["edad"]==2),("3ro o más",lambda f:f["edad"]>=3),
                     ("< 24 h desde el CRT diario",lambda f:f["horas"]<24),("24–48 h",lambda f:24<=f["horas"]<48),("> 48 h",lambda f:f["horas"]>=48)):
        print(fila("   "+lab,[(r,t) for f,r,_,_,t in T if cond(f)],t0,t1))
    print(" 5) salida por tiempo (si no tocó el TP2 en N horas, cerrar)")
    for h in (8,16,24,48): print(fila(f"   cerrar a las {h} h",[(rt[h],t) for _,_,_,rt,t in T if rt[h] is not None],t0,t1))
    print(" 6) día de la semana (NY)")
    for dname in ("lun","mar","mié","jue","vie"): print(fila("   "+dname,[(r,t) for f,r,_,_,t in T if f["dia"]==dname],t0,t1))
    print(fila("   sin viernes",[(r,t) for f,r,_,_,t in T if f["dia"]!="vie"],t0,t1))

    print(" COMBINADOS")
    print(fila("   barrido < 1/3 del rango",[(r,t) for f,r,_,_,t in T if f["barrido"]<1/3],t0,t1))
    print(fila("   primer 4H del CRT diario",[(r,t) for f,r,_,_,t in T if f["edad"]==1],t0,t1))
    print(fila("   barrido < 1/3 + primer 4H",[(r,t) for f,r,_,_,t in T if f["barrido"]<1/3 and f["edad"]==1],t0,t1))
    print(fila("   descartados (barrido ≥ 1/3 o 2do+ 4H)",[(r,t) for f,r,_,_,t in T if not (f["barrido"]<1/3 and f["edad"]==1)],t0,t1))
