import sys
from PIL import Image, ImageEnhance, ImageFilter, ImageDraw, ImageFont
F="/usr/share/fonts/opentype/inter/"
def font(n,s): return ImageFont.truetype(F+n,s)
W,H=1080,1920
def make(src,out,title,sub,tags,accent):
    im=Image.open(src).convert("RGB").resize((W,H),Image.LANCZOS)
    im=ImageEnhance.Contrast(im).enhance(1.12)
    im=ImageEnhance.Color(im).enhance(1.08)
    im=ImageEnhance.Brightness(im).enhance(1.03)
    im=im.filter(ImageFilter.UnsharpMask(2,90,3))
    # gradients
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
    for y in range(320): d.line([(0,y),(W,y)],fill=(0,0,0,int(170*(1-y/320))))
    for y in range(700): d.line([(0,H-y),(W,H-y)],fill=(0,0,0,int(235*(1-y/700)**1.3)))
    im=Image.alpha_composite(im.convert("RGBA"),ov); d=ImageDraw.Draw(im)
    # header
    d.text((W//2,95),"PUERTO SHOP",font=font("Inter-Black.otf",64),fill="white",anchor="mm")
    d.text((W//2,150),"S A N T A   F E   ·   A R G E N T I N A",font=font("Inter-Medium.otf",24),fill=(220,220,220),anchor="mm")
    d.rounded_rectangle([W//2-40,180,W//2+40,186],3,fill=accent)
    # bottom
    y=H-470
    d.text((70,y),sub.upper(),font=font("Inter-SemiBold.otf",30),fill=accent)
    d.text((66,y+40),title,font=font("Inter-Black.otf",86),fill="white")
    x=70; ty=y+165; tf=font("Inter-SemiBold.otf",30)
    for t in tags:
        w=d.textlength(t,font=tf)
        d.rounded_rectangle([x,ty,x+w+44,ty+60],30,outline=(255,255,255,200),width=2)
        d.text((x+22,ty+30),t,font=tf,fill="white",anchor="lm"); x+=w+60
    d.rounded_rectangle([70,H-200,W-70,H-90],55,fill=accent)
    d.text((W//2,H-145),"CONSULTÁ PRECIO POR DM",font=font("Inter-ExtraBold.otf",40),fill=(15,15,15),anchor="mm")
    im.convert("RGB").save(out,quality=95)
if __name__=="__main__":
    import argparse
    a=argparse.ArgumentParser(description="Placa de historia Puerto Shop SF")
    a.add_argument("foto"); a.add_argument("salida")
    a.add_argument("--modelo",required=True); a.add_argument("--color",default="")
    a.add_argument("--tags",default="Traído de Miami,Revisado,Garantía")
    a.add_argument("--acento",default="240,240,240")
    x=a.parse_args()
    make(x.foto,x.salida,x.modelo,x.color,x.tags.split(","),tuple(int(v) for v in x.acento.split(",")))
