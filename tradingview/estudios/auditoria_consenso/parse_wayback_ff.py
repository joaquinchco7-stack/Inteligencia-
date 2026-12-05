"""Lee snapshots de Wayback del calendario de Forex Factory (JSON guardado por Firecrawl) y extrae, para CPI m/m y
Non-Farm Employment Change (USD), el día, actual, forecast y previous tal como estaban AL MOMENTO DEL SNAPSHOT.
Uso: python3 -I parse_wayback_ff.py archivo1.json [archivo2.json ...]  → imprime CSV"""
import json, re, sys
OBJ = {"CPI m/m": "CPI", "Non-Farm Employment Change": "NFP"}
DIA = re.compile(r"^(Sun|Mon|Tue|Wed|Thu|Fri|Sat)([A-Z][a-z]{2} \d{1,2})")
TAB = re.compile(r"\*\*Actual\*\*\s*([^|]*)\|\s*\*\*Forecast\*\*\s*([^|]*)\|\s*\*\*Previous\*\*\s*([^|]*)\|")
print("snapshot,url_tipo,evento,dia_en_snapshot,ultima_hora_vista,actual_en_snapshot,forecast_en_snapshot,previous_en_snapshot")
for f in sys.argv[1:]:
    d = json.load(open(f)); url = d["metadata"]["url"]; ts = re.search(r"/web/(\d{14})", url).group(1)
    L = [l.strip() for l in d.get("markdown", "").splitlines() if l.strip() and not l.startswith("![") and not l.startswith("| ---")]
    dia = hora = None; cur = None
    for i, l in enumerate(L):
        m = DIA.match(l)
        if m: dia = m.group(2)
        h = re.search(r"(\d{1,2}:\d{2}[ap]m)", l)
        if h and len(l) < 40: hora = h.group(1)
        if l in OBJ and cur != "USD-skip":
            # buscar la tabla siguiente y la moneda previa
            mon = next((L[j] for j in range(i - 1, max(-1, i - 4), -1) if re.fullmatch(r"[A-Z]{3}", L[j]) or L[j].endswith(" USD")), "")
            if "USD" not in mon: continue
            for j in range(i + 1, min(len(L), i + 5)):
                t = TAB.search(L[j])
                if t:
                    a, fc, pv = (x.strip() for x in t.groups())
                    print(f"{ts},{'calendar.php' if 'calendar.php' in url else 'calendar'},{OBJ[l]},{dia},{hora},{a},{fc},{pv}")
                    break
