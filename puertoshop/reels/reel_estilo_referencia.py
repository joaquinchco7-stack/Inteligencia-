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

# placa final ordenada, con íconos de WhatsApp e Instagram, entrando en cascada
LOGO = Image.open(os.path.join(HERE, "..", "marca", "logo_circulo.png"))
FA = os.path.join(HERE, "..", "marca", "fonts")
fa_b = lambda s: ImageFont.truetype(os.path.join(FA, "fa-brands-400.ttf"), s)
fa_s = lambda s: ImageFont.truetype(os.path.join(FA, "fa-solid-900.ttf"), s)
fi = lambda n, s: ImageFont.truetype(F + n, s)
CREMA_RGB = (245, 232, 144)
run(["ffmpeg","-v","error","-y","-ss","35","-i",SRC,"-frames:v","1",f"{WD}/bg.png"])
base = Image.open(f"{WD}/bg.png").convert("RGB").filter(ImageFilter.GaussianBlur(34))
base = ImageEnhance.Brightness(base).enhance(0.26).convert("RGBA")
base.alpha_composite(LOGO.resize((400,400), Image.LANCZOS), (W//2-200, 150))
base.convert("RGB").save(f"{WD}/end_base.png")
def layer(): return Image.new("RGBA", (W, H), (0,0,0,0))
def icon_circle(img, cx, cy, r, fill, glyph, font, color):
    if fill == "ig":  # degradé de Instagram
        g = Image.new("RGBA", (2*r, 2*r)); gd = ImageDraw.Draw(g)
        stops = [(254,218,117),(250,126,30),(214,41,118),(150,47,191),(79,91,213)]
        for y in range(2*r):
            t = y/(2*r-1)*(len(stops)-1); i = min(int(t), len(stops)-2); f = t-i
            c = tuple(int(stops[i][k]*(1-f)+stops[i+1][k]*f) for k in range(3))
            gd.line([(0,2*r-1-y),(2*r,2*r-1-y)], fill=c+(255,))
        m = Image.new("L", (8*r, 8*r), 0); ImageDraw.Draw(m).ellipse([0,0,8*r-1,8*r-1], fill=255)
        g.putalpha(m.resize((2*r,2*r), Image.LANCZOS)); img.alpha_composite(g, (cx-r, cy-r))
    else:
        ImageDraw.Draw(img).ellipse([cx-r, cy-r, cx+r, cy+r], fill=fill)
    ImageDraw.Draw(img).text((cx, cy), glyph, font=font, fill=color, anchor="mm")
L = []
im = layer(); d = ImageDraw.Draw(im)
d.text((W//2, 640), "iPhone traídos de Miami", font=fi("Inter-ExtraBold.otf", 68), fill="white", anchor="mm")
L.append((im, 0.15))
im = layer(); d = ImageDraw.Draw(im)
d.text((W//2, 712), "sellados y usados · revisados uno por uno", font=fi("Inter-SemiBold.otf", 36), fill=CREMA_RGB, anchor="mm")
L.append((im, 0.3))
im = layer(); d = ImageDraw.Draw(im)
d.rounded_rectangle([100, 800, W-100, 1290], 44, fill=(255,255,255,26), outline=(255,255,255,55), width=2)
d.line([(150, 963), (W-150, 963)], fill=(255,255,255,45), width=2)
d.line([(150, 1127), (W-150, 1127)], fill=(255,255,255,45), width=2)
L.append((im, 0.4))
ROWS = [(881, (37,211,102), "", fa_b(56), "white", "WhatsApp", "342 541 8274"),
        (1045, "ig", "", fa_b(56), "white", "Instagram", "@puertoshopsf"),
        (1209, CREMA_RGB, "", fa_s(46), (20,20,20), "Santa Fe, Argentina", "Envíos a todo el país")]
for k, (cy, fill, gl, fnt, col, cap, val) in enumerate(ROWS):
    im = layer(); d = ImageDraw.Draw(im)
    icon_circle(im, 205, cy, 50, fill, gl, fnt, col)
    d.text((290, cy-24), cap, font=fi("Inter-Medium.otf", 30), fill=(200,200,200), anchor="lm")
    d.text((290, cy+20), val, font=fi("Inter-ExtraBold.otf", 50), fill="white", anchor="lm")
    L.append((im, 0.55 + 0.17*k))
im = layer(); d = ImageDraw.Draw(im)
d.rounded_rectangle([140, 1390, W-140, 1510], 60, fill=CREMA_RGB)
d.text((W//2, 1450), "escribinos y reservá el tuyo", font=fi("Inter-ExtraBold.otf", 46), fill=(18,18,18), anchor="mm")
L.append((im, 1.15))
END = 4.2
cmd = ["ffmpeg","-v","error","-y","-loop","1","-t",str(END),"-i",f"{WD}/end_base.png"]
fc = "[0:v]zoompan=z='1.0+0.0008*on':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps=30[b0];"
for k, (im, t0) in enumerate(L):
    p = f"{WD}/end_l{k}.png"; im.save(p); cmd += ["-loop","1","-t",str(END),"-i",p]
    fc += (f"[{k+1}:v]format=rgba,fade=in:st={t0}:d=0.35:alpha=1[l{k}];"
           f"[b{k}][l{k}]overlay=x=0:y='42*max(0,1-(t-{t0})/0.35)':eval=frame[b{k+1}];")
fc += f"[b{len(L)}]format=yuv420p[v]"
run(cmd + ["-filter_complex", fc, "-map", "[v]", "-r", "30", "-c:v","libx264","-crf","12","-preset","fast",f"{WD}/qend.mp4"])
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
ev = []
def add(st, a, b, txt, x, y):
    anim = f"{{\\move({x},{y+45},{x},{y},0,260)\\fad(70,120)\\blur8\\t(0,260,\\blur0)}}"
    ev.append(f"Dialogue: 0,{tc(a)},{tc(b)},{st},,0,0,0,,{anim}{txt}")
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
    add("LSmall", a+0.05, b, sm, 540, 1435)
    add("LBig", a+0.3, b, big, 540, 1560)
open(f"{WD}/textos.ass","w").write(HEAD + "\n".join(ev) + "\n")

# logo chico arriba durante el video (no en la placa final)
lg = LOGO.resize((150,150), Image.LANCZOS); lg.save(f"{WD}/logo150.png")
cmd = ["ffmpeg","-v","error","-y"]
for p,_ in parts: cmd += ["-i", p]
n = len(parts)
cmd += ["-i", f"{WD}/logo150.png", "-f","lavfi","-i","anullsrc=r=48000:cl=stereo"]
fc += (f"[{n}:v]format=rgba[lg];[{last}][lg]overlay=x=(W-w)/2:y=60:enable='lt(t,{endv:.2f})'[y];"
       f"[y]ass={WD}/textos.ass:fontsdir={F},noise=alls=3:allf=t,unsharp=3:3:0.35[out]")
cmd += ["-filter_complex", fc, "-map","[out]","-map",f"{n+1}:a","-t",f"{total:.3f}",
        "-c:v","libx264","-preset","slow","-crf","18","-maxrate","16M","-bufsize","32M","-profile:v","high","-pix_fmt","yuv420p",
        "-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709",
        "-c:a","aac","-b:a","128k","-movflags","+faststart", OUT]
run(cmd)
print("ok", round(total,2), "s")
