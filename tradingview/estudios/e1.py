import sys, bisect, datetime, io, contextlib
sys.path.insert(0, __import__("os").path.join(__import__("os").path.dirname(__file__), "..", "alertas")); sys.path.insert(0, __import__("os").path.dirname(__file__))
import crt_alerta as C
with contextlib.redirect_stdout(io.StringIO()):
    from casc import velas
from datetime import timezone
ahora=datetime.datetime.now(timezone.utc).timestamp()
def e1res(x,h1,i,tgt,horas=24):
    e1 = x["crl"] if x["dir"]==1 else x["crh"]
    ries=abs(e1-x["inv"])
    if ries<=0: return None
    lleno=False
    for v in h1[i:]:
        if not lleno:
            if v["t"]>x["conf"]+horas*3600: return "no"
            # si toca el objetivo antes de llenar → no hay operación
            if (x["dir"]==1 and v["h"]>=tgt) or (x["dir"]==-1 and v["l"]<=tgt): return "no"
            if (x["dir"]==1 and v["l"]<=e1) or (x["dir"]==-1 and v["h"]>=e1):
                lleno=True
                # misma vela toca stop → pérdida (conservador)
                if (x["dir"]==1 and v["l"]<=x["inv"]) or (x["dir"]==-1 and v["h"]>=x["inv"]): return -1.0
                continue
        else:
            s = v["l"]<=x["inv"] if x["dir"]==1 else v["h"]>=x["inv"]
            t = v["h"]>=tgt if x["dir"]==1 else v["l"]<=tgt
            if s: return -1.0
            if t: return abs(tgt-e1)/ries
    return None
for a in C.ACTIVOS:
    h1=velas(a["yahoo"]); ts=[v["t"] for v in h1]
    v4=C.agrupar(h1,"4H",a["tz"],a["shift"]); vd=C.agrupar(h1,"D",a["tz"],a["shift"])
    c4=C.lista_crt(v4,ahora); cd=C.lista_crt(vd,ahora)
    g={}
    for x in c4:
        d=C.estado_en(cd,h1,x["conf"]); ali=d is not None and d["dir"]==x["dir"]
        hny=datetime.datetime.fromtimestamp(x["ini2"],C.NY).hour
        i=bisect.bisect_left(ts,x["conf"])
        mid=(x["crh"]+x["crl"])/2
        for nombre,cond in [("todos",True),("alineado",ali),("alin+clave",ali and a["clave"] and hny in (1,5,9))]:
            if not cond: continue
            for tn,tg in [("TP2",x["tgt"]),("TP1 50%",mid)]:
                r=e1res(x,h1,i,tg)
                g.setdefault((nombre,tn),{"ops":[], "no":0})
                if r=="no" or r is None: g[(nombre,tn)]["no"]+=1
                else: g[(nombre,tn)]["ops"].append(r)
    print("==",a["nombre"],"· Entrada 1 (retesteo de CRT H/L en 24 h), stop en la mecha")
    for k,v in g.items():
        o=v["ops"]
        if o: print(f"  {k[0]:11s} {k[1]:7s}: {len(o):4d} llenadas ({v['no']} no llenadas) · acierto {100*sum(r>0 for r in o)/len(o):3.0f}% · Ø {sum(o)/len(o):+.2f}R")
