import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
S=3; w,h=540,132; W,H=w*S,h*S; F=lambda n,s: ImageFont.truetype(f"../kit/fonts/{n}",int(s*S))
g=np.linspace(0,1,H)[:,None,None]; rng=np.random.default_rng(3); gr=cv2.GaussianBlur(rng.normal(0,9,(H,W)).astype(np.float32),(0,0),1.6)[...,None]
im=Image.fromarray(np.broadcast_to(np.clip(np.array([254,251,245])*(1-g)+np.array([241,235,224])*g+gr,0,255),(H,W,3)).astype(np.uint8).copy()).convert("RGBA"); d=ImageDraw.Draw(im)
c=30*S; poly=lambda o:[(c+o*.4,o),(W-c-o*.4,o),(W-o,c+o*.4),(W-o,H-c-o*.4),(W-c-o*.4,H-o),(c+o*.4,H-o),(o,H-c-o*.4),(o,c+o*.4)]
p=poly(9*S); d.line(p+[p[0]],fill=(200,170,110),width=2*S)
def tx(s,fn,size,cx,cy,col):
    f=F(fn,size); b=f.getbbox(s); d.text((cx*S-(b[0]+b[2])/2,cy*S-(b[1]+b[3])/2),s,font=f,fill=col)
tx("كود الخصم","IBMPlexSansArabic-Bold.ttf",38,430,42,(34,30,28)); tx("10%","Tajawal-Black.ttf",56,430,91,(214,32,42))
for y in range(22,h-20,12): d.line([(330*S,y*S),(330*S,(y+6)*S)],fill=(200,170,110),width=2*S)
tx("ID 450","Tajawal-Black.ttf",88,176,68,(34,30,28))
m=Image.new("L",(W,H),0); ImageDraw.Draw(m).polygon(poly(0),fill=255); im.putalpha(m)
P=30*S; o=Image.new("RGBA",(W+2*P,H+2*P),(0,0,0,0)); sh=Image.new("L",o.size,0); sh.paste(m.point(lambda v:int(v*.42)),(P,P+8*S)); o.putalpha(sh.filter(ImageFilter.GaussianBlur(9*S))); o.alpha_composite(im,(P,P))
o.resize((w+60,h+60),Image.LANCZOS).save("badge.png")
