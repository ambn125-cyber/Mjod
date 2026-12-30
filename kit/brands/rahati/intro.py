"""opening title in the cover's lettering: three word slams + shake + gold light sweep, then flies up. intro.py in.mp4 out.mp4"""
import subprocess,sys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFilter,ImageFont
W,H,S=1080,1920,2; ff=lambda n,s:ImageFont.truetype(f"../kit/fonts/{n}",s*S)
def spr(s,fn,size,fill,ol,k,grad=False):
    f=ff(fn,size); b=f.getbbox(s,direction="rtl"); P=50*S; w,h=b[2]-b[0]+2*P,b[3]-b[1]+2*P; at=(P-b[0],P-b[1])
    m=Image.new("L",(w,h),0); ImageDraw.Draw(m).text(at,s,font=f,fill=255,direction="rtl"); o=Image.new("L",(w,h),0); ImageDraw.Draw(o).text(at,s,font=f,fill=255,direction="rtl",stroke_width=k*S,stroke_fill=255)
    im=Image.new("RGBA",(w,h),(0,0,0,0)); sh=Image.new("RGBA",(w,h),(0,0,0,0)); sh.putalpha(o.filter(ImageFilter.GaussianBlur(9*S)).point(lambda v:int(v*.75))); im.alpha_composite(sh,(0,6*S))
    for c,a in ((ol,o),(fill,m)): L=Image.new("RGBA",(w,h),c+(0,)); L.putalpha(a); im.alpha_composite(L)
    z=(w//S,h//S); return np.asarray(im.resize(z,Image.LANCZOS)).astype(np.float32),np.asarray(m.resize(z,Image.LANCZOS)).astype(np.float32)/255,f.getlength(s,direction="rtl")/S
G,B=(240,190,70),(60,35,10); a=spr("عروض","Tajawal-Black.ttf",96,(255,255,255),(15,15,15),8); m=spr("متجر","Lalezar-Regular.ttf",190,G,B,13); r=spr("راحتي","Lalezar-Regular.ttf",190,G,B,13)
gap=38; tot=m[2]+r[2]+gap; x1=540+tot/2; f=ff("Lalezar-Regular.ttf",190); by=lambda s:f.getbbox(s,direction="rtl"); mid=lambda s:(by(s)[1]+by(s)[3])/2/S; c0=(by("متجر راحتي")[1]+by("متجر راحتي")[3])/2/S
WD=[(a,540,292,.10,"top"),(m,x1-m[2]/2,435+mid("متجر")-c0,.27,"r"),(r,x1-m[2]-gap-r[2]/2,435+mid("راحتي")-c0,.44,"l")]
def put(fr,sp,cx,cy,z,al):
    w,h=max(2,int(sp.shape[1]*z)),max(2,int(sp.shape[0]*z)); q=sp.copy(); q[...,:3]*=q[...,3:]/255; q=cv2.resize(q,(w,h),interpolation=cv2.INTER_AREA if z<1 else cv2.INTER_LINEAR); x,y=int(cx-w/2),int(cy-h/2)
    X0,Y0,X1,Y1=max(0,x),max(0,y),min(W,x+w),min(H,y+h)
    if X1<=X0 or Y1<=Y0:return
    q=q[Y0-y:Y1-y,X0-x:X1-x]*al; k=q[...,3:]/255; fr[Y0:Y1,X0:X1]=fr[Y0:Y1,X0:X1]*(1-k)+q[...,:3]
P=subprocess.Popen(["ffmpeg","-v","error","-i",sys.argv[1],"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
O=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","-","-c:v","libx264","-preset","veryfast","-crf","12","-pix_fmt","yuv420p",sys.argv[2]],stdin=subprocess.PIPE)
i=0
while True:
    b=P.stdout.read(W*H*3)
    if len(b)<W*H*3:break
    t=i/30; fr=np.frombuffer(b,np.uint8).reshape(H,W,3).astype(np.float32); u=t-.60
    if 0<=u<.45:                                              # shake + small punch on the last hit
        e=np.exp(-9*u); z=1+.045*e; M=np.float32([[z,0,540*(1-z)+20*e*np.sin(75*u)],[0,z,960*(1-z)+16*e*np.cos(62*u)]]); fr=cv2.warpAffine(fr,M,(W,H),borderMode=cv2.BORDER_REPLICATE)*(1+.35*np.exp(-16*u))
    fly=-900*max(0,(t-2.88)/.28)**2
    for (sp,mk,_),cx,cy,t0,d in WD:
        p=(t-t0)/.16
        if p<=0:continue
        q=min(1,p); z=1+1.5*(1-q)**2 if q<1 else 1-.07*np.exp(-14*(t-t0-.16))*np.cos(30*(t-t0-.16)); dx=(1-q)**2*{"top":0,"r":420,"l":-420}[d]
        s=sp
        if mk is not a[1]:                                    # light sweep across the gold
            xs=np.arange(sp.shape[1])[None,:]+cx-sp.shape[1]/2; ys=np.arange(sp.shape[0])[:,None]; c=1150-(t-.85)/.55*1300
            g=np.exp(-((xs+.45*ys-90-c)/60)**2)*mk*.9; s=sp.copy(); s[...,:3]=s[...,:3]*(1-g[...,None])+255*g[...,None]
        put(fr,s,cx+dx,cy+fly,z,min(1,p*1.6))
    O.stdin.write(np.clip(fr,0,255).astype(np.uint8).tobytes()); i+=1
O.stdin.close(); O.wait(); print(i)
