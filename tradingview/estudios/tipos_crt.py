"""Tipos de CRT con muchos años de velas DIARIAS (Yahoo): oro GC=F desde 2000, BTC desde 2014.
3 velas (el del indicador) · Inside bar · Varias velas (2+ velas adentro). Diario y semanal.
Entrada al cierre de la vela que barre; stop en su mecha (−1R); TP1 = 50% del rango, TP2 = extremo opuesto.
Resolución con velas diarias: si stop y objetivo caen en la misma vela → pérdida (conservador)."""
import json, urllib.request, datetime, time, random
random.seed(7)
def diarias(sym):
    url=f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?interval=1d&period1=946684800&period2={int(time.time())}"
    d=json.load(urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"}),timeout=60))["chart"]["result"][0]
    q=d["indicators"]["quote"][0]; out=[]
    for i,t in enumerate(d["timestamp"]):
        o,h,l,c=q["open"][i],q["high"][i],q["low"][i],q["close"][i]
        if None in (o,h,l,c) or h<l: continue
        out.append({"t":t,"o":o,"h":h,"l":l,"c":c})
    return out[:-1]  # la última puede estar en curso
def semanales(dd):
    g={}
    for v in dd:
        f=datetime.date.fromtimestamp(v["t"]); k=f-datetime.timedelta(days=f.weekday())
        if k not in g: g[k]=dict(v)
        else: x=g[k]; x["h"]=max(x["h"],v["h"]); x["l"]=min(x["l"],v["l"]); x["c"]=v["c"]
    return [g[k] for k in sorted(g)][:-1]
def detectar(vv):
    """Devuelve lista de CRT: dict(tipo, dir, i (índice vela que barre), madre (índice vela rango))."""
    out=[]
    for i in range(1,len(vv)):
        # buscar la vela madre: la anterior, o la primera de una serie de velas adentro
        m=i-1; adentro=0
        while m-1>=0 and vv[m]["h"]<=vv[m-1]["h"] and vv[m]["l"]>=vv[m-1]["l"] and adentro<6:
            m-=1; adentro+=1
        M=vv[m]; v=vv[i]
        barreH = v["h"]>M["h"] and v["l"]>=M["l"]; barreL = v["l"]<M["l"] and v["h"]<=M["h"]
        dentro = M["l"]<v["c"]<M["h"]
        if not dentro or not (barreH or barreL): continue
        d = -1 if barreH else 1
        tipo = "3 velas" if adentro==0 else ("Inside bar" if adentro==1 else "Varias velas")
        out.append({"tipo":tipo,"dir":d,"i":i,"m":m})
    return out
def operar(vv,x,tp):
    v=vv[x["i"]]; M=vv[x["m"]]; d=x["dir"]
    ent=v["c"]; stop=v["l"] if d==1 else v["h"]; ries=abs(ent-stop)
    tg = (M["h"] if d==1 else M["l"]) if tp=="TP2" else (M["h"]+M["l"])/2
    if ries<=0 or (d==1 and tg<=ent) or (d==-1 and tg>=ent): return None
    for w in vv[x["i"]+1:x["i"]+30]:
        s = w["l"]<=stop if d==1 else w["h"]>=stop
        t = w["h"]>=tg if d==1 else w["l"]<=tg
        if s: return -1.0
        if t: return abs(tg-ent)/ries
    return None
def fila(n,rs,t0,t1):
    if len(rs)<5: return f"  {n:34s}: {len(rs)} casos"
    v=[r for r,_ in rs]; tercio=(t1-t0)/3
    partes=[[r for r,t in rs if t0+k*tercio<=t<t0+(k+1)*tercio] for k in range(3)]
    ms=sorted(sum(random.choice(v) for _ in v)/len(v) for _ in range(2000))
    f=lambda x: f"{sum(x)/len(x):+.2f}" if x else "—"
    return (f"  {n:34s}: {len(v):4d} · acierto {100*sum(r>0 for r in v)/len(v):3.0f}% · Ø {sum(v)/len(v):+.2f}R "
            f"IC95 [{ms[50]:+.2f},{ms[1949]:+.2f}] · por tercios {f(partes[0])} / {f(partes[1])} / {f(partes[2])}")
if __name__=="__main__":
    for nom,sym in [("ORO (GC=F)","GC=F"),("BTC","BTC-USD")]:
        dd=diarias(sym); ww=semanales(dd)
        print(f"\n===== {nom} · {datetime.date.fromtimestamp(dd[0]['t'])} → {datetime.date.fromtimestamp(dd[-1]['t'])} · {len(dd)} días")
        for tfn,vv in (("DIARIO",dd),("SEMANAL",ww)):
            crts=detectar(vv); t0,t1=vv[0]["t"],vv[-1]["t"]
            # sesgo semanal para el diario: último CRT semanal confirmado antes y no resuelto (aprox: dirección del último CRT semanal en las 2 semanas previas)
            wc=detectar(ww) if tfn=="DIARIO" else []
            wfin=[(ww[x["i"]]["t"]+7*86400, x["dir"]) for x in wc]
            G={}
            for x in crts:
                for tp in ("TP1","TP2"):
                    r=operar(vv,x,tp)
                    if r is None: continue
                    t=vv[x["i"]]["t"]
                    G.setdefault((x["tipo"],tp),[]).append((r,t)); G.setdefault(("TODOS",tp),[]).append((r,t))
                    if tfn=="DIARIO":
                        prev=[d for (tf,d) in wfin if tf<=t<tf+14*86400]
                        if prev:
                            k = "a favor del semanal" if prev[-1]==x["dir"] else "contra el semanal"
                            G.setdefault((x["tipo"]+" · "+k,tp),[]).append((r,t))
            print(f" CRT {tfn}")
            for k in sorted(G,key=lambda k:(k[1],k[0])): print(fila(f"{k[0]} · {k[1]}",G[k],t0,t1))
