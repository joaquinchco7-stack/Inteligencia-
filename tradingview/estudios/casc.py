import sys, json, urllib.request, datetime
sys.path.insert(0, __import__("os").path.join(__import__("os").path.dirname(__file__), "..", "alertas"))
import crt_alerta as C
from datetime import timezone
def velas(sym):
    url=f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?interval=1h&range=730d"
    d=json.load(urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"}),timeout=60))["chart"]["result"][0]
    q=d["indicators"]["quote"][0]; out=[]
    for i,t in enumerate(d["timestamp"]):
        o,h,l,c=q["open"][i],q["high"][i],q["low"][i],q["close"][i]
        if None in (o,h,l,c): continue
        out.append({"t":t,"o":o,"h":h,"l":l,"c":c})
    return out
def h1_as_tf(h1):
    return [{"ini":v["t"],"fin":v["t"]+3600,"o":v["o"],"h":v["h"],"l":v["l"],"c":v["c"]} for v in h1]
def resultado(x,h1,idx):
    ries=abs(x["c2"]-x["inv"])
    if ries<=0: return None
    for v in h1[idx:]:
        if v["t"]<x["conf"]: continue
        s = v["l"]<=x["inv"] if x["dir"]==1 else v["h"]>=x["inv"]
        t = v["h"]>=x["tgt"] if x["dir"]==1 else v["l"]<=x["tgt"]
        if s: return -1.0
        if t: return abs(x["tgt"]-x["c2"])/ries
    return None
ahora=datetime.datetime.now(timezone.utc).timestamp()
for a in C.ACTIVOS:
    h1=velas(a["yahoo"])
    tf={"1H":h1_as_tf(h1)}
    for k in ["4H","D","W"]: tf[k]=C.agrupar(h1,k,a["tz"],a["shift"])
    cr={k:C.lista_crt(v,ahora) for k,v in tf.items()}
    # índice rápido de h1 por tiempo
    import bisect
    ts=[v["t"] for v in h1]
    print("==",a["nombre"],"desde",datetime.datetime.fromtimestamp(h1[0]["t"]).date(),"velas 1h",len(h1))
    for alto,bajo in [("W","D"),("D","4H"),("4H","1H"),("W","4H"),("D","1H")]:
        stats={"alineado":[], "en contra":[], "sin HTF":[]}
        for x in cr[bajo]:
            st=C.estado_en(cr[alto],h1,x["conf"]) if alto!="4H" else None
            if alto=="4H":
                # estado 4H activo (rápido): último 4H antes de conf
                prev=[y for y in cr["4H"] if y["conf"]<=x["conf"] and y["conf"]>x["conf"]-3*86400]
                st=C.estado_en(prev,h1[bisect.bisect_left(ts,x["conf"]-3*86400):],x["conf"]) if prev else None
            r=resultado(x,h1,bisect.bisect_left(ts,x["conf"]))
            if r is None: continue
            k="sin HTF" if st is None else ("alineado" if st["dir"]==x["dir"] else "en contra")
            stats[k].append(r)
        linea=[]
        for k,v in stats.items():
            if v: linea.append(f"{k}: {len(v)} ops, acierto {100*sum(1 for r in v if r>0)/len(v):.0f}%, Ø {sum(v)/len(v):+.2f}R")
        print(f"  {alto}→{bajo}: "+" | ".join(linea))
