import cv2,numpy as np,subprocess,sys,os,math,random
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=1080,1920,30; DUR=31.2; K='../kit/fonts/'
pv=[float(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 and ',' in sys.argv[2] else None
rng=[int(x) for x in os.environ.get('R','0:936').split(':')]
cl=lambda v,a=0.,b=1.:max(a,min(b,v)); ss=lambda v:(lambda u:u*u*(3-2*u))(cl(v)); eo=lambda v:1-(1-cl(v))**3
# ---- real shots: t0,t1,src,ss,speed, view(u)->(zoom, x centre, y anchor src, y anchor screen), top pad
def V(z0,z1,cx,ya,ys=None,cx1=None): return lambda u:(z0+(z1-z0)*u, cx+((cx1 or cx)-cx)*u, ya, ys or ya)
def hook(u):
    t=u*1.56; z=1.0+.14*eo((t-.0)/.14)+.17*eo((t-.5)/.12)+.2*eo((t-1.08)/.12)+.03*t
    return (z,330,565,565)
SH=[(0,1.56,'c/2110.mp4',1.75,1,hook,0),(3.02,4.85,'raw/2102.mov',.62,1.55,V(1.0,1.08,620,560),90),(4.85,6.86,'raw/2093.mov',.35,1.4,None,150),
(8.22,9.17,'raw/2115.mov',.45,2.6,V(1.0,1.06,540,700),200),(10.86,11.45,'raw/2104.mov',1.15,1.6,V(1.0,1.05,560,900),300),
(11.45,13.45,'c/2110.mp4',2.8,1,V(1.04,1.14,400,565),0),(13.45,14.18,'c/2110.mp4',4.9,1,V(1.25,1.4,330,565,590),0),(16.36,20.3,'c/2105.mp4',.5,.97,V(1.06,1.12,540,720,700),0),
(20.3,21.0,'raw/2114.mov',.3,1.3,V(1.06,1.14,480,1100,1150),70),(22.85,23.85,'raw/2116.mov',.95,1.4,V(1.0,1.06,560,700),60),
(23.85,24.6,'raw/2118.mov',1.05,1.3,V(1.1,1.16,520,800,840),0),(24.6,25.72,'raw/2091.mov',.1,1.55,V(1.0,1.05,540,1000),0),(25.72,26.54,'c/2110.mp4',5.2,1,V(1.18,1.32,350,565,590),0)]
def boxview(u):   # box, then a push onto the P80 print
    t=u*2.01; k=ss((t-.72)/.3); return (1+.04*u+.62*k, 540-90*k, 800-10*k, 860+60*k)
# ---- 3D shots
D3=[(1.56,3.02,'press1',0),(6.86,8.22,'vs',0),(9.17,10.02,'snap',0),(10.02,10.86,'paste',0),(14.18,16.36,'press2',0),(21.0,22.85,'swap',0),(26.54,31.3,'hero',0)]
PULSE={'press1':[19,28,38],'press2':[24,35,46,57]}
CUT=[(1.56,'punch'),(3.02,'whip'),(4.85,'zoom'),(6.86,'whip'),(8.22,'zoom'),(9.17,'whip'),(10.86,'zoom'),(11.45,None),(13.45,None),(14.18,'zoom'),(16.36,'whip'),(20.3,'zoom'),(21.0,'zoom'),(22.85,'whip'),(23.85,None),(24.6,'zoom'),(25.72,None),(26.54,'punch')]
# ---- captions: t0,t1,text,size,(x,y),kind
CAP=[(-.3,1.5,'تضغط على أسنانك؟',128,(540,420),0),(2.18,2.98,'هذي تنبهك!',165,(540,420),1),(3.15,4.8,'الفرشة الكهربائية',128,(540,420),0),(4.92,6.82,'بيرلي تيث',150,(540,470),0),
(6.95,8.15,'وش تفرق عن العادية؟',116,(540,420),0),(8.27,9.12,'تعالوا أوريكم',134,(540,420),0),(9.2,10.0,'تركّب الراس',150,(540,420),0),(10.06,10.82,'تحط المعجون',150,(540,420),0),(10.88,11.42,'وتشغّلها',160,(540,420),0),
(11.5,12.28,'ما يحتاج تفرك',140,(540,420),0),(12.34,13.4,'مررها بهدوء',150,(540,420),0),(13.56,14.15,'شوفوا معي',150,(540,420),0),(14.26,15.08,'أضغط زيادة؟',150,(540,420),0),(15.36,16.32,'تنبهني\nعلى طول!',112,(268,1330),1),
(16.5,17.72,'وفيها مؤقت',150,(540,400),0),(20.42,22.8,'رؤوسها تتبدّل',150,(540,410),0),(22.98,24.3,'وكمّلها بالخيط المائي',112,(540,410),0),(24.4,25.66,'يكملون بعض',150,(540,420),0),(25.8,26.5,'وش تنتظر؟',160,(540,420),0)]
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
    i=max(1,min(len(os.listdir(f'b3/{FR}/{name}')),i)); im=cv2.imread(f'b3/{FR}/{name}/{i:04d}.png',-1)
    if im is None: im=np.zeros((H,W,4),np.uint8)
    im=cv2.cvtColor(im,cv2.COLOR_BGRA2RGBA); im=cv2.resize(im,(W,H),interpolation=cv2.INTER_LANCZOS4 if im.shape[1]<W else cv2.INTER_AREA).astype(np.float32); a=im[...,3:4]/255
    k_={'swap':.74,'press1':.92,'vs':.88,'snap':.85}.get(name)
    if k_: M_=np.float32([[k_,0,540*(1-k_)],[0,k_,H*(1-k_)]]); im[...,:3]*=a; im=cv2.warpAffine(im,M_,(W,H),flags=cv2.INTER_AREA); a=im[...,3:4]/255; im[...,:3]=im[...,:3]/np.maximum(a,1e-3)*(a>0)
    if name=='hero':
        k_=.66; im[...,:3]*=a; im=cv2.warpAffine(im,np.float32([[k_,0,540*(1-k_)+8],[0,k_,495]]),(W,H),flags=cv2.INTER_AREA)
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
    if k==0: sx=7*math.sin(t*61)*max(0,math.exp(-min([abs(t-q) if t>=q else 9 for q in(.0,.5,1.08)])*12)); 
    else: sx=0
    x0=cl(cx-W/2/z,0,W-W/z); y0=cl(ya-ys/z,0,h-H/z); M=np.float32([[z,0,-x0*z+sx],[0,z,-y0*z+sx*.6]])
    return cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32),M,i
MK={}
def timer(fr,M,i,t):
    p=f'mk/{i+1:04d}.png'; u=cl((t-16.95)/(19.9-16.95)); sec=30*u; c=M@np.array([TC[0],TC[1],1]); R=330; en=eo((t-16.5)/.35)
    S=2; L=np.zeros((1000*S//1,1000*S,4),np.uint8); o=500*S; RR=int(R*S*(.8+.2*en))
    for q in range(60):
        an=-math.pi/2+q/60*2*math.pi; on=q<60*u+.01; r1,r2=RR-(34 if on else 22)*S,RR
        cv2.line(L,(int(o+r1*math.cos(an)),int(o+r1*math.sin(an))),(int(o+r2*math.cos(an)),int(o+r2*math.sin(an))),(52,112,255,255) if on else (150,160,185,190),(13 if on else 8)*S//1,cv2.LINE_AA)
    cv2.ellipse(L,(o,o),(RR+20*S,RR+20*S),-90,0,360*u,(52,112,255,255),9*S,cv2.LINE_AA)
    if u>0: an=-math.pi/2+2*math.pi*u; cv2.circle(L,(int(o+(RR+20*S)*math.cos(an)),int(o+(RR+20*S)*math.sin(an))),17*S,(255,255,255,255),-1,cv2.LINE_AA)
    L=cv2.resize(L,(1000,1000),interpolation=cv2.INTER_AREA).astype(np.float32); a=L[...,3:4]/255; L=np.dstack([L[...,:3]*a,a]); gl=cv2.GaussianBlur(L,(0,0),16)*.7; L=gl*(1-a)+L
    bg=fr.copy(); put(bg,L,c[0],c[1],1,en)
    if os.path.exists(p): m=cv2.imread(p,0); m=cv2.warpAffine(m,M,(W,H)).astype(np.float32)[...,None]/255; dk=np.clip((140-cv2.GaussianBlur(fr,(0,0),1.2).max(2,keepdims=True))/40,0,1); m=np.maximum(m,dk); bg=bg*(1-m)+fr*m
    if t>17.72:
        n=int(sec+.5); done=t>19.9; d=capimg(f'00:{n:02d}',170,0) if (n,0) not in MK else MK[(n,0)]; MK[(n,0)]=d
        put(bg,d,540,400,(.7+.3*eo((t-17.72)/.18))*(1+.14*math.exp(-max(0,t-19.9)*10) if done else 1),cl((t-17.72)/.1)*cl((20.28-t)/.06))
    return bg
TC=(545,880)
def scene(t):
    for a,b,n,_ in D3:
        if a-1e-6<=t<b-1e-6: return d3(n,int(round((t-a)*FPS))+1,t,a)
    for k,s in enumerate(SH):
        if s[0]-1e-6<=t<s[1]-1e-6:
            fr,M,i=real(k,t); return timer(fr,M,i,t) if k==7 else fr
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
    if 4.9<=t<6.84: u=(t-4.9)/.25; put(fr,LG1,540,285,(.5+.5*(1+2.2*(min(u,1)-1)**3+1.2*(min(u,1)-1)**2)),cl(u*3)*cl((6.84-t)/.06))
    if t>=27.0:
        for im,x,y,a in END:
            u=cl((t-a)/.28); 
            if t>=a: put(fr,im,x,y+40*(1-eo(u)),.8+.2*(1+2.2*(u-1)**3+1.2*(u-1)**2),cl(u*2.5))
    return fr
def lat(txt,sz):
    f=ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf',sz); w=int(f.getlength(txt))+80; im=Image.new('L',(w,sz*2),0); ImageDraw.Draw(im).text((w//2,sz),txt,font=f,fill=255,anchor='mm'); a=np.asarray(im,np.float32)/255; sh=cv2.GaussianBlur(np.roll(a,4,0),(0,0),7)*.6; al=np.maximum(a,sh*(1-a)); return np.dstack([np.full((*a.shape,3),255,np.float32)*a[...,None]+np.array((6,14,50))*(al-a)[...,None],al]).astype(np.float32)
END=[(LG2,540,345,27.02),(capimg('بيرلي تيث',176,0),540,560,27.15),(lat('Pearly Teeth',74),540,748,27.3)]
def frame(n): t=n/FPS; return np.clip(over(trans(scene(t),t),t),0,255).astype(np.uint8)
if __name__=='__main__':
    if pv:
        os.makedirs('pv',exist_ok=True); ims=[cv2.resize(frame(int(round(t*FPS))),(360,640),interpolation=cv2.INTER_AREA) for t in pv]
        while len(ims)%6: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite('pv/'+sys.argv[1],np.vstack([np.hstack(ims[i:i+6]) for i in range(0,len(ims),6)])[...,::-1]); sys.exit()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709','-c:v','libx264','-crf','14','-preset','fast','-pix_fmt','yuv420p',sys.argv[1]],stdin=subprocess.PIPE)
    for n in range(*rng): p.stdin.write(frame(n).tobytes())
    p.stdin.close(); p.wait()
