"""¿Se pasa una prueba de fondeo con CRT Ritmo y salida 1:1?
Señales = las del indicador (oro: vela clave + barrido<1/3 · BTC: barrido<1/3 + 1er 4H).
Salida fija 1R (stop en la Liquidez), conservador (misma vela stop y TP → stop), costos descontados.
Prueba tipo 2 fases: F1 +10%, F2 +5%, pérdida diaria máx 5%, pérdida total máx 10% (estática), sin límite de tiempo.
Uso: python3 fondeo.py <carpeta_duka>"""
import sys, os, datetime, random, statistics
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "alertas")); sys.path.insert(0, os.path.dirname(__file__))
import crt_alerta as C, duka
from estudio_largo import Motor, tipos_crt
from datetime import timezone
CORTE = datetime.datetime(2023,1,1,tzinfo=timezone.utc).timestamp()

def salida(mot, t0, d, ent, sl, tp, hmax=120):
    for v in mot.h1[mot.idx(t0):]:
        if v["t"] > t0 + hmax*3600: return d*(v["c"]-ent)/abs(ent-sl), v["t"]
        if (v["l"] <= sl if d == 1 else v["h"] >= sl): return -1.0, v["t"]+3600
        if (v["h"] >= tp if d == 1 else v["l"] <= tp): return abs(tp-ent)/abs(ent-sl), v["t"]+3600
    return None, None

def senales(carpeta):
    ops = []
    for sym,tz,sh,clave,costo in (("XAUUSD",C.NY,7,True,lambda p:0.40),("BTCUSD",timezone.utc,0,False,lambda p:p*0.001)):
        h1=duka.cargar(carpeta,sym); mot=Motor(h1); ahora=h1[-1]["t"]+3600
        c4=[x for x in tipos_crt(C.agrupar(h1,"4H",tz,sh),ahora) if x["tipo"]=="3 velas"]
        cd=[x for x in tipos_crt(C.agrupar(h1,"D",tz,sh),ahora) if x["tipo"]=="3 velas"]; cf=mot.resolver(cd)
        cnt={}
        for x in c4:
            st=mot.activo(cd,cf,x["conf"])
            if not st or st["dir"]!=x["dir"]: continue
            if clave and datetime.datetime.fromtimestamp(x["ini2"],C.NY).hour not in (1,5,9): continue
            d=x["dir"]; rng=x["crh"]-x["crl"]; k=st["conf"]; cnt[k]=cnt.get(k,0)+1
            if rng<=0 or abs(x["inv"]-(x["crl"] if d==1 else x["crh"]))/rng>=1/3: continue
            if not clave and cnt[k]!=1: continue
            pct = 25 if clave else 50
            for modo,p in (("cierre",0),("limite",pct)):
                ent=x["c2"]+(x["inv"]-x["c2"])*p/100; te=x["conf"]
                if p:
                    te=None; i=mot.idx(x["conf"])
                    for v in mot.h1[i:i+8]:
                        if (v["h"]>=x["tgt"] if d==1 else v["l"]<=x["tgt"]): break
                        if (v["l"]<=ent if d==1 else v["h"]>=ent):
                            te = -1 if (v["l"]<=x["inv"] if d==1 else v["h"]>=x["inv"]) else v["t"]+3600
                            tf = v["t"]+3600; break
                    if te is None: continue
                ries=abs(ent-x["inv"])
                if ries<=0: continue
                c=costo(ent)/ries
                for sal in ("1:1","TP2"):
                    if te==-1: r,tc=-1.0,tf
                    else:
                        tp = ent+d*ries if sal=="1:1" else x["tgt"]
                        if (d==1 and tp<=ent) or (d==-1 and tp>=ent): continue
                        r,tc=salida(mot,te,d,ent,x["inv"],tp)
                    if r is None: continue
                    ops.append(dict(sym=sym,modo=modo,sal=sal,t=x["conf"],tc=tc,r=r,rn=r-c,c=c,oos=x["conf"]>=CORTE))
    return ops

def desafio(seq, riesgo, fases=((10,),(5,)), dia_max=5, tot_max=10):
    """seq: lista de (t_cierre, R neto) en orden. Devuelve ('pasa'|'falla'|'abierta', n_ops, dias)."""
    i=0; t_ini=seq[0][0] if seq else 0; n=0
    for (obj,) in fases:
        bal=100.0; dia=None; ini_dia=bal
        while True:
            if i>=len(seq): return "abierta", n, 0
            t,r=seq[i]; i+=1; n+=1
            dd=datetime.datetime.fromtimestamp(t,C.NY).date()
            if dd!=dia: dia=dd; ini_dia=bal
            bal += riesgo*r
            if ini_dia-bal>=dia_max or 100-bal>=tot_max: return "falla", n, (t-t_ini)/86400
            if bal-100>=obj: break
    return "pasa", n, (seq[i-1][0]-t_ini)/86400

def informe(ops, etiqueta):
    seq=sorted((o["tc"],o["rn"]) for o in ops)
    if len(seq)<20: return
    rs=[r for _,r in seq]; w=sum(1 for r in rs if r>0)
    dias=(seq[-1][0]-seq[0][0])/86400
    print(f"\n### {etiqueta}: {len(rs)} ops ({len(rs)/dias*30:.1f}/mes) · gana {100*w/len(rs):.0f}% · Ø {statistics.mean(rs):+.3f}R neto · costo medio {statistics.mean(o['c'] for o in ops):.2f}R")
    print("riesgo | HISTÓRICO (arranques reales)        | MONTE CARLO 10.000 (orden al azar)")
    for rk in (0.5,1.0,2.0):
        res=[desafio(seq[s:],rk) for s in range(len(seq))]
        fin=[x for x in res if x[0]!="abierta"]; ps=[x for x in fin if x[0]=="pasa"]
        h = f"pasa {100*len(ps)/len(fin):3.0f}% ({len(fin)} cerrados)" + (f" · mediana {statistics.median(x[2] for x in ps):.0f} días" if ps else "") if fin else "—"
        random.seed(1); mc=[]
        for _ in range(10000):
            s=[(k*86400*30/ max(1,len(rs)/dias*30), random.choice(rs)) for k in range(400)]
            mc.append(desafio(s,rk)[0])
        p=mc.count("pasa"); f=mc.count("falla")
        print(f" {rk:.1f}%  | {h:36s}| pasa {100*p/(p+f):3.0f}% · falla {100*f/(p+f):3.0f}%")

if __name__=="__main__":
    ops=senales(sys.argv[1])
    for sym in ("XAUUSD","BTCUSD","AMBOS"):
        for modo in ("cierre","limite"):
            for sal in ("1:1","TP2"):
                for per,fil in (("todo",lambda o:True),("fuera de muestra 2023-26",lambda o:o["oos"])):
                    sel=[o for o in ops if (sym=="AMBOS" or o["sym"]==sym) and o["modo"]==modo and o["sal"]==sal and fil(o)]
                    informe(sel, f"{sym} · entrada {modo} · salida {sal} · {per}")
