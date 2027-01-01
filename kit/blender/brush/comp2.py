import cv2,numpy as np,subprocess,sys,os,math,random
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=1080,1920,30; DUR=35.0; K='../kit/fonts/'
pv=[float(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 and ',' in sys.argv[2] else None
rng=[int(x) for x in os.environ.get('R','0:1050').split(':')]
cl=lambda v,a=0.,b=1.:max(a,min(b,v)); ss=lambda v:(lambda u:u*u*(3-2*u))(cl(v)); eo=lambda v:1-(1-cl(v))**3
# ---- real shots: t0,t1,src,ss,speed, view(u)->(zoom, x centre, y anchor src, y anchor screen), top pad
def V(z0,z1,cx,ya,ys=None,cx1=None): return lambda u:(z0+(z1-z0)*u, cx+((cx1 or cx)-cx)*u, ya, ys or ya)
def hook(u):
    t=u*.8; return (1.0+.14*eo(t/.14)+.19*eo((t-.38)/.12)+.05*t,330,565,565)
def rhb(u): t=u; return (1.3+.22*eo((t-.56)/.12)+.05*u,350,565,585)
SH=[(0,.8,'c/2110.mp4',1.75,1,hook,0),
(.8,1.82,'raw/2093.mov',.4,1.7,V(1.0,1.1,540,800,860),150),
(1.82,2.82,'c/2110.mp4',2.45,1,rhb,0),
(4.34,5.5,'raw/2102.mov',.72,2.0,V(1.0,1.08,620,560),90),
(5.5,6.26,'raw/2093.mov',2.3,1.2,V(1.45,1.66,450,790,920),150),
(7.66,8.4,'raw/2111.mov',.5,1.6,V(1.1,1.2,520,1000,1080),60),
(9.74,10.34,'raw/2104.mov',1.15,1.6,V(1.0,1.05,560,900),300),
(10.34,12.3,'c/2110.mp4',2.8,1,V(1.04,1.14,400,565),0),(12.3,13.04,'c/2110.mp4',4.76,1,V(1.25,1.4,330,565,590),0),
(15.1,18.86,'c/2105.mp4',.5,.97,V(1.06,1.12,540,720,700),0),
(18.86,19.86,'new/2112b.mov',.4,1.5,V(1.05,1.2,520,1060,1120),60),
(21.0,21.9,'raw/2104.mov',5.2,1.3,V(1.0,1.06,600,900),300),
(24.62,25.72,'raw/2115.mov',.5,2.4,V(1.0,1.06,540,700),200),(25.72,26.62,'raw/2102.mov',3.7,1.2,V(1.05,1.12,590,620),160),
(26.62,27.58,'raw/2116.mov',.95,1.4,V(1.0,1.06,560,700),60),(27.58,28.3,'raw/2118.mov',1.05,1.3,V(1.1,1.16,520,800,840),0),
(28.3,29.32,'raw/2091.mov',.1,1.7,V(1.0,1.05,540,1000),0),(29.32,30.06,'c/2110.mp4',1.8,1,V(1.3,1.44,350,565,590),0)]
TK=9
D3=[(2.82,4.34,'press1',1),(6.26,7.66,'vs',1),(8.4,9.12,'snap',1),(9.12,9.74,'paste',1.35),(13.04,15.1,'press2',1),(19.86,21.0,'swap',1.5),(21.9,24.62,'batt',.9),(30.06,35.2,'hero',.95)]
PULSE={'press1':[19,28,38],'press2':[24,35,46,57]}
CUT=[(.8,'punch'),(1.82,'zoom'),(2.82,'punch'),(4.34,'whip'),(5.5,'zoom'),(6.26,'whip'),(7.66,'zoom'),(8.4,'whip'),(9.74,'zoom'),(13.04,'zoom'),(15.1,'whip'),(18.86,'zoom'),(19.86,'zoom'),(21.0,'whip'),(21.9,'zoom'),(24.62,'whip'),(26.62,'whip'),(28.3,'zoom'),(30.06,'punch')]
CAP=[(-.3,.78,'اليوم وصلتني فرشة',124,(540,420),0),(.86,1.8,'من بيرلي تيث',150,(540,470),0),(2.36,2.8,'رهيبة!',190,(540,410),0),
(2.88,3.4,'تنبهك',165,(540,420),0),(3.45,4.32,'إذا ضغطت\nعلى أسنانك!',128,(540,370),1),
(4.4,5.46,'الفرشة الكهربائية',128,(540,420),0),(5.56,6.22,'P80',190,(540,420),0),
(6.34,7.62,'وش تفرق عن العادية؟',116,(540,420),0),(7.72,8.36,'تعالوا أوريكم',134,(540,420),0),(8.44,9.1,'تركّب الراس',150,(540,420),0),(9.15,9.72,'تحط المعجون',150,(540,420),0),(9.77,10.32,'وتشغّلها',160,(540,420),0),
(10.4,11.28,'ما يحتاج تفرك',140,(540,420),0),(11.34,12.26,'مررها بهدوء',150,(540,420),0),(12.36,13.02,'شوفوا يا جماعة',140,(540,420),0),(13.1,13.8,'إذا ضغطت زيادة',140,(540,420),0),(14.12,15.06,'تنبهني\nعلى طول!',112,(268,1330),1),
(15.22,16.5,'مؤقت دقيقتين',150,(540,400),0),(18.92,20.96,'رؤوسها تتبدّل',150,(540,410),0),(21.9,24.58,'شحنها يكفيك',150,(540,410),0),
(24.7,25.7,'شنطة للسفر',150,(540,420),0),(25.78,26.58,'ضمان سنتين',150,(540,470),0),
(26.72,28.26,'كمّلها بالخيط المائي',116,(540,410),0),(28.36,29.28,'يكملون بعض',150,(540,420),0),(29.38,30.02,'وش تنتظر؟',160,(540,420),0)]
def font(sz,w=900,f='Rubik.ttf'):
    o=ImageFont.truetype(K+f,int(sz))
    try:o.set_variation_by_axes([w])
    except Exception:pass
    return o
def capimg(txt,sz,kind):
    f=font(sz); L=txt.split('\n'); P=120; hh=int(sz*1.18); ws=[f.getlength(l,direction='rtl') for l in L]; w=int(max(ws))+2*P
    if w-2*P>930: return capimg(txt,sz*930/(w-2*P),kind)
    im=Image.new('L',(w,hh*len(L)+2*P),0); ol=Image.new('L',im.size,0)
    for i,l in enumerate(L):
        xy=(w//2,P+hh*i+hh//2)
        ImageDraw.Draw(ol).text(xy,l,font=f,fill=255,anchor='mm',direction='rtl',stroke_width=int(sz*.085)); ImageDraw.Draw(im).text(xy,l,font=f,fill=255,anchor='mm',direction='rtl')
    a=np.asarray(im,np.float32)/255; o=np.maximum(np.asarray(ol,np.float32)/255,cv2.morphologyEx(np.asarray(ol),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(sz*.19),)*2)).astype(np.float32)/255); sh=cv2.GaussianBlur(np.roll(o,int(sz*.06),0),(0,0),sz*.09)*.55
    yy=np.linspace(0,1,hh)[:,None]; G=np.tile(yy,(len(L),1)); G=np.pad(G,((P,P),(0,0)),mode='edge')
    top,bot=((255,255,255),(196,226,255)) if kind==0 else ((255,255,255),(255,214,210)); edge=(20,44,138) if kind==0 else (196,10,26)
    fill=np.array(top)[None,None]*(1-G[...,None])+np.array(bot)[None,None]*G[...,None]
    al=np.maximum(o,sh*(1-o)); rgb=np.where(o[...,None]>0,np.array(edge,np.float32)[None,None],np.array((6,14,50),np.float32)[None,None]); rgb=rgb*(1-a[...,None])+fill*a[...,None]
    return np.dstack([rgb*al[...,None],al]).astype(np.float32)   # premultiplied RGB
def put(fr,im,cx,cy,s=1,al=1,rot=0):
    h,w=im.shape[:2]; M=cv2.getRotationMatrix2D((w/2,h/2),rot,s); M[0,2]+=cx-w/2; M[1,2]+=cy-h/2
    x0=max(0,int(cx-w*s/2-4)); x1=min(W,int(cx+w*s/2+5)); y0=max(0,int(cy-h*s/2-4)); y1=min(H,int(cy+h*s/2+5))
    if x1<=x0 or y1<=y0 or al<=0: return
    M[0,2]-=x0; M[1,2]-=y0; o=cv2.warpAffine(im,M,(x1-x0,y1-y0),flags=cv2.INTER_AREA if s<.7 else cv2.INTER_LINEAR)*al
    fr[y0:y1,x0:x1]=fr[y0:y1,x0:x1]*(1-o[...,3:4])+o[...,:3]
CI=[capimg(c[2],c[3],c[5]) for c in CAP]
lg=Image.open('../kit/brands/pearly/logo_round.png').convert('RGBA')
def logo(d):
    im=np.asarray(lg.resize((d,d),Image.LANCZOS),np.float32).copy(); S=4; m=Image.new('L',(d*S,d*S),0); ImageDraw.Draw(m).ellipse((S*2,S*2,d*S-S*2,d*S-S*2),fill=255); m=np.asarray(m.resize((d,d),Image.LANCZOS),np.float32)/255
    a=im[...,3:4]/255; rgb=im[...,:3]*a+255*(1-a); P=40; out=np.zeros((d+2*P,d+2*P,4),np.float32); sh=np.zeros((d+2*P,d+2*P),np.float32); sh[P+10:P+10+d,P:P+d]=m; sh=cv2.GaussianBlur(sh,(0,0),16)*.5
    out[...,3]=sh; out[...,:3]=np.array((6,14,50))*sh[...,None]; q=out[P:P+d,P:P+d]; q[:]=q*(1-m[...,None])+np.dstack([rgb*m[...,None],m]); return out
LG1,LG2=logo(190),logo(250)

def shield(d):
    S=4; n=d*S; im=Image.new('RGBA',(n,n),(0,0,0,0)); D=ImageDraw.Draw(im)
    def sh(k):
        P=[]; c=n/2
        for x,y in [(0,-.47),(.14,-.40),(.27,-.35),(.39,-.33),(.39,-.05),(.36,.11),(.28,.26),(.15,.39),(0,.48)]: P.append((c+x*n*k,c+y*n*k))
        return P+[(2*c-x,y) for x,y in P[::-1]]
    D.polygon(sh(.98),fill=(255,255,255,255)); D.polygon(sh(.86),fill=(40,96,240,255))
    L=[(.33*n,.50*n),(.455*n,.625*n),(.68*n,.36*n)]; D.line(L,fill=(255,255,255,255),width=int(n*.085),joint='curve')
    for x,y in L: r=n*.0425; D.ellipse((x-r,y-r,x+r,y+r),fill=(255,255,255,255))
    im=np.asarray(im.resize((d,d),Image.LANCZOS),np.float32); P=40; a=np.pad(im[...,3]/255,P); rgb=np.pad(im[...,:3],((P,P),(P,P),(0,0))); s_=cv2.GaussianBlur(np.roll(a,10,0),(0,0),14)*.5; al=np.maximum(a,s_*(1-a))
    return np.dstack([rgb*a[...,None]+np.array((6,14,50))*(al-a)[...,None],al]).astype(np.float32)
SHI=shield(210)
BC={}
def cimg(t,z,k=0):
    if (t,z,k) not in BC: BC[(t,z,k)]=capimg(t,z,k)
    return BC[(t,z,k)]
def batt(fr,d):   # a battery that drains while the days count up: 15 on his word, then 20
    en=eo(d/.3); t15,t20=1.22,2.28   # 23.12 / 24.18 in the film
    day=15*cl(d/t15)**1.0 if d<t15 else 15+5*cl((d-t15-.45)/(t20-t15-.45)); day=max(3,int(day+1e-6)); lev=1-.9*day/20
    S=2; w,h=470*S,210*S; L=Image.new('RGBA',(w+60*S,h),(0,0,0,0)); D=ImageDraw.Draw(L)
    D.rounded_rectangle((6*S,6*S,w-6*S,h-6*S),46*S,fill=(10,32,110,170),outline=(255,255,255,255),width=13*S); D.rounded_rectangle((w+4*S,66*S,w+34*S,h-66*S),12*S,fill=(255,255,255,255))
    col=(64,226,130,255) if lev>.3 else (255,196,60,255)
    D.rounded_rectangle((34*S,34*S,34*S+max(50*S,(w-68*S)*lev),h-34*S),24*S,fill=col)
    a=np.asarray(L.resize((L.width//S,L.height//S),Image.LANCZOS),np.float32); al=a[...,3:4]/255; a=np.dstack([a[...,:3]*al,al]).astype(np.float32)
    cx=690; put(fr,a,cx,1230,.7+.3*en,en)
    p15=math.exp(-max(0,d-t15)*9) if d>=t15 else 0; p20=math.exp(-max(0,d-t20)*9) if d>=t20 else 0
    if d<t15+.12: put(fr,cimg(str(day),330),cx,830,(1+.1*p15)*(.7+.3*en),en)
    else: put(fr,cimg('15 إلى 20',118) if d>=t20-.3 else cimg('15',330),cx,830 if d<t20-.3 else 860,1+.12*max(p15,p20),1)
    put(fr,cimg('أيام' if day<11 else 'يوم',130),cx,1030,1,en)
    return fr
# ---- backgrounds
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); r=np.sqrt(((xx-540)/760)**2+((yy-900)/1150)**2)
def grad(c): 
    p=[0,.45,1.15]; return np.dstack([np.interp(r,p,[q[i] for q in c]) for i in range(3)]).astype(np.float32)
BB=grad([(120,178,255),(48,104,240),(12,38,136)]); BR=grad([(255,120,112),(226,30,48),(84,4,26)])
random.seed(3); BK=[(random.random()*W,random.random()*H,random.uniform(14,70),random.uniform(.04,.13),random.uniform(12,60)) for _ in range(18)]
def bokeh(t):
    m=np.zeros((H//4,W//4),np.float32)
    for x,y,rr,a,v in BK:
        yy=(y-v*t*1.6)%(H+200)-100; l=np.zeros_like(m); cv2.circle(l,(int((x+14*math.sin(t+x))/4),int(yy/4)),int(rr/4),a,-1,cv2.LINE_AA); m=np.maximum(m,l)
    return cv2.resize(cv2.GaussianBlur(m,(0,0),3.2),(W,H))[...,None]
def d3(name,i,t,t0):
    ba=name=='batt'; name='hero' if ba else name; i+=58 if ba else 0
    i=max(1,min(len(os.listdir(f'b3/{FR}/{name}')),i)); im=cv2.imread(f'b3/{FR}/{name}/{i:04d}.png',-1)
    if im is None: im=np.zeros((H,W,4),np.uint8)
    im=cv2.cvtColor(im,cv2.COLOR_BGRA2RGBA); im=cv2.resize(im,(W,H),interpolation=cv2.INTER_LANCZOS4 if im.shape[1]<W else cv2.INTER_AREA).astype(np.float32); a=im[...,3:4]/255
    k_={'swap':.74,'press1':.92,'vs':.88,'snap':.85}.get(name)
    if k_: M_=np.float32([[k_,0,540*(1-k_)],[0,k_,H*(1-k_)]]); im[...,:3]*=a; im=cv2.warpAffine(im,M_,(W,H),flags=cv2.INTER_AREA); a=im[...,3:4]/255; im[...,:3]=im[...,:3]/np.maximum(a,1e-3)*(a>0)
    if name=='hero':
        k_,tx,ty=(.72,-270,420) if ba else (.66,8,495); im[...,:3]*=a; im=cv2.warpAffine(im,np.float32([[k_,0,540*(1-k_)+tx],[0,k_,ty]]),(W,H),flags=cv2.INTER_AREA)
        if i<22: im*=np.clip((1752-np.arange(H))/130,0,1)[:,None,None].astype(np.float32)
        a=im[...,3:4]/255; im[...,:3]=im[...,:3]/np.maximum(a,1e-3)*(a>0)
    red=0; on=0
    for p in PULSE.get(name,[]):
        d=(i-p)/30
        if d>=0: red=max(red,math.exp(-d*3.4)); on=1
    bg=BB*(1-on)+BR*(.62+.38*red)*on; bg=bg+(255-bg)*bokeh(t)
    sh=cv2.GaussianBlur(cv2.resize(a[...,0],(W//4,H//4)),(0,0),14); sh=cv2.resize(cv2.warpAffine(sh,np.float32([[1,0,8],[0,1,10]]),(W//4,H//4),borderMode=cv2.BORDER_REPLICATE),(W,H))[...,None]; bg=bg*(1-.42*sh)
    rgb=im[...,:3]
    sharp=rgb+(rgb-cv2.GaussianBlur(rgb,(0,0),1.3))*.55; fr=bg*(1-a)+np.clip(sharp,0,255)*a
    if name in PULSE:  # red light from the ring: pixels clearly red in the render
        m=np.clip((rgb[...,0]-np.maximum(rgb[...,1],rgb[...,2])-70)/70,0,1)*a[...,0]
        if m.max()>.2:
            m[:int(H*.35)]=0; fr=fr*(1-m[...,None]*.75)+np.array((255,34,40))*m[...,None]*.75+m[...,None]*18
            s=cv2.resize(m,(W//4,H//4)); g=cv2.GaussianBlur(s,(0,0),9)*1.5+cv2.GaussianBlur(s,(0,0),34)*2.6; g=cv2.resize(g,(W,H))[...,None]*(.5+.5*red); g=np.clip(g,0,1); fr=255-(255-fr)*(1-g*np.array((1,.12,.14)))
    return fr
FR=os.environ.get('FR','fr')
def load(s):
    t0,t1,src,a,sp,vw,pad=s; n=int(round((t1-t0)*FPS))+2
    raw=subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-i',src,'-vf',f'setpts=(PTS-STARTPTS)/{sp},fps=30,scale={W}:{H}:flags=lanczos,eq=contrast=1.05:saturation=1.08:gamma=1.05','-frames:v',str(n),'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(-1,H,W,3)
cache={}
def real(k,t):
    s=SH[k]
    if k not in cache: cache.clear(); cache[k]=load(s)
    F=cache[k]; i=min(len(F)-1,int((t-s[0])*FPS+.01)); f=F[i]; u=(t-s[0])/(s[1]-s[0]); z,cx,ya,ys=(s[5] or boxview)(u); pad=s[6]
    if pad:
        top=np.repeat(cv2.GaussianBlur(f[:14].mean(0,keepdims=True).astype(np.float32),(0,0),2),pad+90,0); f=np.vstack([np.zeros((pad,W,3),np.uint8),f])
        w=np.clip((pad+90-np.arange(pad+90))/90,0,1)[:,None,None]; w=w*w*(3-2*w); f[:pad+90]=(f[:pad+90]*(1-w)+top*w).astype(np.uint8)
    h=f.shape[0]; ya=ya+pad if pad else ya; ys=ys+pad if pad else ys; 
    if k==0: sx=7*math.sin(t*61)*max(0,math.exp(-min([abs(t-q) if t>=q else 9 for q in(.0,.38)])*12)); 
    else: sx=0
    x0=cl(cx-W/2/z,0,W-W/z); y0=cl(ya-ys/z,0,h-H/z); M=np.float32([[z,0,-x0*z+sx],[0,z,-y0*z+sx*.6]])
    return cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32),M,i
MK={}
def timer(fr,M,i,t):
    p=f'mk/{i+1:04d}.png'; u=cl((t-15.5)/(18.3-15.5)); sec=120*u; c=M@np.array([TC[0],TC[1],1]); R=330; en=eo((t-15.2)/.35)
    S=2; L=np.zeros((1000*S//1,1000*S,4),np.uint8); o=500*S; RR=int(R*S*(.8+.2*en))
    for q in range(60):
        an=-math.pi/2+q/60*2*math.pi; on=q<60*u+.01; r1,r2=RR-(34 if on else 22)*S,RR
        cv2.line(L,(int(o+r1*math.cos(an)),int(o+r1*math.sin(an))),(int(o+r2*math.cos(an)),int(o+r2*math.sin(an))),(52,112,255,255) if on else (150,160,185,190),(13 if on else 8)*S//1,cv2.LINE_AA)
    cv2.ellipse(L,(o,o),(RR+20*S,RR+20*S),-90,0,360*u,(52,112,255,255),9*S,cv2.LINE_AA)
    if u>0: an=-math.pi/2+2*math.pi*u; cv2.circle(L,(int(o+(RR+20*S)*math.cos(an)),int(o+(RR+20*S)*math.sin(an))),17*S,(255,255,255,255),-1,cv2.LINE_AA)
    L=cv2.resize(L,(1000,1000),interpolation=cv2.INTER_AREA).astype(np.float32); a=L[...,3:4]/255; L=np.dstack([L[...,:3]*a,a]); gl=cv2.GaussianBlur(L,(0,0),16)*.7; L=gl*(1-a)+L
    bg=fr.copy(); put(bg,L,c[0],c[1],1,en)
    if os.path.exists(p): m=cv2.imread(p,0); m=cv2.warpAffine(m,M,(W,H)).astype(np.float32)[...,None]/255; dk=np.clip((140-cv2.GaussianBlur(fr,(0,0),1.2).max(2,keepdims=True))/40,0,1); m=np.maximum(m,dk); bg=bg*(1-m)+fr*m
    if t>16.52:
        n=int(sec+.5); done=t>=18.3; d=capimg(f'{n//60:02d}:{n%60:02d}',170,0) if (n,0) not in MK else MK[(n,0)]; MK[(n,0)]=d
        put(bg,d,540,400,(.7+.3*eo((t-16.52)/.18))*(1+.14*math.exp(-max(0,t-18.3)*10) if done else 1),cl((t-16.52)/.1)*cl((18.84-t)/.06))
    return bg
TC=(545,880)
def scene(t):
    for a,b,n,sp in D3:
        if a-1e-6<=t<b-1e-6:
            fr=d3(n,int(round((t-a)*FPS*sp))+1,t,a); return batt(fr,t-a) if n=='batt' else fr
    for k,s in enumerate(SH):
        if s[0]-1e-6<=t<s[1]-1e-6:
            fr,M,i=real(k,t); return timer(fr,M,i,t) if k==TK else fr
def trans(fr,t):
    for c,k in CUT:
        if k is None: continue
        d=t-c
        if k=='whip' and -.1<d<.1:
            q=(1-abs(d)/.1)**1.5; n=int(20+260*q)|1; off=int((-1 if d<0 else 1)*-420*q if 0 else (420*q if d>=0 else -420*q)); fr=np.roll(fr,-off,1); fr=cv2.blur(cv2.resize(fr,(W//2,H//2)),(n//2|1,1)); return cv2.resize(fr,(W,H))
        if k=='zoom' and -.1<d<.1:
            q=(1-abs(d)/.1)**1.6; acc=0; s0=1+(.45*q if d<0 else .25*q)
            sm=cv2.resize(fr,(W//2,H//2)); 
            for j in range(7): M=cv2.getRotationMatrix2D((W/4,H/4),0,s0*(1+.16*q*j/6)); acc=acc+cv2.warpAffine(sm,M,(W//2,H//2),borderMode=cv2.BORDER_REFLECT)
            b=cv2.resize(acc/7,(W,H)); w=cl(q*3); return fr*(1-w)+b*w if s0<1.02 else b
        if k=='punch' and 0<=d<.16:
            q=1-d/.16; M=cv2.getRotationMatrix2D((W/2,H/2),0,1+.12*q*q); fr=cv2.warpAffine(fr,M,(W,H)); return fr+(255-fr)*(.75*q**2)
    return fr
def over(fr,t):
    for c,im in zip(CAP,CI):
        if c[0]<=t<c[1]:
            u=(t-c[0])/.2; s=.72+.28*(1+2.2*(u-1)**3+1.2*(u-1)**2) if u<1 else 1+.015*(t-c[0]-.2); al=cl((t-c[0])/.07)*cl((c[1]-t)/.06); sx=0
            if c[5]==1: sx=9*math.sin(t*70)*math.exp(-(t-c[0])*5)
            put(fr,im,c[4][0]+sx,c[4][1],s,al)
    if .84<=t<1.8: u=(t-.84)/.2; put(fr,LG1,540,285,(.5+.5*(1+2.2*(min(u,1)-1)**3+1.2*(min(u,1)-1)**2)),cl(u*3)*cl((1.8-t)/.06))
    if 25.76<=t<26.6: u=(t-25.76)/.2; put(fr,SHI,540,275,(.5+.5*(1+2.2*(min(u,1)-1)**3+1.2*(min(u,1)-1)**2)),cl(u*3)*cl((26.6-t)/.06))
    if t>=30.5:
        for im,x,y,a in END:
            u=cl((t-a)/.28); 
            if t>=a: put(fr,im,x,y+40*(1-eo(u)),.8+.2*(1+2.2*(u-1)**3+1.2*(u-1)**2),cl(u*2.5))
    return fr
def lat(txt,sz):
    f=ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf',sz); w=int(f.getlength(txt))+80; im=Image.new('L',(w,sz*2),0); ImageDraw.Draw(im).text((w//2,sz),txt,font=f,fill=255,anchor='mm'); a=np.asarray(im,np.float32)/255; sh=cv2.GaussianBlur(np.roll(a,4,0),(0,0),7)*.6; al=np.maximum(a,sh*(1-a)); return np.dstack([np.full((*a.shape,3),255,np.float32)*a[...,None]+np.array((6,14,50))*(al-a)[...,None],al]).astype(np.float32)
END=[(LG2,540,345,30.56),(capimg('بيرلي تيث',176,0),540,560,30.68),(lat('Pearly Teeth',74),540,748,30.82)]
def frame(n): t=n/FPS; return np.clip(over(trans(scene(t),t),t),0,255).astype(np.uint8)
if __name__=='__main__':
    if pv:
        os.makedirs('pv',exist_ok=True); ims=[cv2.resize(frame(int(round(t*FPS))),(360,640),interpolation=cv2.INTER_AREA) for t in pv]
        while len(ims)%6: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite('pv/'+sys.argv[1],np.vstack([np.hstack(ims[i:i+6]) for i in range(0,len(ims),6)])[...,::-1]); sys.exit()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709','-c:v','libx264','-crf','14','-preset','fast','-pix_fmt','yuv420p',sys.argv[1]],stdin=subprocess.PIPE)
    for n in range(*rng): p.stdin.write(frame(n).tobytes())
    p.stdin.close(); p.wait()
