"""Bot de fondeo con la estrategia CRT Ritmo: ¿qué objetivo (en R) pasa más pruebas?
Señales = las del indicador (oro: vela clave + barrido<1/3 · BTC: barrido<1/3 + 1er 4H). Entrada al cierre de la vela 2,
stop en la Liquidez, objetivo fijo de k·R (k = 0.3 · 0.5 · 0.7 · 1.0). Conservador (misma vela → stop). Costos descontados.
Prueba: F1 +10%, F2 +5%, diaria 5%, total 10%. Uso: python3 fondeo_rr.py <carpeta_duka>"""
import sys, os, datetime, random, statistics
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "alertas")); sys.path.insert(0, os.path.dirname(__file__))
import crt_alerta as C, duka
from estudio_largo import Motor, tipos_crt
from fondeo import salida, desafio, CORTE
from datetime import timezone
KS=(0.3,0.5,0.7,1.0)
def senales(carpeta):
    ops=[]
    for sym,tz,sh,clave in (("XAUUSD",C.NY,7,True),("BTCUSD",timezone.utc,0,False)):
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
            ent=x["c2"]; ries=abs(ent-x["inv"])
            if ries<=0: continue
            for kk in KS:
                r,tc=salida(mot,x["conf"],d,ent,x["inv"],ent+d*kk*ries)
                if r is None: continue
                ops.append(dict(sym=sym,k=kk,tc=tc,r=r,ent=ent,ries=ries,oos=x["conf"]>=CORTE))
    return ops
def costoR(o,c):
    return (c["oro"] if o["sym"]=="XAUUSD" else o["ent"]*c["btc"]/100)/o["ries"]
def mc(rs,rk,n=4000):
    random.seed(1); p=f=0
    for _ in range(n):
        x=desafio([(k*86400,random.choice(rs)) for k in range(1500)],rk)[0]; p+=x=="pasa"; f+=x=="falla"
    return 100*p/max(1,p+f)
if __name__=="__main__":
    ops=senales(sys.argv[1])
    print("Referencia: una moneda sin ventaja (Ø 0R) pasa F1+F2 ~33% con cualquier objetivo.")
    for cn,c in (("costos normales (oro 0.40 USD · BTC 0.10%)",dict(oro=0.40,btc=0.10)),("costos bajos (oro 0.20 USD · BTC 0.04%)",dict(oro=0.20,btc=0.04))):
        print(f"\n===== {cn}")
        for sym in ("XAUUSD","BTCUSD"):
            for per,fil in (("todo",lambda o:True),("2023-26",lambda o:o["oos"])):
                for kk in KS:
                    s=[o for o in ops if o["sym"]==sym and o["k"]==kk and fil(o)]
                    rs=[o["r"]-costoR(o,c) for o in s]; w=sum(r>0 for r in rs)
                    be=100*(1+statistics.mean(costoR(o,c) for o in s))/(1+kk)  # % de aciertos para empatar
                    print(f"  {sym} {per:7s} objetivo {kk:.1f}R: {len(rs):3d} ops · gana {100*w/len(rs):3.0f}% (empata con {be:3.0f}%) · Ø {statistics.mean(rs):+.3f}R · pasa F1+F2 riesgo 0.5% {mc(rs,0.5):3.0f}% · 1% {mc(rs,1):3.0f}% · 2% {mc(rs,2):3.0f}%",flush=True)
