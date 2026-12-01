"""CRT 4H a favor del diario: ¿llega al objetivo DIARIO (TP3)? Oro (vela clave) y BTC, Dukascopy 1H.
Gestión: entrada cierre vela 2, stop mecha. Variantes: todo a TP2 · todo a TP3 · 50% en TP2 + 50% a TP3 con stop a la entrada."""
import sys, os, datetime
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "alertas")); sys.path.insert(0, os.path.dirname(__file__))
import crt_alerta as C, duka
from estudio_largo import Motor, tipos_crt, fila
from datetime import timezone
def gestion(mot, t0, d, ent, stop, tp2, tp3):
    ries=abs(ent-stop); tomado=False; res=0.0
    for v in mot.h1[mot.idx(t0):]:
        if v["t"]>t0+240*3600: return res + (0.5 if tomado else 1)*d*(v["c"]-ent)/ries
        sl = ent if tomado else stop
        if (v["l"]<=sl if d==1 else v["h"]>=sl): return res + (0 if tomado else -1.0)
        if not tomado and (v["h"]>=tp2 if d==1 else v["l"]<=tp2):
            res += 0.5*abs(tp2-ent)/ries; tomado=True
        if tomado and (v["h"]>=tp3 if d==1 else v["l"]<=tp3):
            return res + 0.5*abs(tp3-ent)/ries
    return None
if __name__ == "__main__":
  for sym,tz,sh,clave in (("XAUUSD",C.NY,7,True),("BTCUSD",timezone.utc,0,False)):
      h1=duka.cargar(sys.argv[1],sym); mot=Motor(h1); ahora=h1[-1]["t"]+3600; t0,t1=h1[0]["t"],h1[-1]["t"]
      c4=[x for x in tipos_crt(C.agrupar(h1,"4H",tz,sh),ahora) if x["tipo"]=="3 velas"]
      cd=[x for x in tipos_crt(C.agrupar(h1,"D",tz,sh),ahora) if x["tipo"]=="3 velas"]; cf=mot.resolver(cd)
      G={}; lleg=0; n=0
      for x in c4:
          st=mot.activo(cd,cf,x["conf"])
          if not st or st["dir"]!=x["dir"]: continue
          if clave and datetime.datetime.fromtimestamp(x["ini2"],C.NY).hour not in (1,5,9): continue
          d=x["dir"]; tp3=st["tgt"]
          if (d==1 and tp3<=x["tgt"]) or (d==-1 and tp3>=x["tgt"]): continue   # el objetivo diario tiene que estar más allá del TP2
          n+=1
          for nom,tg in (("todo a TP2 (extremo 4H)",x["tgt"]),("todo a TP3 (objetivo diario)",tp3)):
              r=mot.operar(x["conf"],d,x["c2"],x["inv"],tg,hmax=240)
              if r is not None: G.setdefault(nom,[]).append((r,x["conf"]))
          r=gestion(mot,x["conf"],d,x["c2"],x["inv"],x["tgt"],tp3)
          if r is not None: G.setdefault("50% en TP2 + 50% a TP3 (stop a entrada)",[]).append((r,x["conf"]))
          # ¿tocó el objetivo diario antes de la mecha (sin importar el tiempo, 10 días)?
          r3=mot.operar(x["conf"],d,x["c2"],x["inv"],tp3,hmax=240)
          if r3 is not None and r3>0: lleg+=1
      print(f"\n== {sym} {'(solo velas clave)' if clave else ''} · CRT 4H a favor del diario con objetivo diario más allá: {n} casos · llegan al objetivo diario antes del stop: {100*lleg/max(n,1):.0f}%")
      for k in G: print(fila(k,G[k],t0,t1))
