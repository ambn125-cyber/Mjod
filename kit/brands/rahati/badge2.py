# pinned code in the cover's lettering: white Tajawal line + gold Lalezar with brown outline
from PIL import Image, ImageDraw, ImageFilter, ImageFont
S=2; W,H=600*S,270*S; im=Image.new("RGBA",(W,H),(0,0,0,0))
def st(s,fn,size,cy,fill,ol,k,d):
    f=ImageFont.truetype(f"../kit/fonts/{fn}",size*S); b=f.getbbox(s,direction=d); m=Image.new("L",(W,H),0)
    ImageDraw.Draw(m).text((W/2-(b[0]+b[2])/2,cy*S-(b[1]+b[3])/2),s,font=f,fill=255,direction=d)
    o=Image.new("L",(W,H),0); ImageDraw.Draw(o).text((W/2-(b[0]+b[2])/2,cy*S-(b[1]+b[3])/2),s,font=f,fill=255,direction=d,stroke_width=k*S,stroke_fill=255)
    sh=Image.new("RGBA",(W,H),(0,0,0,0)); sh.putalpha(o.filter(ImageFilter.GaussianBlur(9*S)).point(lambda v:int(v*.7))); im.alpha_composite(sh,(0,6*S))
    for c,a in ((ol,o),(fill,m)): L=Image.new("RGBA",(W,H),c+(0,)); L.putalpha(a); im.alpha_composite(L)
st("كود الخصم \u200e10%\u200e","Tajawal-Black.ttf",58,62,(255,255,255),(15,15,15),5,"rtl")
st("ID 450","Lalezar-Regular.ttf",140,164,(240,190,70),(60,35,10),9,"ltr")
im.resize((600,270),Image.LANCZOS).save("badge.png")
