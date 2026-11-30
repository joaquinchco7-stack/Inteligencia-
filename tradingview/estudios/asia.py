import sys, bisect, datetime, io, contextlib, random, json
sys.path.insert(0, __import__("os").path.join(__import__("os").path.dirname(__file__), "..", "alertas")); sys.path.insert(0, __import__("os").path.dirname(__file__))
import crt_alerta as C
with contextlib.redirect_stdout(io.StringIO()):
    from casc import velas
from datetime import timezone, timedelta
NY=C.NY
ahora=datetime.datetime.now(timezone.utc).timestamp()
random.seed(7)

def ic(v):
    if len(v)<5: return ""
    ms=[]
    for _ in range(2000):
        s=[random.choice(v) for _ in v]; ms.append(sum(s)/len(s))
    ms.sort(); return f"IC95% [{ms[50]:+.2f}, {ms[1949]:+.2f}]"
def fila(nombre,v,mitad):
    if not v: return f"  {nombre:46s}: —"
    a=[r for r,t in v if t<mitad]; b=[r for r,t in v if t>=mitad]
    rs=[r for r,_ in v]
    m=lambda x: f"{sum(x)/len(x):+.2f}R" if x else "—"
    return (f"  {nombre:46s}: {len(rs):4d} ops · acierto {100*sum(r>0 for r in rs)/len(rs):3.0f}% · Ø {sum(rs)/len(rs):+.2f}R "
            f"{ic(rs)} · 1er año {m(a)} ({len(a)}) · 2do año {m(b)} ({len(b)})")

def operar(h1,ts,t0,dirn,ent,stop,tgt,hmax=72):
    """entrada a cierre de vela en t0 (ya cerrada). Conservador: stop y tp en la misma vela = pérdida."""
    ries=abs(ent-stop)
    if ries<=0: return None
    i=bisect.bisect_left(ts,t0)
    for v in h1[i:]:
        if v["t"]>t0+hmax*3600: return (dirn*(v["c"]-ent))/ries  # cierre por tiempo
        s = v["l"]<=stop if dirn==1 else v["h"]>=stop
        t = v["h"]>=tgt if dirn==1 else v["l"]<=tgt
        if s: return -1.0
        if t: return abs(tgt-ent)/ries
    return None

for a in C.ACTIVOS:
    h1=velas(a["yahoo"]); ts=[v["t"] for v in h1]
    mitad=h1[0]["t"]+(h1[-1]["t"]-h1[0]["t"])/2
    # ── Asia por "día de trading" (día NY que arranca 17:00): Asia = 20:00–00:00 NY
    dias={}
    for v in h1:
        ny=datetime.datetime.fromtimestamp(v["t"],NY)
        dia=(ny+timedelta(hours=7)).date()   # 17:00 NY → 00:00 del día siguiente
        d=dias.setdefault(dia,{"asia":[], "post":[]})
        if 20<=ny.hour<=23: d["asia"].append(v)
        elif 0<=ny.hour<17: d["post"].append(v)
    for d in dias.values():
        if len(d["asia"])>=3:
            d["H"]=max(x["h"] for x in d["asia"]); d["L"]=min(x["l"] for x in d["asia"]); d["fin"]=d["asia"][-1]["t"]+3600
    v4=C.agrupar(h1,"4H",a["tz"],a["shift"]); vd=C.agrupar(h1,"D",a["tz"],a["shift"])
    c4=C.lista_crt(v4,ahora); cd=C.lista_crt(vd,ahora)
    print("\n================", a["nombre"], "·", datetime.datetime.fromtimestamp(h1[0]["t"]).date(), "→", datetime.datetime.fromtimestamp(h1[-1]["t"]).date(), "================")

    # ── A) Probabilidades básicas de Asia (¿qué busca el precio?)
    n=s1=s2=ambos=otro_tras=otro_tras_n=0; cont_dir=dict(a_favor=0,contra=0,n=0)
    for dia,d in dias.items():
        if "H" not in d or len(d["post"])<10: continue
        n+=1
        lon_ny=[x for x in d["post"] if datetime.datetime.fromtimestamp(x["t"],NY).hour<12]
        primero=None
        for x in lon_ny:
            if x["h"]>d["H"] and primero is None: primero="H"
            if x["l"]<d["L"] and primero is None: primero="L"
        bh=any(x["h"]>d["H"] for x in d["post"]); bl=any(x["l"]<d["L"] for x in d["post"])
        s1+= (bh or bl); ambos+= (bh and bl)
        if primero:
            otro_tras_n+=1
            # tras barrer primero un lado, ¿llega al otro antes de las 17:00 NY?
            i0=[k for k,x in enumerate(d["post"]) if (x["h"]>d["H"] if primero=="H" else x["l"]<d["L"])][0]
            resto=d["post"][i0+1:]
            if any((x["l"]<d["L"] if primero=="H" else x["h"]>d["H"]) for x in resto): otro_tras+=1
            # con CRT diario activo: ¿el primer barrido es contra la dirección diaria?
            st=C.estado_en(cd,h1,d["fin"])
            if st:
                cont_dir["n"]+=1
                if (st["dir"]==1 and primero=="L") or (st["dir"]==-1 and primero=="H"): cont_dir["contra"]+=1
                else: cont_dir["a_favor"]+=1
    print(f"A) Días analizados: {n}")
    print(f"   Londres/NY barre al menos un lado de Asia: {100*s1/n:.0f}% · barre los DOS lados: {100*ambos/n:.0f}%")
    print(f"   Después de barrer el primer lado (antes 12:00 NY), llega al OTRO lado antes de las 17:00 NY: {100*otro_tras/max(otro_tras_n,1):.0f}% ({otro_tras}/{otro_tras_n})")
    if cont_dir["n"]:
        print(f"   Con CRT diario activo, el primer barrido es CONTRA la dirección del diario: {100*cont_dir['contra']/cont_dir['n']:.0f}% · a favor: {100*cont_dir['a_favor']/cont_dir['n']:.0f}% ({cont_dir['n']} días)")

    # ── B) CRT de 4H + Asia
    def dia_de(t):
        ny=datetime.datetime.fromtimestamp(t,NY); return (ny+timedelta(hours=7)).date()
    G={}
    for x in c4:
        ny_conf=datetime.datetime.fromtimestamp(x["conf"],NY)
        if not (0< ny_conf.hour + ny_conf.minute/60 <=17): continue   # se confirma en Londres/NY
        d=dias.get(dia_de(x["conf"]-1))
        if not d or "H" not in d: continue
        dd=C.estado_en(cd,h1,x["conf"]); ali= dd is not None and dd["dir"]==x["dir"]
        pre=[v for v in d["post"] if v["t"]+3600<=x["conf"]]
        sweptL=any(v["l"]<d["L"] for v in pre); sweptH=any(v["h"]>d["H"] for v in pre)
        opp = sweptL if x["dir"]==1 else sweptH      # barrió la liquidez contraria (la "buena")
        fav = sweptH if x["dir"]==1 else sweptL      # ya tomó la liquidez del lado objetivo
        mecha = (x["inv"]<d["L"]) if x["dir"]==1 else (x["inv"]>d["H"])  # la mecha de la vela 2 barrió Asia
        r=operar(h1,ts,x["conf"],x["dir"],x["c2"],x["inv"],x["tgt"])
        if r is None: continue
        mid=(x["crh"]+x["crl"])/2
        tp1=mid if ((x["dir"]==1 and mid>x["c2"]) or (x["dir"]==-1 and mid<x["c2"])) else (x["c2"]+x["tgt"])/2
        r1=operar(h1,ts,x["conf"],x["dir"],x["c2"],x["inv"],tp1)
        hny=datetime.datetime.fromtimestamp(x["ini2"],NY).hour
        for pref,cond in [("todos",True),("alineado D",ali)]:
            if not cond: continue
            for nombre,c2 in [("base",True),("barrió Asia CONTRARIA antes",opp and not fav),("NO barrió la contraria",not opp),
                              ("ya tomó Asia del lado objetivo",fav),("mecha vela 2 barrió Asia contraria",mecha)]:
                if c2:
                    G.setdefault((pref,nombre,"TP2"),[]).append((r,x["conf"]))
                    if r1 is not None: G.setdefault((pref,nombre,"TP1"),[]).append((r1,x["conf"]))
            if a["clave"] and hny in (1,5,9) and mecha:
                G.setdefault((pref,"vela clave + mecha barrió Asia","TP2"),[]).append((r,x["conf"]))
                if r1 is not None: G.setdefault((pref,"vela clave + mecha barrió Asia","TP1"),[]).append((r1,x["conf"]))
    print("B) CRT de 4H confirmado en Londres/NY, entrada al cierre de la vela 2, stop en la mecha")
    for k in sorted(G, key=lambda k:(k[0],k[2],k[1]!="base",k[1])):
        print(fila(f"{k[0]} · {k[1]} · {k[2]}",G[k],mitad))

    # ── C) Modelo puro de Asia: barre un lado y vuelve a cerrar adentro → objetivo el otro lado
    M={}
    for dia,d in dias.items():
        if "H" not in d: continue
        st=C.estado_en(cd,h1,d["fin"])
        lon=[v for v in d["post"] if datetime.datetime.fromtimestamp(v["t"],NY).hour<12]
        lado=None; ext=None
        for v in lon:
            if lado is None:
                if v["l"]<d["L"]: lado="L"; ext=v["l"]
                elif v["h"]>d["H"]: lado="H"; ext=v["h"]
                if lado is None: continue
            else:
                ext = min(ext,v["l"]) if lado=="L" else max(ext,v["h"])
            # confirmación: cierre de 1H de vuelta adentro del rango
            dentro = v["c"]>d["L"] if lado=="L" else v["c"]<d["H"]
            if dentro:
                dirn= 1 if lado=="L" else -1
                tgt2= d["H"] if dirn==1 else d["L"]; tgt1=(d["H"]+d["L"])/2
                if (dirn==1 and v["c"]>=tgt1) or (dirn==-1 and v["c"]<=tgt1): break
                t=v["t"]+3600
                r2=operar(h1,ts,t,dirn,v["c"],ext,tgt2,24); r1=operar(h1,ts,t,dirn,v["c"],ext,tgt1,24)
                ali= st is not None and st["dir"]==dirn; contra = st is not None and st["dir"]==-dirn
                for nombre,cnd in [("todos",True),("a favor del CRT diario",ali),("en contra del CRT diario",contra),("sin CRT diario",st is None)]:
                    if cnd:
                        if r2 is not None: M.setdefault((nombre,"TP otro lado de Asia"),[]).append((r2,t))
                        if r1 is not None: M.setdefault((nombre,"TP 50% de Asia"),[]).append((r1,t))
                break
    print("C) Modelo Asia: Londres/NY barre un lado (antes 12:00 NY) y la vela de 1H cierra de nuevo adentro → entrada; stop en el extremo del barrido")
    for k in sorted(M):
        print(fila(f"{k[0]} · {k[1]}",M[k],mitad))
