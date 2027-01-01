# فرع تبوك — شركة الرحالة : real clips + toy kitchen / growing flat (kit/blender/house) + soap-foam prices + squeegee transitions
import cv2,numpy as np,subprocess,sys,os,math,random
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
W,H,FPS=1080,1920,30; DUR=60.2; NF=int(DUR*FPS); K='/home/user/Mjod/kit/fonts/'; O=2.85
pv=[float(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else None
rng=[int(x) for x in os.environ.get('R',f'0:{NF}').split(':')]
cl=lambda v,a=0.,b=1.:max(a,min(b,v)); ss=lambda v:(lambda u:u*u*(3-2*u))(cl(v)); eo=lambda v:1-(1-cl(v))**3
bk=lambda u:1+2.2*(min(u,1)-1)**3+1.2*(min(u,1)-1)**2
def V(z0,z1,cx,ya,ys=None,cx1=None): return lambda u:(z0+(z1-z0)*u, cx+((cx1 or cx)-cx)*u, ya, ys or ya)
R_=lambda a,b,src,s,sp,v:(a+O,b+O,src,s,sp,v)
SH=[(0,2.85,'c/2148.mp4',.58,1,lambda u:(1.42-.42*ss(u/.62),500-0*u,900,900)),
R_(0,1.6,'raw/k3.mov',0,1.25,V(1.0,1.05,540,1000)),R_(1.6,3.38,'raw/2150.mov',.1,1.25,V(1.02,1.1,540,1000)),
R_(3.38,4.58,'raw/2192.mov',.5,1.0,V(1.0,1.06,540,1000)),R_(4.58,5.52,'raw/2142.mov',3.9,1.9,V(1.0,1.05,540,1000)),R_(5.52,6.4,'raw/2145.mov',1.35,1.3,V(1.0,1.05,540,1000)),
R_(6.4,7.56,'raw/2174.mov',1.6,1.2,V(1.05,1.3,640,1200,1150)),R_(7.56,8.26,'raw/2174.mov',3.6,1.1,V(1.75,2.1,690,1230,1060)),
R_(8.26,9.4,'raw/2181.mov',.3,1.8,V(1.0,1.06,540,1000)),
R_(9.4,10.95,'raw/2198.mov',.6,1.5,V(1.0,1.08,540,1100)),R_(10.95,12.26,'raw/2200.mov',.5,1.8,V(1.0,1.06,540,1000)),
R_(12.26,13.4,'raw/2161.mov',.2,1.5,V(1.0,1.05,540,1000)),R_(13.4,14.74,'raw/2182.mov',.2,1.5,V(1.0,1.06,540,1000)),
R_(14.74,15.64,'raw/2172.mov',.3,1.5,V(1.05,1.12,540,1100)),R_(15.64,16.84,'raw/2205.mov',.9,1.5,V(1.0,1.07,540,1000)),R_(16.84,17.46,'raw/2187.mov',.3,1.5,V(1.0,1.05,540,1000)),
R_(17.46,18.3,'raw/2164.mov',.1,1.5,V(1.0,1.06,540,1000)),R_(18.3,19.05,'raw/2199.mov',2.2,1.9,V(1.0,1.05,540,1000)),R_(19.05,20.12,'raw/2202.mov',.3,1.6,V(1.0,1.06,540,1000)),
R_(20.12,21.05,'raw/2175.mov',.3,1.5,V(1.0,1.06,540,1000)),R_(21.05,21.95,'raw/2208.mov',.4,1.8,V(1.0,1.05,540,1000)),R_(21.95,22.94,'raw/2210.mov',.4,1.6,V(1.0,1.07,540,1000)),
R_(22.94,24.88,'raw/2215.mov',0,1.04,V(1.0,1.04,540,1000)),
R_(25.42,26.24,'raw/k1.mov',24.4,1.2,lambda u:(1.47+.05*u,620,1300,1000)),
R_(32.76,33.84,'raw/2155.mov',1.0,1.6,V(1.0,1.06,540,1000)),R_(33.84,34.92,'raw/2158.mov',.2,1.5,V(1.0,1.06,540,1000)),
R_(34.92,36.06,'raw/2214.mov',.3,1.6,V(1.0,1.05,540,1000)),R_(36.06,37.0,'raw/2213.mov',.3,1.5,V(1.0,1.05,540,1000)),
R_(43.3,45.36,'raw/2165.mov',.3,1.3,V(1.0,1.08,560,1000)),R_(45.36,47.2,'raw/2166.mov',.0,1.02,V(1.0,1.07,540,1000)),
R_(47.2,49.16,'raw/k4.mov',0,.66,V(1.25,1.36,480,1180,1120)),
R_(49.16,50.5,'raw/2146.mov',.1,1.35,V(1.0,1.06,540,1000)),R_(50.5,51.65,'raw/2186.mov',.4,1.5,V(1.0,1.06,540,1000)),
(54.5,58.05,'c/2149.mp4',0,1,lambda u:(1.12+.10*ss(u),500+60*u,1000,960)),
(58.05,61,'raw/2191.mov',.6,.8,V(1.06,1.12,540,1000))]
D3=[(24.88+O,32.76+O,'k'),(37.0+O,43.3+O,'f')]
BIG=[24.88+O,37.0+O,58.05]     # foam + squeegee
CUT=[(1.6,'whip'),(3.38,'zoom'),(4.58,'whip'),(5.52,'punch'),(6.4,'zoom'),(7.56,'punch'),(8.26,'whip'),(9.4,'zoom'),(10.95,'punch'),(12.26,'whip'),(13.4,'zoom'),(14.74,'whip'),(15.64,'zoom'),(16.84,'whip'),(17.46,'zoom'),(18.3,'whip'),(19.05,'punch'),(20.12,'whip'),(21.05,'zoom'),(21.95,'punch'),(22.94,'whip'),(25.42,'punch'),(26.24,'punch'),(32.76,'zoom'),(33.84,'whip'),(34.92,'zoom'),(36.06,'whip'),(43.3,'zoom'),(45.36,'whip'),(47.2,'zoom'),(49.16,'whip'),(50.5,'zoom')]
CUT=[(a+O,b) for a,b in CUT]+[(2.85,'whip'),(54.5,'zoom')]
def font(sz,w=900,f='Rubik.ttf'):
    o=ImageFont.truetype(K+f,int(sz))
    try:o.set_variation_by_axes([w])
    except Exception:pass
    return o
_w=[font(88).getlength(x,direction='rtl') for x in('الكنب','والسجادة','والستارة')]; _g=46; _x=540+(sum(_w)+2*_g)/2; HX=[]
for q in _w: HX.append((_x-q/2,622)); _x-=q+_g
def C(a,b,t,sz,y,k=0,x=540): return (a+O,b+O,t,sz,(x,y),k)
CAP=[(1.28,2.8,'الكنب',88,HX[0],0),(1.72,2.8,'والسجادة',88,HX[1],0),(2.12,2.8,'والستارة',88,HX[2],0),
C(0.05,1.2,'العرض هذا من',112,420),
C(3.42,4.54,'ما تطلع من بيتك!',124,430),C(4.62,5.48,'يجونك بسيارتهم',124,430),C(5.56,6.36,'ومعهم أغراضهم',124,430),
C(6.44,7.52,'شوف الموية\nاللي تطلع!',128,450),C(7.6,8.22,'يا ساتر!!',210,430,1),C(8.3,9.36,'وبعد الغسيل!',146,440),
C(9.44,10.36,'عروض بداية',124,400),
C(12.3,13.24,'طقم الكنب لحاله',124,410),C(13.28,14.06,'لين 9 أشخاص',124,410),
C(14.78,15.6,'زد 10 ريال بس',132,420,1),C(15.7,16.8,'ومعه السجادة',132,430),
C(17.5,18.98,'طقمين وسجادتين',118,410),C(20.16,21.9,'3 أطقم و3 سجاد',118,410),C(22.98,24.82,'السجادة لين',112,385),
C(27.86,28.42,'الجدران',150,400),C(28.44,29.0,'الأرضيات',150,400),C(29.02,29.56,'الدواليب',150,390),C(29.58,30.42,'من داخل وبرا',132,390),C(30.46,31.06,'الشباك',150,390),C(31.1,31.62,'الهواية',150,390),C(31.64,32.12,'الغاز',150,390),C(32.14,32.72,'الثلاجة',150,400),
C(32.8,34.3,'رش حشرات للمطبخ',118,420),C(34.96,36.0,'العرض هذا',124,420),C(36.1,36.9,'لفترة محدودة!',146,430,1),
C(43.34,44.36,'رش الحشرات',132,420),C(45.4,46.1,'والشقة كاملة',132,420),
C(47.24,49.1,'كلّموهم واتس',136,400),C(49.2,50.5,'قولوا لهم\nمن طرف عبدالمجيد',116,430),C(50.55,51.62,'وما راح يقصّرون',122,420),
(54.56,55.42,'وش تنتظر؟!',150,(540,430),1),(55.46,56.5,'كلّمهم الحين',140,(540,430),0),(56.54,57.9,'واستفيد من العرض',116,(540,430),0)]
# (t0,t1,number,line under,x,y,size)
PR=[(.12,2.8,'100','ريال بس!',540,385,230),(10.4+O,12.2+O,'2027','',540,600,230),(14.0+O,14.7+O,'90','ريال بس',540,560,230),(16.84+O,17.44+O,'100','ريال!',540,520,230),
(19.05+O,20.08+O,'190','ريال',540,600,230),(21.95+O,22.9+O,'290','ريال',540,600,230),(23.8+O,24.84+O,'4×5','متر',540,620,200),(34.28+O,34.9+O,'مجاناً!','',540,610,190),
(44.5+O,45.32+O,'150','ريال',430,470,200),(46.15+O,47.16+O,'220','ريال',540,600,220)]
ltr=lambda l:'ltr' if all(c in '0123456789+×' for c in l) else 'rtl'
def glyph(txt,f,stroke=0,P=120,lh=1.18):
    L=txt.split('\n'); hh=int(f.size*lh); w=int(max(f.getlength(l,direction='rtl') for l in L))+2*P; im=Image.new('L',(w,hh*len(L)+2*P),0)
    for i,l in enumerate(L): ImageDraw.Draw(im).text((w//2,P+hh*i+hh//2),l,font=f,fill=255,anchor='mm',direction=ltr(l),stroke_width=stroke)
    return np.asarray(im,np.float32)/255,hh,len(L)
def capimg(txt,sz,kind,maxw=930):
    f=font(sz); q=max(f.getlength(l,direction='rtl') for l in txt.split('\n'))
    if q>maxw: return capimg(txt,sz*maxw/q,kind,maxw+4)
    P=120; a,hh,n=glyph(txt,f); o,_,_=glyph(txt,f,int(sz*.085)); k=int(sz*.19)|1; o=np.maximum(o,cv2.morphologyEx(o,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)))); sh=cv2.GaussianBlur(np.roll(o,int(sz*.06),0),(0,0),sz*.09)*.55
    G=np.tile(np.linspace(0,1,hh)[:,None],(n,1)); G=np.pad(G,((P,P),(0,0)),mode='edge'); top,bot=((255,255,255),(206,230,255)) if kind==0 else ((255,240,120),(250,178,16)); edge=(12,40,112)
    fill=np.array(top)[None,None]*(1-G[...,None])+np.array(bot)[None,None]*G[...,None]; al=np.maximum(o,sh*(1-o)); rgb=np.where(o[...,None]>0,np.array(edge,np.float32)[None,None],np.array((4,12,44),np.float32)[None,None]); rgb=rgb*(1-a[...,None])+fill*a[...,None]
    return np.dstack([rgb*al[...,None],al]).astype(np.float32)
def put(fr,im,cx,cy,s=1,al=1,rot=0,mask=None):
    h,w=im.shape[:2]; M=cv2.getRotationMatrix2D((w/2,h/2),rot,s); M[0,2]+=cx-w/2; M[1,2]+=cy-h/2; ex=abs(math.sin(math.radians(rot)))*max(w,h)*s/2
    x0=max(0,int(cx-w*s/2-4-ex)); x1=min(W,int(cx+w*s/2+5+ex)); y0=max(0,int(cy-h*s/2-4-ex)); y1=min(H,int(cy+h*s/2+5+ex))
    if x1<=x0 or y1<=y0 or al<=0: return
    M[0,2]-=x0; M[1,2]-=y0; o=cv2.warpAffine(im,M,(x1-x0,y1-y0),flags=cv2.INTER_AREA if s<.7 else cv2.INTER_LINEAR)*al
    if mask is not None: o=o*mask[y0:y1,x0:x1,None]
    fr[y0:y1,x0:x1]=fr[y0:y1,x0:x1]*(1-o[...,3:4])+o[...,:3]
# ---- soap
def bub(r,foam=1):
    S=2; d=int(r*2)+6; n=d*S; yy,xx=np.mgrid[0:n,0:n].astype(np.float32); c=n/2; q=np.sqrt((xx-c)**2+(yy-c)**2)/(r*S); m=np.clip((1-q)*r*S*.8,0,1); rim=np.clip((q-.55)/.45,0,1)**2.2
    hl=np.exp(-(((xx-c*.68)/(r*S*.2))**2+((yy-c*.62)/(r*S*.14))**2)); hl2=np.exp(-(((xx-c*1.34)/(r*S*.1))**2+((yy-c*1.4)/(r*S*.1))**2))*.6
    if foam: base=np.float32([236,246,255]); al=m; col=base*(1-.0)-rim[...,None]*np.float32([88,56,22])*.75+(q<.55)[...,None]*0; col=col+hl[...,None]*30
    else: base=np.float32([214,238,255]); al=m*(.16+.62*rim); col=base+0*rim[...,None]; al=np.maximum(al,m*np.maximum(hl,hl2)*.95); col=col+(255-col)*np.maximum(hl,hl2)[...,None]
    im=np.dstack([np.clip(col,0,255)*al[...,None],al]); return cv2.resize(im,(d,d),interpolation=cv2.INTER_AREA).astype(np.float32)
random.seed(7); BF=[bub(r) for r in(13,20,28,38,50,64,82)]; BC_=[bub(r,0) for r in(10,15,22,30,42,58)]
def foamsheet(h,w,n,seed):
    random.seed(seed); L=np.zeros((h,w,4),np.float32); L[...,:3]=np.float32([224,240,254]); L[...,3]=1
    for i in range(n):
        u=i/n; b=BF[min(6,int(random.choice([6,5,5,4,4]) if u<.35 else random.choice([5,4,3,3,2]) if u<.7 else random.choice([3,2,1,0,1])))]; h_,w_=b.shape[:2]; x=int(random.uniform(-w_/2,w-w_/2)); y=int(random.uniform(-h_/2,h-h_/2)); X0,Y0=max(0,x),max(0,y); X1,Y1=min(w,x+w_),min(h,y+h_); q=b[Y0-y:Y1-y,X0-x:X1-x]
        L[Y0:Y1,X0:X1,:3]=L[Y0:Y1,X0:X1,:3]*(1-q[...,3:])+q[...,:3]
    return L[...,:3]
if os.path.exists('foam.npy'): FO=np.load('foam.npy').astype(np.float32)
else: FO=foamsheet(H+200,W,2600,3); np.save('foam.npy',FO.astype(np.uint8))
random.seed(5); EDG=[(random.random()*W,random.uniform(-70,40),random.choice([3,4,5,6,5,4])) for _ in range(60)]; DRP=[(random.random(),random.random(),random.choice([0,1,1,2,3,4]),random.uniform(.6,1.4)) for _ in range(40)]
def big(fr,d,blade):   # foam rises (d<0) then a squeegee wipes it off downwards (d>0)
    if d<-.30 or d>.62: return fr
    if d<0:
        y=int(H-(H+160)*ss((d+.30)/.27)); y=max(-120,y); yy=max(0,y); fr[yy:]=FO[yy+60:yy+60+H-yy]
        for x,o,k in EDG: put(fr,BF[k],x,y+o)
        return fr
    y=int(-90+(H+260)*ss(d/.46)); 
    if y<H: a=max(0,y); fr[a:]=FO[a+60:a+60+H-a]
    for x,v,k,q in DRP:    # little bubbles left on the glass
        yy=v*H
        if yy<y-60: dt=(y-yy)/(H+260)*.46; put(fr,BC_[k],x*W,yy+90*dt*q,1,cl(1-(d-.1)/.5))
    put(fr,blade,540,y,1); return fr
def blade():
    S=2; im=Image.new('RGBA',(1180*S,220*S),(0,0,0,0)); D=ImageDraw.Draw(im); D.rounded_rectangle((20*S,120*S,1160*S,150*S),8*S,fill=(24,28,40,255)); D.rounded_rectangle((0,66*S,1180*S,130*S),20*S,fill=(18,58,150,255)); D.rounded_rectangle((0,70*S,1180*S,88*S),9*S,fill=(74,126,226,255)); D.rounded_rectangle((500*S,0,680*S,96*S),26*S,fill=(247,190,30,255)); D.rounded_rectangle((512*S,8*S,548*S,84*S),14*S,fill=(255,224,120,255))
    a=np.asarray(im.resize((1180,220),Image.LANCZOS),np.float32); al=a[...,3]/255; sh=cv2.GaussianBlur(np.roll(al,14,0),(0,0),12)*.4; A=np.maximum(al,sh*(1-al)); return np.dstack([a[...,:3]*al[...,None]+np.float32([6,20,60])*(A-al)[...,None],A]).astype(np.float32)
BL=blade()
# ---- price: red brush stroke, gold number, wiped in behind a front of foam
def price(num,unit,sz):
    f=font(sz); a,hh,_=glyph(num,f,0,150,1.05); o,_,_=glyph(num,f,int(sz*.06),150,1.05); w=a.shape[1]; 
    if w-300>860: return price(num,unit,sz*860/(w-300))
    h=a.shape[0]; uh=int(sz*.42) if unit else 0; T=h+uh; ww=max(w,int(font(sz*.36).getlength(unit,direction='rtl'))+340) if unit else w; A=np.zeros((T,ww),np.float32); OO=A.copy(); x=(ww-w)//2; A[:h,x:x+w]=a; OO[:h,x:x+w]=o
    # brush body
    rs=np.random.RandomState(4); yy,xx=np.mgrid[0:T,0:ww].astype(np.float32); cy=150+hh*.5; n=cv2.resize(rs.rand(T//5+2,3).astype(np.float32),(ww,T),interpolation=cv2.INTER_CUBIC); nn=cv2.GaussianBlur(rs.randn(T,ww//30+2).astype(np.float32),(0,0),1.6); 
    rough=cv2.resize(cv2.GaussianBlur(rs.randn(T,1).astype(np.float32),(0,0),2.2),(1,T))[:,0]*150; rough2=cv2.resize(cv2.GaussianBlur(rs.randn(T,1).astype(np.float32),(0,0),2.2),(1,T))[:,0]*150
    half=hh*.5+6; wave=7*np.sin(xx/70)+4*np.sin(xx/23+1); inside=np.clip((half-np.abs(yy-cy-wave*.5-(xx-ww/2)*-.02))/3,0,1); l=112+rough[:,None]; r=ww-112+rough2[:,None]; B=inside*np.clip((xx-l)/5,0,1)*np.clip((r-xx)/5,0,1)
    Wh=cv2.GaussianBlur(cv2.dilate(B,np.ones((13,13))),(0,0),1); st=cv2.resize(cv2.GaussianBlur(rs.rand(T,4).astype(np.float32),(0,0),1),(ww,T)); red=np.float32([214,18,32])*(.86+.28*st[...,None]); G=np.clip((yy-150)/hh,0,1)[...,None]; gold=np.float32([255,244,130])*(1-G)+np.float32([255,188,10])*G
    rgb=np.ones((T,ww,3),np.float32)*255; rgb=rgb*(1-B[...,None])+red*B[...,None]; AL=Wh; rgb=rgb*(1-OO[...,None])+np.float32([92,4,14])*OO[...,None]; AL=np.maximum(AL,OO); rgb=rgb*(1-A[...,None])+gold*A[...,None]
    if unit:
        u,uhh,_=glyph(unit,font(sz*.36),0,40,1.1); ho,wo=u.shape; X=(ww-wo)//2; Y=int(150+hh*1.0+sz*.17-uhh*.5-40); 
        pill=Image.new('L',(ww,T),0); ImageDraw.Draw(pill).rounded_rectangle((X+10,Y+32,X+wo-10,Y+ho-32),int((ho-64)/2),fill=255); pill=np.asarray(pill,np.float32)/255; rgb=rgb*(1-pill[...,None])+np.float32([14,46,126])*pill[...,None]; AL=np.maximum(AL,pill); Ue=np.zeros((T,ww),np.float32); Ue[Y:Y+ho,X:X+wo]=u[:T-Y]; rgb=rgb*(1-Ue[...,None])+255*Ue[...,None]
    sh=cv2.GaussianBlur(np.roll(AL,12,0),(0,0),16)*.42; F=np.maximum(AL,sh*(1-AL)); return np.dstack([rgb*AL[...,None]+np.float32([4,12,44])*(F-AL)[...,None],F]).astype(np.float32)
PI={}
def pimg(n,u,s):
    if (n,u,s) not in PI: PI[(n,u,s)]=price(n,u,s)
    return PI[(n,u,s)]
XR=np.arange(W,dtype=np.float32)[None].repeat(H,0)
def pop(fr,t,p):
    a,b,n,u,cx,cy,sz=p; im=pimg(n,u,sz); h,w=im.shape[:2]; d=t-a; L=max(-60,cx-w/2+40); Rr=min(W+60,cx+w/2-40); q=ss(d/.34); X=Rr+60-(Rr-L+160)*q; out=cl((b-t)/.07)
    mask=np.clip((XR-X)/24,0,1) if q<1 else None; put(fr,im,cx,cy,(1+.05*math.exp(-max(0,d-.34)*9)*(d>.34)+.012*d)*(.9+.1*out),out,0,mask)
    rs=random.Random(int(a*100)); T=cy-h/2+120; Bt=cy+h/2-120
    for i in range(46):
        k=rs.choice([2,3,3,4,5]); y=rs.uniform(T,Bt); o=rs.uniform(-60,70)
        if q<1: put(fr,BF[k],X+o,y)
    for i in range(16):   # stray bubbles float up
        bx=rs.uniform(L,Rr); by=rs.uniform(T,Bt); t1=(Rr-bx)/(Rr-L+1)*.3; e=d-t1
        if 0<e<1.1: put(fr,BC_[rs.choice([1,2,3,4])],bx+18*math.sin(e*5+i),by-190*e*rs.uniform(.6,1.3)-20,min(1,.4+e*4),cl((1.1-e)/.35)*out)
# ---- logo card, whatsapp pill
def card(im,pad=26,rad=44):
    h,w=im.shape[:2]; P=40; m=Image.new('L',(w+2*pad,h+2*pad),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w+2*pad-1,h+2*pad-1),rad,fill=255); m=np.pad(np.asarray(m,np.float32)/255,P); c=np.full((*m.shape,3),255,np.float32); c[P+pad:P+pad+h,P+pad:P+pad+w]=im; sh=cv2.GaussianBlur(np.roll(m,12,0),(0,0),15)*.45; A=np.maximum(m,sh*(1-m)); return np.dstack([c*m[...,None]+np.float32([4,12,44])*(A-m)[...,None],A]).astype(np.float32)
lg=cv2.imread('lg1.png')[12:298,2:520][...,::-1].astype(np.float32); mx=lg.max(2); mn=lg.min(2); k=np.clip(((mx-mn)-34)/40,0,1); k=np.maximum(k,np.clip((150-mx)/40,0,1)); k=cv2.GaussianBlur(k,(0,0),.6)[...,None]; lg=255*(1-k)+lg*k; lg[:130,395:]=255; q_=lg[274:]; q_[(q_[...,2]<q_[...,0]-50)]=255
def lgc(w): return card(cv2.resize(lg,(w,int(lg.shape[0]*w/lg.shape[1])),interpolation=cv2.INTER_CUBIC).clip(0,255))
LA,LB=lgc(600),lgc(720)
def wpill(num,w=900):
    S=2; h=150; im=Image.new('RGB',(w*S,h*S),(14,46,126)); wa=Image.open('lg2.png').convert('RGB'); D=ImageDraw.Draw(im); R=52
    D.ellipse(((90-R)*S,(75-R)*S,(90+R)*S,(75+R)*S),fill=(255,255,255)); D.polygon([(44*S,128*S),(50*S,92*S),(80*S,118*S)],fill=(255,255,255)); R=45; D.ellipse(((90-R)*S,(75-R)*S,(90+R)*S,(75+R)*S),fill=(34,188,72))
    g=np.asarray(wa)[62:185,92:222]; gm=np.clip((g.min(2).astype(np.float32)-120)/90,0,1); gi=Image.fromarray((gm*255).astype(np.uint8)).resize((56*S,54*S),Image.LANCZOS); im.paste((255,255,255),(62*S,48*S),gi)
    f=ImageFont.truetype(K+'Rubik.ttf',100*S); f.set_variation_by_axes([800]); D.text(((w+120)//2*S,77*S),num,font=f,fill=(255,255,255),anchor='mm'); a=np.asarray(im.resize((w,h),Image.LANCZOS),np.float32); return card_round(a)
def card_round(a):
    h,w=a.shape[:2]; P=40; m=Image.new('L',(w*2,h*2),0); ImageDraw.Draw(m).rounded_rectangle((0,0,2*w-1,2*h-1),h,fill=255); m=np.pad(np.asarray(m.resize((w,h),Image.LANCZOS),np.float32)/255,P); c=np.pad(a,((P,P),(P,P),(0,0))); o=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13))); rgb=255*(1-m[...,None])+c*m[...,None]; sh=cv2.GaussianBlur(np.roll(o,12,0),(0,0),15)*.45; A=np.maximum(o,sh*(1-o)); return np.dstack([rgb*o[...,None]+np.float32([4,12,44])*(A-o)[...,None],A]).astype(np.float32)
WP=wpill('0550960010')
TB=capimg('فرع تبوك',120,1)
CH={}
def cimg(t,z,k=0):
    if (t,z,k) not in CH: CH[(t,z,k)]=capimg(t,z,k)
    return CH[(t,z,k)]
def check(n=150):
    S=4; im=Image.new('RGBA',(n*S,n*S),(0,0,0,0)); D=ImageDraw.Draw(im); D.ellipse((0,0,n*S-1,n*S-1),fill=(255,255,255,255)); D.ellipse((9*S,9*S,(n-9)*S,(n-9)*S),fill=(36,184,84,255)); L=[(.29*n*S,.52*n*S),(.44*n*S,.67*n*S),(.72*n*S,.35*n*S)]; D.line(L,fill=(255,255,255,255),width=int(n*S*.1),joint='curve'); a=np.asarray(im.resize((n,n),Image.LANCZOS),np.float32); al=a[...,3:]/255; return np.dstack([a[...,:3]*al,al]).astype(np.float32)
CK=check()
# ---- 3D scenes
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); r=np.sqrt(((xx-540)/900)**2+((yy-820)/1250)**2)
BG=np.dstack([np.interp(r,[0,.5,1.2],q) for q in zip((206,234,255),(112,184,244),(18,84,190))]).astype(np.float32)
random.seed(9); FL=[(random.random()*W,random.random()*H,random.choice([2,3,4,5,5]),random.uniform(30,90)) for _ in range(20)]
SM={}
def smoke(i):
    if 'a' not in SM:
        raw=subprocess.run(['ffmpeg','-v','error','-i','../kit/smoke/thick_a.mp4','-t','4','-vf','fps=30,scale=270:480:force_original_aspect_ratio=increase,crop=270:480,format=gray','-f','rawvideo','-'],capture_output=True).stdout; SM['a']=np.frombuffer(raw,np.uint8).reshape(-1,480,270)
    a=SM['a']; return cv2.resize(a[i%len(a)],(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255
def d3(n,t,a):
    d=t-a; i=int(round(d*FPS))+1; bg=BG.copy()
    for x,y,k,v in FL: put(bg,BC_[k],x+20*math.sin(t*1.3+x),(y-v*t)%(H+160)-80,1.2)
    p=lambda j:f'r/{n}/{j:04d}.png'
    def rd(j):
        im=cv2.imread(p(j),-1) if os.path.exists(p(j)) else None
        return None if im is None else cv2.cvtColor(im,cv2.COLOR_BGRA2RGBA).astype(np.float32)
    N=240 if n=='k' else 191; i=max(1,min(N,i)); im=rd(i)
    if im is None:
        A,B=rd(i-1),rd(i+1); im=(A+B)/2 if A is not None and B is not None else A if A is not None else B
        j=i
        while im is None and j>1: j-=1; im=rd(j)
        if im is None: return bg
    im=cv2.resize(im,(W,H),interpolation=cv2.INTER_LANCZOS4); al=np.clip(im[...,3:]/255,0,1); rgb=im[...,:3]; rgb=rgb+(rgb-cv2.GaussianBlur(rgb,(0,0),1.5))*.6; l=rgb.mean(2,keepdims=True); rgb=np.clip((l+(rgb-l)*1.12)*1.05,0,255); im=np.dstack([rgb*al,al]).astype(np.float32)
    if n=='f': cy,sc=960+225,.87
    else: cy,sc=960+120*(1-ss((d-3.3)/.9)),1
    sh=cv2.warpAffine(im[...,3],np.float32([[sc,0,540-540*sc+14],[0,sc,cy-960*sc+40]]),(W,H)); sh=cv2.resize(cv2.GaussianBlur(cv2.resize(sh,(W//4,H//4)),(0,0),12),(W,H))[...,None]; bg=bg*(1-.32*sh); put(bg,im,540,cy,sc)
    if n=='k':
        for s0,s1,pw in((2.9,4.25,.62),(4.5,5.3,.5),(5.5,6.0,.5),(6.15,6.6,.5),(6.68,7.1,.45),(7.2,7.8,.5)):
            if s0<d<s1: q=smoke(int((d-s0)*40)+18)*pw*2.1*math.sin(math.pi*(d-s0)/(s1-s0))**.7; bg=bg+(255-bg)*np.clip(q,0,1)[...,None]
    return bg
# ---- real shots
def load(s):
    t0,t1,src,a,sp,vw=s; n=int(round((t1-t0)*FPS))+2; g=',hqdn3d=2:1:3:3,unsharp=5:5:.5' if '/k' in src else ''
    raw=subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-i',src,'-vf',f'setpts=(PTS-STARTPTS)/{sp},fps=30,scale={W}:{H}:flags=lanczos{g},eq=contrast=1.06:saturation=1.12:gamma=1.05','-frames:v',str(n),'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(-1,H,W,3)
cache={}
def real(k,t):
    s=SH[k]
    if k not in cache: cache.clear(); cache[k]=load(s)
    F=cache[k]; i=min(len(F)-1,int((t-s[0])*FPS+.01)); u=cl((t-s[0])/(s[1]-s[0])); z,cx,ya,ys=s[5](u); x0=cl(cx-W/2/z,0,W-W/z); y0=cl(ya-ys/z,0,H-H/z); M=np.float32([[z,0,-x0*z],[0,z,-y0*z]]); f=cv2.warpAffine(F[i],M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    if s[0]==58.05: f=cv2.resize(cv2.GaussianBlur(cv2.resize(f,(W//4,H//4)),(0,0),4.5),(W,H)); f=f*.5+np.float32([16,84,200])*.5
    return f
def scene(t):
    for k,s in enumerate(SH):
        if s[2].endswith('k1.mov') and s[0]-1e-6<=t<s[1]-1e-6: return real(k,t)
    for a,b,n in D3:
        if a-1e-6<=t<b-1e-6: return d3(n,t,a)
    for k,s in enumerate(SH):
        if s[0]-1e-6<=t<s[1]-1e-6: return real(k,t)
    return real(len(SH)-1,t)
def trans(fr,t):
    for c,k in CUT:
        d=t-c
        if k=='whip' and -.1<d<.1:
            q=(1-abs(d)/.1)**1.5; n=int(20+260*q); off=int(420*q if d>=0 else -420*q); fr=np.roll(fr,-off,1); fr=cv2.blur(cv2.resize(fr,(W//2,H//2)),(n//2|1,1)); return cv2.resize(fr,(W,H))
        if k=='zoom' and -.1<d<.1:
            q=(1-abs(d)/.1)**1.6; acc=0; s0=1+(.45*q if d<0 else .25*q); sm=cv2.resize(fr,(W//2,H//2))
            for j in range(7): M=cv2.getRotationMatrix2D((W/4,H/4),0,s0*(1+.16*q*j/6)); acc=acc+cv2.warpAffine(sm,M,(W//2,H//2),borderMode=cv2.BORDER_REFLECT)
            b=cv2.resize(acc/7,(W,H)); w=cl(q*3); return fr*(1-w)+b*w if s0<1.02 else b
        if k=='punch' and 0<=d<.16: q=1-d/.16; M=cv2.getRotationMatrix2D((W/2,H/2),0,1+.12*q*q); fr=cv2.warpAffine(fr,M,(W,H)); return fr+(255-fr)*(.6*q**2)
    return fr
CI=[None]*len(CAP)
def over(fr,t):
    v=t-O
    for p in PR:
        if p[0]<=t<p[1]: pop(fr,t,p)
    for j,c in enumerate(CAP):
        if c[0]<=t<c[1]:
            if CI[j] is None: CI[j]=capimg(c[2],c[3],c[5])
            u=(t-c[0])/.2; put(fr,CI[j],c[4][0],c[4][1]+30*(1-eo(u)),(.8+.2*bk(u))*(1+.012*(t-c[0])),cl((t-c[0])/.07)*cl((c[1]-t)/.06))
            if 27.8<v<32.76 and c[2]!='من داخل وبرا': w=font(c[3]).getlength(c[2],direction='rtl'); e=t-c[0]-.16; (e>0) and put(fr,CK,540-w/2-110,c[4][1],.9*bk(e/.18),cl(e/.06)*cl((c[1]-t)/.06))
    if 1.2<=v<3.34: u=(v-1.2)/.24; put(fr,LA,540,440,.6+.4*bk(u),cl(u*3)*cl((3.34-v)/.07))
    # kitchen header
    if 24.98<=v<27.8 and not 25.42<=v<26.24:
        e=v-24.98; put(fr,cimg('المطبخ كامل',130),540,320,.8+.2*bk(e/.2),cl(e/.07)*cl((27.8-v)/.08))
        if v>=26.24: pop(fr,t,(26.24+O,27.8+O,'280','ريال',540,585,230))
    if 25.44<=v<26.22: e=v-25.44; put(fr,cimg('بالبخار!',200,1),540,420,.8+.2*bk(e/.2),cl(e/.07)*cl((26.22-v)/.06))
    if 37.1<=v<43.26:  # flat: the price climbs with every room
        al=cl((v-37.1)/.08)*cl((43.26-v)/.07); n,tx,t0=(550,'غرفتين وصالة',39.5) if v<41.5 else (600,'3 غرف وصالة',41.5) if v<42.12 else (650,'4 غرف وصالة',42.12) if v<42.84 else (700,'5 غرف وصالة',42.84)
        if v<38.3: put(fr,cimg('عندك شقة مفروشة؟',124),540,350,.8+.2*bk((v-37.1)/.2),al)
        else:
            e=v-max(t0,38.34) if t0>40 else v-38.34; put(fr,cimg(tx,108),540,312,.85+.15*bk(e/.18),al)
            if v>=39.5:
                if v<41.5: pop(fr,t,(39.5+O,41.5+O,'550','ريال',540,545,200))
                else: put(fr,pimg(str(n),'ريال',200),540,545,1+.16*math.exp(-(v-t0)*9),al)
            if 41.5<=v: e=v-t0; put(fr,cimg('+50',120,1),905,720-90*e,.6+.4*bk(e/.15),cl(e/.05)*cl((.55-e)/.2))
    if 47.5<=v<51.62 or 54.5<=t<58.05:
        u=(v-47.5)/.24 if v<52 else (t-54.5)/.01; y=620 if v<49.16 else 700 if v<52 else 640; e=(1 if u<1 else 1+.025*max(0,math.sin((t)*5))); put(fr,WP,540,y,(.6+.4*bk(u))*e*.94,cl(u*3)*(cl((51.62-v)/.06) if v<52 else 1))
    if t>=58.05:
        e=t-58.2; put(fr,LB,540,600,.7+.3*bk(e/.25),cl(e/.1)); e=t-58.38; put(fr,TB,540,930,.7+.3*bk(e/.25),cl(e/.1)); e=t-58.5; put(fr,WP,540,1115,.7+.3*bk(e/.25),cl(e/.1))
    return fr
def frame(n):
    t=n/FPS; fr=over(trans(scene(t),t),t)
    for c in BIG: fr=big(fr,t-c,BL)
    return np.clip(fr,0,255).astype(np.uint8)
if __name__=='__main__':
    if pv:
        os.makedirs('pv',exist_ok=True); ims=[cv2.resize(frame(int(round(t*FPS))),(300,533),interpolation=cv2.INTER_AREA) for t in pv]
        while len(ims)%8: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite('pv/'+sys.argv[1],np.vstack([np.hstack(ims[i:i+8]) for i in range(0,len(ims),8)])[...,::-1]); sys.exit()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709','-c:v','libx264','-crf','15','-preset','veryfast','-pix_fmt','yuv420p',sys.argv[1]],stdin=subprocess.PIPE)
    for n in range(*rng): p.stdin.write(frame(n).tobytes())
    p.stdin.close(); p.wait()
