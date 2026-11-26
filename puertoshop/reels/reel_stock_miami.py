"""Reel 'Llegó stock de Miami' – Puerto Shop SF.
Uso: python3 reel_stock_miami.py <master_sdr_1080x1920.mp4> <carpeta_trabajo> <salida.mp4>
El master es el video crudo ya convertido de HDR a SDR 1080x1920 (ver README)."""
import subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
SRC, WD, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(WD, exist_ok=True)
F = "/usr/share/fonts/opentype/inter/"
W, H, FPS = 1080, 1920, 30
LILA = "&HFFAAC4&"   # ASS BGR -> (196,170,255)
def run(c): subprocess.run(c, check=True)

HEAD = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Big,Inter Black,128,&H00FFFFFF,&H00FFFFFF,&H50000000,&H80000000,0,0,0,0,100,100,-2,0,1,3,5,5,60,60,0
Style: Box,Inter Black,92,&H00141414,&H00FFFFFF,{LILA},{LILA},0,0,0,0,100,100,0,0,3,22,0,5,60,60,0
Style: Tag,Inter ExtraBold,48,{LILA},&H00FFFFFF,&H40000000,&H80000000,0,0,0,0,100,100,6,0,1,3,3,2,70,70,520
Style: Model,Inter Black,108,&H00FFFFFF,&H00FFFFFF,&H50000000,&H80000000,0,0,0,0,100,100,-2,0,1,3,5,2,70,70,390
Style: Chip,Inter ExtraBold,52,&H00141414,&H00FFFFFF,&H00FFFFFF,&H00FFFFFF,0,0,0,0,100,100,0,0,3,16,0,2,70,70,300
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
POP = r"{\fad(60,120)\fscx55\fscy55\t(0,170,\fscx108\fscy108)\t(170,260,\fscx100\fscy100)}"
def t(s): return f"0:00:{s:05.2f}"
def ev(st, a, b, txt, pos=None):
    p = f"{{\\pos({pos[0]},{pos[1]})}}" if pos else ""
    return f"Dialogue: 0,{t(a)},{t(b)},{st},,0,0,0,,{p}{POP}{txt}\n"

# (inicio, fin, velocidad, eventos de texto)
SEGS = [
 (0.0, 3.4, 1.0, lambda d: ev("Big",0.05,d,"LLEGÓ STOCK",(540,820)) + ev("Box",0.45,d,"DESDE MIAMI",(540,975))),
 (7.0, 11.2, 1.35, lambda d: ev("Tag",0.1,d,"DEEP PURPLE") + ev("Model",0.2,d,"iPhone 14 Pro")),
 (12.3, 16.6, 1.15, lambda d: ev("Chip",0.25,d,"Revisado uno por uno")),
 (23.0, 29.6, 1.3, lambda d: ev("Tag",0.1,d,"SPACE BLACK") + ev("Model",0.2,d,"iPhone 14 Pro") + ev("Chip",0.9,d,"Caja + accesorios Apple")),
 (32.2, 38.6, 1.2, lambda d: ev("Tag",0.1,d,"WHITE TITANIUM") + ev("Model",0.2,d,"iPhone 15 Pro") + ev("Chip",0.9,d,"Estado impecable")),
]
# marca fija arriba
bug = Image.new("RGBA", (W, H), (0,0,0,0)); d = ImageDraw.Draw(bug)
for y in range(260): d.line([(0,y),(W,y)], fill=(0,0,0,int(110*(1-y/260))))
for y in range(800): d.line([(0,H-y),(W,H-y)], fill=(0,0,0,int(150*(1-y/800)**1.5)))
d.text((W//2,118),"PUERTO SHOP",font=ImageFont.truetype(F+"Inter-Black.otf",50),fill="white",anchor="mm")
d.text((W//2,162),"S A N T A   F E",font=ImageFont.truetype(F+"Inter-SemiBold.otf",22),fill=(230,230,230),anchor="mm")
bug.save(f"{WD}/bug.png")

parts = []
for i,(a,b,sp,txt) in enumerate(SEGS):
    dur = (b-a)/sp
    open(f"{WD}/s{i}.ass","w").write(HEAD + txt(dur))
    zoom = "z='if(lt(on,7),1.16-0.12*on/7,1.04+0.0009*(on-7))':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps=30"
    vf = (f"setpts=(PTS-STARTPTS)/{sp},fps={FPS},zoompan={zoom},eq=contrast=1.06:gamma=0.96:saturation=1.05,"
          f"vignette=PI/5,ass={WD}/s{i}.ass:fontsdir={F}")
    o = f"{WD}/p{i}.mp4"
    run(["ffmpeg","-v","error","-y","-ss",str(a),"-to",str(b),"-i",SRC,"-i",f"{WD}/bug.png","-an",
         "-filter_complex",f"[0:v]{vf}[v];[v][1:v]overlay=0:0[o]","-map","[o]","-c:v","libx264","-crf","12","-preset","fast",o])
    parts.append((o,dur))

# placa final sobre un fotograma desenfocado del 15 Pro
run(["ffmpeg","-v","error","-y","-ss","35","-i",SRC,"-frames:v","1",f"{WD}/bg.png"])
bg = Image.open(f"{WD}/bg.png").convert("RGB").filter(ImageFilter.GaussianBlur(28))
bg = ImageEnhance.Brightness(bg).enhance(0.35).convert("RGBA"); d = ImageDraw.Draw(bg)
fb = lambda s: ImageFont.truetype(F+"Inter-Black.otf",s); fs = lambda s: ImageFont.truetype(F+"Inter-SemiBold.otf",s)
d.text((W//2,640),"PUERTO SHOP",font=fb(110),fill="white",anchor="mm")
d.text((W//2,730),"S A N T A   F E   ·   A R G E N T I N A",font=fs(30),fill=(225,225,225),anchor="mm")
d.rounded_rectangle([W//2-50,780,W//2+50,788],4,fill=(196,170,255))
y=900
for line in ["iPhone traídos de Miami","Sellados y usados revisados","Envíos a todo el país"]:
    d.text((W//2,y),line,font=fs(48),fill="white",anchor="mm"); y+=78
d.rounded_rectangle([110,1250,W-110,1380],65,fill=(37,211,102))
d.text((W//2,1315),"WhatsApp 342 541 8274",font=fb(52),fill="white",anchor="mm")
d.text((W//2,1460),"o escribinos por DM",font=fs(40),fill=(220,220,220),anchor="mm")
bg.convert("RGB").save(f"{WD}/end.png")
END=3.2
run(["ffmpeg","-v","error","-y","-loop","1","-t",str(END),"-i",f"{WD}/end.png","-vf",
     "zoompan=z='1.0+0.0012*on':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps=30,format=yuv420p",
     "-c:v","libx264","-crf","12","-preset","fast",f"{WD}/pend.mp4"])
parts.append((f"{WD}/pend.mp4",END))

# unir con transiciones
TR = ["zoomin","slideup","smoothleft","smoothleft","fadeblack"]; TD=[0.25,0.22,0.22,0.22,0.4]
cmd=["ffmpeg","-v","error","-y"]
for p,_ in parts: cmd += ["-i",p]
fc=""; last="0:v"; off=0
for k in range(1,len(parts)):
    off += parts[k-1][1] - TD[k-1] if k==1 else parts[k-1][1] - TD[k-1]
    if k>1: pass
    fc += f"[{last}][{k}:v]xfade=transition={TR[k-1]}:duration={TD[k-1]}:offset={off:.3f}[x{k}];"
    last=f"x{k}"
total = sum(d for _,d in parts) - sum(TD)
cmd += ["-f","lavfi","-i","anullsrc=r=48000:cl=stereo","-filter_complex",fc.rstrip(";"),
        "-map",f"[{last}]","-map",f"{len(parts)}:a","-t",f"{total:.3f}",
        "-c:v","libx264","-preset","slow","-crf","16","-profile:v","high","-pix_fmt","yuv420p",
        "-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709",
        "-c:a","aac","-b:a","128k","-movflags","+faststart",OUT]
run(cmd)
print("ok", round(total,2), "s")
