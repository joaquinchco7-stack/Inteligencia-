"""Reel 'Llegó stock desde Miami' v2, inspirado en el video de referencia del cliente:
- título fijo arriba en dos tonos (grande crema + chico blanco), minúsculas
- contador 01/03 + etiqueta grande abajo que cambia en cada toma
- tomas cortas, zoom de impacto, 'frame break' (video en tarjeta sobre fondo desenfocado),
  'pull-back reveal' al final, cortes con zoom-through, color oscuro y contrastado.
Uso: python3 reel_estilo_referencia.py <master_sdr.mp4> <carpeta_trabajo> <salida.mp4>"""
import subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
SRC, WD, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(WD, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
F = "/usr/share/fonts/opentype/inter/"
W, H, FPS = 1080, 1920, 30
def run(c): subprocess.run(c, check=True)

GRADE = "eq=brightness=-0.035:contrast=1.16:saturation=0.92:gamma=0.92,curves=all='0/0 0.12/0.07 0.5/0.48 1/0.97',vignette=PI/4.2"
ZPUNCH = "zoompan=z='if(lt(on,6),1.18-0.13*on/6,1.05+0.0011*(on-6))':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps=30"
ZVERT  = "zoompan=z='1.0+0.0035*on':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps=30"

# máscara de esquinas redondeadas para la tarjeta
CW, CH = 820, 1458
m = Image.new("L", (CW*4, CH*4), 0); ImageDraw.Draw(m).rounded_rectangle([0,0,CW*4-1,CH*4-1], 64*4, fill=255)
m.resize((CW, CH), Image.LANCZOS).save(f"{WD}/mask.png")

def card(expr_scale):
    """fondo desenfocado oscuro + video en tarjeta redondeada que escala según expr_scale(t)"""
    return (f"[0:v]split[a][b];[a]scale=270:480,boxblur=12:2,scale=1080:1920,eq=brightness=-0.22[bg];"
            f"[b]scale={CW}:{CH}:force_original_aspect_ratio=increase,crop={CW}:{CH},format=rgba[c0];"
            f"[1:v]format=gray[mk];[c0][mk]alphamerge[c1];"
            f"[c1]scale=w='{CW}*({expr_scale})':h='{CH}*({expr_scale})':eval=frame[c2];"
            f"[bg][c2]overlay=x='(W-w)/2':y='(H-h)/2':eval=frame[v]")

# (inicio, fin, velocidad, tipo)
SEGS = [
 (0.0, 2.7, 1.0, "punch"),    # mesa con todo el stock + mate
 (7.2, 10.4, 1.4, "card_in"), # señala los Deep Purple (frame break)
 (12.4, 16.2, 1.2, "punch"),  # Deep Purple en mano
 (17.0, 19.6, 1.3, "punch"),  # reflejo de pantalla
 (23.2, 29.4, 1.35, "vert"),  # Space Black (acercamiento tipo vertigo)
 (32.4, 38.4, 1.25, "pull"),  # White Titanium + pull-back reveal
]
parts = []
for i, (a, b, sp, kind) in enumerate(SEGS):
    dur = (b - a) / sp
    o = f"{WD}/q{i}.mp4"
    pre = f"setpts=(PTS-STARTPTS)/{sp},fps={FPS},"
    if kind in ("punch", "vert"):
        fc = f"[0:v]{pre}{ZPUNCH if kind=='punch' else ZVERT},{GRADE}[v]"
        inputs = ["-ss", str(a), "-to", str(b), "-i", SRC]
    elif kind == "card_in":
        fc = f"[0:v]{pre}null[s];" + card("min(1,0.55+0.45*t/0.35)+0.012*t").replace("[0:v]split", "[s]split")
        fc = fc.replace("[v]", f"[g];[g]{GRADE}[v]")
        inputs = ["-ss", str(a), "-to", str(b), "-i", SRC, "-loop", "1", "-i", f"{WD}/mask.png"]
    else:  # pull: pantalla completa y en el último segundo se encoge a tarjeta
        T0 = dur - 1.0
        s = f"if(lt(t,{T0}),1.32,1.32-0.32*min(1,(t-{T0})/0.45))"
        fc = f"[0:v]{pre}null[s];" + card(s).replace("[0:v]split", "[s]split")
        fc = fc.replace("[v]", f"[g];[g]{GRADE}[v]")
        inputs = ["-ss", str(a), "-to", str(b), "-i", SRC, "-loop", "1", "-i", f"{WD}/mask.png"]
    run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", fc, "-map", "[v]", "-t", f"{dur:.3f}",
         "-an", "-c:v", "libx264", "-crf", "12", "-preset", "fast", o])
    parts.append((o, dur))

# placa final
LOGO = Image.open(os.path.join(HERE, "..", "marca", "logo_circulo.png"))
run(["ffmpeg","-v","error","-y","-ss","35","-i",SRC,"-frames:v","1",f"{WD}/bg.png"])
bg = Image.open(f"{WD}/bg.png").convert("RGB").filter(ImageFilter.GaussianBlur(30))
bg = ImageEnhance.Brightness(bg).enhance(0.28).convert("RGBA")
bg.alpha_composite(LOGO.resize((460,460), Image.LANCZOS), (W//2-230, 300))
bg.convert("RGB").save(f"{WD}/end.png")
END = 3.4
run(["ffmpeg","-v","error","-y","-loop","1","-t",str(END),"-i",f"{WD}/end.png","-vf",
     "zoompan=z='1.0+0.001*on':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps=30,format=yuv420p",
     "-c:v","libx264","-crf","12","-preset","fast",f"{WD}/qend.mp4"])
parts.append((f"{WD}/qend.mp4", END))

# unir: cortes zoom-through
TR = ["zoomin"]*5 + ["fadeblack"]; TD = [0.18]*5 + [0.35]
starts = [0.0]; off = 0.0; fc = ""; last = "0:v"
for k in range(1, len(parts)):
    off += parts[k-1][1] - TD[k-1]; starts.append(off)
    fc += f"[{last}][{k}:v]xfade=transition={TR[k-1]}:duration={TD[k-1]}:offset={off:.3f}[x{k}];"; last = f"x{k}"
total = starts[-1] + parts[-1][1]

# textos (un solo ASS sobre toda la línea de tiempo)
CREMA, BLANCO = "&H0090E8F5&", "&H00FFFFFF&"
HEAD = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: TBig,Inter ExtraBold,96,{CREMA},&H00FFFFFF,&H70000000,&H90000000,0,0,0,0,100,100,-3,0,1,1.5,5,8,40,40,0
Style: TSmall,Inter ExtraBold,56,{BLANCO},&H00FFFFFF,&H70000000,&H90000000,0,0,0,0,100,100,-2,0,1,1.5,4,8,40,40,0
Style: Num,Inter Bold,40,{BLANCO},&H00FFFFFF,&H70000000,&H90000000,0,0,0,0,100,100,1,0,1,1.2,3,2,40,40,0
Style: LBig,Inter ExtraBold,112,{CREMA},&H00FFFFFF,&H70000000,&H90000000,0,0,0,0,100,100,-4,0,1,1.5,5,2,40,40,0
Style: LSmall,Inter ExtraBold,60,{BLANCO},&H00FFFFFF,&H70000000,&H90000000,0,0,0,0,100,100,-2,0,1,1.5,4,2,40,40,0
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
def tc(s): s=max(0,s); return f"0:{int(s//60):02d}:{s%60:05.2f}"
POP = r"{\fad(40,90)\fscx70\fscy70\t(0,140,\fscx104\fscy104)\t(140,220,\fscx100\fscy100)}"
ev = []
def add(st, a, b, txt, x, y): ev.append(f"Dialogue: 0,{tc(a)},{tc(b)},{st},,0,0,0,,{{\\pos({x},{y})}}{POP}{txt}")
endv = starts[-1]
add("TBig", 0.05, endv, "llegó stock", 540, 300)
add("TSmall", 0.35, endv, "desde miami", 540, 405)
LAB = {1:("01/03","iphone 14 pro","deep purple"), 2:("01/03","iphone 14 pro","deep purple"),
       3:("","revisados","uno por uno"), 4:("02/03","iphone 14 pro","space black"),
       5:("03/03","iphone 15 pro","white titanium")}
for k,(num,sm,big) in LAB.items():
    a = starts[k] + 0.05; b = starts[k+1] if k+1 < len(starts) else endv
    if k == 2: a = starts[1] + 0.05  # misma etiqueta sigue, no repetir pop
    if k == 1: b = starts[3]
    if k == 2: continue
    if num: add("Num", a, b, num, 540, 1345)
    add("LSmall", a+0.05, b, sm, 540, 1435)
    add("LBig", a+0.3, b, big, 540, 1560)
# placa final
e0 = endv + 0.2
add("LSmall", e0, total, "envíos a todo el país", 540, 960)
add("LBig", e0+0.25, total, "escribinos", 540, 1110)
add("TSmall", e0+0.5, total, "whatsapp 342 541 8274", 540, 1165)
add("Num", e0+0.7, total, "o por dm  ·  santa fe", 540, 1330)
open(f"{WD}/textos.ass","w").write(HEAD + "\n".join(ev) + "\n")

# logo chico arriba durante el video (no en la placa final)
lg = LOGO.resize((150,150), Image.LANCZOS); lg.save(f"{WD}/logo150.png")
cmd = ["ffmpeg","-v","error","-y"]
for p,_ in parts: cmd += ["-i", p]
n = len(parts)
cmd += ["-i", f"{WD}/logo150.png", "-f","lavfi","-i","anullsrc=r=48000:cl=stereo"]
fc += (f"[{n}:v]format=rgba[lg];[{last}][lg]overlay=x=(W-w)/2:y=60:enable='lt(t,{endv:.2f})'[y];"
       f"[y]ass={WD}/textos.ass:fontsdir={F}[out]")
cmd += ["-filter_complex", fc, "-map","[out]","-map",f"{n+1}:a","-t",f"{total:.3f}",
        "-c:v","libx264","-preset","slow","-crf","16","-profile:v","high","-pix_fmt","yuv420p",
        "-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709",
        "-c:a","aac","-b:a","128k","-movflags","+faststart", OUT]
run(cmd)
print("ok", round(total,2), "s")
