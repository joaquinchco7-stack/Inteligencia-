"""Carga velas de 1H de Dukascopy (archivos mensuales BID_candles_hour_1.bi5 ya bajados)."""
import lzma, struct, os, glob, datetime
from datetime import timezone
def cargar(carpeta, sym):
    out=[]
    for f in sorted(glob.glob(os.path.join(carpeta, f"{sym}_*.bi5"))):
        _, y, m = os.path.basename(f)[:-4].split("_"); y=int(y); m=int(m)
        raw=open(f,"rb").read()
        if not raw: continue
        d=lzma.decompress(raw); base=datetime.datetime(y, m+1, 1, tzinfo=timezone.utc).timestamp()
        for i in range(len(d)//24):
            t,o,c,l,h,vol=struct.unpack(">5if", d[i*24:(i+1)*24])
            if vol==0 and o==c==l==h: continue      # velas vacías (mercado cerrado)
            out.append({"t":int(base+t),"o":o,"h":h,"l":l,"c":c})
    # escala: Dukascopy guarda enteros (oro /1000, BTC /10, forex /100000)
    esc = 1000.0 if (sym in ("XAUUSD","XAGUSD") or sym.endswith("JPY") or "IDX" in sym) else 10.0 if sym in ("BTCUSD","ETHUSD") else 100000.0
    for v in out:
        for k in "ohlc": v[k]/=esc
    return out

def cargar_min(carpeta, sym, fecha):
    """Velas de 1 minuto de un día (archivo diario BID_candles_min_1.bi5, fecha = date UTC)."""
    f=os.path.join(carpeta, "min", f"{sym}_{fecha:%Y%m%d}.bi5")
    if not os.path.exists(f): return None
    raw=open(f,"rb").read()
    if not raw: return []
    d=lzma.decompress(raw); base=datetime.datetime(fecha.year,fecha.month,fecha.day,tzinfo=timezone.utc).timestamp()
    out=[]
    for i in range(len(d)//24):
        t,o,c,l,h,vol=struct.unpack(">5if", d[i*24:(i+1)*24])
        if vol==0 and o==c==l==h: continue
        esc = 1000.0 if sym=="XAUUSD" else 10.0 if sym=="BTCUSD" else 1e5
        out.append({"t":int(base+t),"o":o/esc,"h":h/esc,"l":l/esc,"c":c/esc})
    return out
