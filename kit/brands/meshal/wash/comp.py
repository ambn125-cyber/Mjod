# غسيل الأرض يكتب العرض: a first-person pressure washer writes every offer on the dirty ground (plane-tracked), walls, or on screen
import os,sys,math,random,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1); W,H,FPS=1080,1920,30; K='../kit/fonts/'
SMALL=os.environ.get('SMALL','13'); ST=os.environ.get('ST','محطة مطر الغامدي')
cl=lambda x,a=0.,b=1.:max(a,min(b,x)); ss=lambda x:(lambda t:t*t*(3-2*t))(cl(x)); vs=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1))
# clip, source in, source out
SEG=[('2272',.1,2.06),('2274',0,2.6),('2277',2.0,2.8),('2279',.8,2.7),('2281',.43,2.4),('2283',.33,3.43),('2284',.13,1.5),('2275',4.3,5.1),('2285',.9,2.97),('2291',0,2.93),('2291',3.13,4.37),('copy',.13,3.13),('photo',0,2.0)]
TR={1:'whip',2:'water',3:'water',4:'whip',5:'zoom',6:'zoom',7:'water',8:'whip',9:'whip',10:None,11:'water',12:'zoomout'}
T0=[];_t=0
for s in SEG: T0.append(_t); _t+=round((s[2]-s[1])*FPS)/FPS
DUR=_t
TW=1200
def font(sz,w=900):
    f=ImageFont.truetype(K+'Rubik.ttf',int(sz)); f.set_variation_by_axes([w]); return f
def glyph(t,w=900):
    f=font(420,w); d='ltr' if all(c in '0123456789' for c in t) else 'rtl'; x=int(f.getlength(t,direction=d))+160; im=Image.new('L',(x,800),0); ImageDraw.Draw(im).text((x//2,400),t,font=f,fill=255,anchor='mm',direction=d); a=np.asarray(im); ys,xs=np.where(a>20); return a[ys.min():ys.max()+1,xs.min():xs.max()+1]
def arrow():
    a=np.zeros((500,400),np.uint8); cv2.fillPoly(a,[np.int32([(200,0),(400,230),(275,230),(275,500),(125,500),(125,230),(0,230)])],255,cv2.LINE_AA); return a
def noise(h,w,s,seed):
    r=np.random.RandomState(seed).rand(int(h/s)+3,int(w/s)+3).astype(np.float32); return cv2.resize(r,(w,h),interpolation=cv2.INTER_CUBIC)
class Tex:
    """items: (text,x0,y0,x1,y1 in 0-1 of the texture, t0,t1)  letters fill their box, washed in right -> left between t0 and t1"""
    def __init__(s,items,TH,seed=1,pad=70):
        s.ih=TH; s.mx,s.my=150,int(TH*.16)+20; iw,ih=TW-300,TH; TH=ih+2*s.my; s.TH=TH; L=np.zeros((TH,TW),np.float32); A=np.full((TH,TW),1e3,np.float32); B=np.zeros((TH,TW),np.float32); s.rows=[]; n1=noise(TH,TW,46,seed)+.5*noise(TH,TW,17,seed+1); n2=noise(TH,TW,9,seed+2); n0=noise(TH,TW,130,seed+3); AL=np.full((TH,TW),50,np.float32)
        yy,xx=np.mgrid[0:TH,0:TW].astype(np.float32)
        for t,x0,y0,x1,y1,a,b in items:
            g=arrow() if t=='^' else glyph(t); X0,Y0,X1,Y1=int(s.mx+x0*iw),int(s.my+y0*ih),int(s.mx+x1*iw),int(s.my+y1*ih); bw,bh=X1-X0,Y1-Y0; w,h=g.shape[1],g.shape[0]; k=min(bw/w,bh/h*1.0); kw=min(bw/w,k*1.25); kh=min(bh/h,k*1.45); q=cv2.resize(g,(int(w*kw),int(h*kh)),interpolation=cv2.INTER_AREA).astype(np.float32)/255; cx,cy=(X0+X1)//2,(Y0+Y1)//2; u,v=cx-q.shape[1]//2,cy-q.shape[0]//2; L[v:v+q.shape[0],u:u+q.shape[1]]=np.maximum(L[v:v+q.shape[0],u:u+q.shape[1]],q); own=np.zeros((TH,TW),np.uint8); own[v:v+q.shape[0],u:u+q.shape[1]]=q>.02; own=cv2.dilate(own,np.ones((9,9)))>0
            l,r,tp,bt=u-30,u+q.shape[1]+30,v-20,v+q.shape[0]+20; C=a+(b-a)*(r-xx)/(r-l)+(n1-.7)*.05; AL=np.where(own,np.clip(C,a,b+.06),AL); d=np.maximum(np.maximum(l-xx,xx-r),np.maximum(tp-yy,yy-bt))+ (n1-.75)*120+(n0-.5)*90
            A=np.where(d<pad,np.minimum(A,np.clip(C,a,b+.06)),A); B=np.maximum(B,np.clip((pad-d)/26,0,1)); s.rows.append((a,b,l,r,tp,bt))
        L=np.clip((cv2.GaussianBlur(L,(0,0),2.2)+(n2-.5)*.22-.5)*5+.5,0,1); s.T=np.dstack([L*B,B,np.minimum(A,50),AL]).astype(np.float32); s.T[...,2]=np.where(B>0,s.T[...,2],50)
    def hit(s,t):
        for a,b,l,r,tp,bt in s.rows:
            if a-.05<=t<=b+.02: u=cl((t-a)/(b-a)); return (r+(l-r)*u,(tp+bt)/2+(bt-tp)*.42*math.sin(u*(b-a)*34)),cl((t-a+.05)/.05)*cl((b+.02-t)/.05)
        return None
def trap(cx,y0,y1,wb,yh): wt=wb*(y0-yh)/(y1-yh); return np.float32([(cx-wt/2,y0),(cx+wt/2,y0),(cx+wb/2,y1),(cx-wb/2,y1)])
def rect(x0,y0,x1,y1): return np.float32([(x0,y0),(x1,y0),(x1,y1),(x0,y1)])
_h={}
def Hm(n,i):
    if n is None: return np.eye(3)
    if n not in _h: d=np.load(f'h/{n}.npz'); _h[n]=dict(zip(d['t'].tolist(),d['H']))
    return _h[n].get(i)
# clip -> list of (track, quad in the reference frame, Tex, material, jet source xy, reflection line, (from,to) source seconds)
ROW=lambda *a:a
def price(w,n,a,m,b): return [(w,.08,.0,.92,.36,a,m),(n,.42,.42,1.0,1.0,m+.02,b),('ريال',.0,.52,.37,.95,b-.02,b+.28)]
PL={
'2272':[('g2272',trap(510,1205,1560,820,820),Tex(price('الصغيرة',SMALL,.13,.58,1.25),1150,1),'g',(900,2020),1190,(0,9))],
'2274':[('g2274',trap(415,1255,1530,760,800),Tex([('الوسط',.64,.0,1.0,.40,.02,.34),('18',.62,.46,1.02,1.0,.38,.8),('الكبيرة',-.02,.0,.38,.40,1.22,1.6),('20',-.04,.46,.40,1.0,1.64,2.1)],1050,5,48),'g',(880,2020),1230,(0,9))],
'2279':[('g2279',trap(590,1290,1480,600,830),Tex([('مغسلة',.16,.0,.84,.38,.85,1.25),('المشعل',.0,.43,1.0,1.0,1.28,1.85)],1000,9),'g',(200,2020),1300,(0,9))],
'2281':[('g2281',trap(560,1440,1600,960,900),Tex([('أجود أنواع',.1,.0,.9,.44,.5,1.14),('الصابون',.06,.5,.94,1.0,1.14,1.85)],800,13),'g',(900,2020),1400,(0,9))],
'2283':[(None,rect(90,235,990,490),Tex([('القزاز',.70,.0,1.0,.42,.38,.8),('البودي',.36,.0,.66,.42,1.02,1.4),('الكفرات',.0,.0,.32,.42,1.48,1.95),('لايف لاينز',.1,.5,.9,1.0,2.3,2.95)],383,17),'f',(1180,-90),0,(0,9))],
'2284':[(None,rect(110,235,970,350),Tex([('الطبلون',.52,.0,1.0,1.0,.17,.52),('رسفل',.02,.0,.44,1.0,.85,1.2)],173,21,50),'f',(-90,-60),0,(0,9))],
'2285':[('g2285',trap(515,1285,1530,720,830),Tex([('العرض مستمر',.04,.0,.96,.36,.95,1.7),('15',.46,.42,1.0,1.0,1.74,2.2),('يوم',.02,.48,.42,.98,2.22,2.5)],1100,25),'g',(900,2020),1290,(0,9))],
'2291':[('gA',trap(520,1230,1560,900,830),Tex([('الفيصلية',.0,.0,1.0,1.0,.3,.95)],800,29),'g',(200,2020),1200,(0,2.0)),
        ('gB',trap(560,1250,1600,940,830),Tex([('محطة',.2,.0,.8,.40,1.72,2.0),(ST.split(' ',1)[1],.0,.46,1.0,1.0,2.04,2.6)],950,33),'g',(880,2020),1230,(1.5,3.67)),
        ('gC',trap(560,1230,1600,900,830),Tex([('هنا',.34,.1,1.0,.95,3.55,3.9),('^',.02,.0,.28,1.0,3.94,4.15)],900,37),'g',(880,2020),1200,(3.34,9))],
'copy':[('wcopy',rect(110,345,970,760),Tex([('من 9 الصباح',.04,.0,.96,.46,.95,1.55),('لين 11 بالليل',.0,.54,1.0,1.0,2.0,2.65)],580,41),'f',(1180,1100),0,(0,9))],
'photo':[(None,trap(530,1250,1590,1150,880),Tex([('مغسلة المشعل',.0,.0,1.0,.52,.08,.55),('محطة مطر الغامدي',.11,.58,.89,1.0,.58,1.05)],900,45),'g',(900,2020),1190,(0,9))]}
# ---- clips
_c={}
def clip(n):
    if n not in _c:
        _c.clear()
        if n=='photo':
            i=cv2.cvtColor(cv2.imread('photo.png'),cv2.COLOR_BGR2RGB); _c[n]=i
        else:
            p=f'r/{n}.mp4' if n in('2274','2281','2283','2284','2285') else f's/{n}.mp4'; raw=subprocess.run(['ffmpeg','-v','error','-i',p,'-vf','eq=contrast=1.07:saturation=1.10:gamma=1.04','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout; _c[n]=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3)
    return _c[n]
PLATE={'2272':[('p2272',40,(726,950,792,993),0,999)],'2274':[('p2274',40,(794,988,868,1035),0,999)],'2285':[('p2285',25,(600,942,646,975),0,999)],'2281':[('p2281',10,(942,895,987,925),0,999)],'2283':[('p2283',20,(944,852,986,880),0,999)],'2275':[('p2275',145,(796,984,1052,1092),0,999)],'2291':[('pA',20,(568,961,623,992),0,60),('pC',145,(660,1014,716,1052),105,999)],'photo':[(None,0,(660,937,705,966),0,999)]}
def plate(fr,n,i,pm=None):
    for h,f,q,a,b in PLATE.get(n,[]):
        M=Hm(h,i)
        if M is None or not a<=i<=b: continue
        p=cv2.perspectiveTransform(rect(*q)[None],M@np.linalg.inv(Hm(h,f)))[0]; m=np.zeros((H,W),np.float32); cv2.fillConvexPoly(m,p.astype(np.int32),1); w=max(6,float(p[:,0].max()-p[:,0].min())); m=cv2.GaussianBlur(cv2.dilate(m,np.ones((5,5))),(0,0),2)[...,None]
        if pm is not None: m=m*(1-pm)
        x0,y0=np.clip(p.min(0).astype(int)-60,0,[W-1,H-1]); x1,y1=np.clip(p.max(0).astype(int)+60,1,[W,H])
        if x1<=x0 or y1<=y0: continue
        s=fr[y0:y1,x0:x1]; g=max(3,int(w/5)); z=cv2.resize(cv2.resize(s,(max(1,(x1-x0)//g),max(1,(y1-y0)//g)),interpolation=cv2.INTER_AREA),(x1-x0,y1-y0),interpolation=cv2.INTER_CUBIC); fr[y0:y1,x0:x1]=s*(1-m[y0:y1,x0:x1])+z*m[y0:y1,x0:x1]
    return fr
GR=noise(H//2,W//2,2.2,3)*.5+noise(H//2,W//2,6,4)*.5
def jet(fr,src,p,al,t,sc=1.):
    """white water stream from src to p (screen px)"""
    w2,h2=W//2,H//2; yy,xx=np.mgrid[0:h2,0:w2].astype(np.float32); s=np.float32(src)/2; e=np.float32(p)/2; d=e-s; L=float(np.hypot(*d))+1e-3; ux,uy=d/L; u=((xx-s[0])*ux+(yy-s[1])*uy)/L; v=-(xx-s[0])*uy+(yy-s[1])*ux; v=v+ (u*(1-u))*26*math.sin(t*9)+np.sin(u*17-t*60)*1.6*u
    wd=(15-7*np.clip(u,0,1))*sc; m=(u>-.1)&(u<1.02); i=((u*190-t*2600)%997).astype(np.int32)%h2; j=(np.clip(v/wd,-3,3)*14+60+u*9).astype(np.int32)%w2; n=GR[i,j]
    a=(np.exp(-(v/wd)**2*1.2)*(.10+1.0*n)+np.exp(-(v/(wd*.4))**2)*.30*(.5+n)+np.exp(-(v/(wd*2.8))**2)*.13*(.4+n))*m*(.62+.38*np.clip(u,0,1))*np.clip((1.02-u)/.03,0,1)
    a=cv2.resize(np.clip(a,0,.96).astype(np.float32),(W,H))[...,None]*al; return fr*(1-a)+np.float32([240,248,255])*a
def mist(fr,pts,t,sc=1.):
    """pts: [(time,(x,y))] recent hits -> mist clouds + flying drops"""
    a=np.zeros((H//4,W//4),np.float32); dr=np.zeros((H,W),np.float32)
    for k,(tk,p) in enumerate(pts):
        e=max(0.,t-tk); rs=random.Random(int(tk*1000)); r=(10+70*e**.6)*sc/4*1.6; x=(p[0]+rs.uniform(-25,25)*sc)/4; y=(p[1]-60*e*sc)/4; am=.34*max(0,1-e/.5)**1.6
        x0,x1,y0,y1=max(0,int(x-3*r)),min(W//4,int(x+3*r)+1),max(0,int(y-3*r)),min(H//4,int(y+3*r)+1)
        if x1>x0 and y1>y0: yy,xx=np.mgrid[y0:y1,x0:x1]; a[y0:y1,x0:x1]=1-(1-a[y0:y1,x0:x1])*(1-am*np.exp(-((xx-x)**2+((yy-y)*1.25)**2)/(2*r*r)))
        for _ in range(7):
            an=rs.uniform(-2.9,-.25); sp=rs.uniform(250,900)*sc; X=p[0]+math.cos(an)*sp*e; Y=p[1]+math.sin(an)*sp*e*.8+1500*e*e*sc; X2=X-math.cos(an)*sp*.016; Y2=Y-(math.sin(an)*sp*.8+3000*e*sc)*.016
            if e<.42: cv2.line(dr,(int(X2*8),int(Y2*8)),(int(X*8),int(Y*8)),max(0.,.9*(1-e/.42)),rs.choice([1,2,2,3]),cv2.LINE_AA,3)
    n=cv2.resize(np.roll(GR,(-int(t*220),int(t*60)),(0,1)),(W//4,H//4)); a=cv2.resize(a*(.55+.8*n),(W,H)); a=np.clip(np.maximum(a,dr),0,.93)[...,None]; return fr*(1-a)+np.float32([236,245,252])*a
def wash(fr,n,i,tt,pers):
    """tt = source seconds"""
    jets=[]
    for tr,quad,tx,mat,src,ym,(ta,tb) in PL.get(n,[]):
        if not ta<=tt<tb: continue
        M=Hm(tr,i)
        if M is None: continue
        P0=cv2.getPerspectiveTransform(rect(tx.mx,tx.my,TW-tx.mx,tx.my+tx.ih),quad); M=M@P0
        if tx.rows[0][0]-.1<tt:
            q=cv2.perspectiveTransform(rect(0,0,TW,tx.TH)[None],M)[0]; x0,y0=np.clip(np.floor(q.min(0)).astype(int)-4,0,[W,H]); x1,y1=np.clip(np.ceil(q.max(0)).astype(int)+4,0,[W,H])
            if x1-x0>8 and y1-y0>8:
                S=np.float32([[1,0,-x0],[0,1,-y0],[0,0,1]]); D=np.float64([[2,0,.5],[0,2,.5],[0,0,1]]); m=cv2.warpPerspective(tx.T,D@S@M,((x1-x0)*2,(y1-y0)*2),flags=cv2.INTER_LINEAR,borderValue=(0,0,50,50)); m=cv2.resize(m,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA)
                L,B,A=m[...,0:1],m[...,1:2],m[...,2:3]; on=vs((tt-m[...,3:4])/.07); wet=B*vs((tt-A+.02)/.10); L=L*on; G=fr[y0:y1,x0:x1]; fro=np.exp(-np.maximum(tt-A,0)/.13)*(tt>A)*B
                if mat=='g':
                    lo=cv2.GaussianBlur(G,(0,0),5); det=(G.mean(2,keepdims=True)+12)/(lo.mean(2,keepdims=True)+12); lum=cv2.GaussianBlur(G.mean(2),(0,0),40)[...,None]; ref=cl(float(np.median(lum)),60,200)
                    yr=np.clip(2*ym-np.arange(y0,y1),0,H-1); rf=cv2.GaussianBlur(fr[yr][:,x0:x1],(0,0),sigmaX=3,sigmaY=13)
                    dark=lo*.34*(1+1.0*(det-1))+rf*.20+np.float32([2,5,10]); clean=np.float32([252,250,243])*np.clip(.88+.22*(lum/ref-1),.74,1.05)*np.clip(1+.55*(det-1),.72,1.12)
                    ed=cv2.GaussianBlur(L,(0,0),3)[...,None]; G2=G*(1-wet)+dark*wet; G2=G2*(1-.35*ed*(1-L)); G2=G2*(1-L)+clean*L
                else:
                    lb=cv2.GaussianBlur(L,(0,0),9)[...,None]; G2=G*(1-.62*wet)+np.float32([8,14,40])*.35*wet; h=cv2.GaussianBlur(L,(0,0),5); sh=np.clip((h-np.roll(np.roll(h,5,0),3,1))*1.6,-.35,.35)[...,None]; nn=cv2.resize(GR[:400,:500],(x1-x0,y1-y0))[...,None]; foam=np.float32([250,252,255])*(.97+sh*.45+(nn-.5)*.10); G2=G2*(1-L)+foam*L
                nn=cv2.resize(GR[:500,:500],(x1-x0,y1-y0))[...,None]; fr_=np.clip(fro*(.35+1.1*nn),0,.95); G2=G2*(1-fr_)+np.float32([244,250,255])*fr_; fr[y0:y1,x0:x1]=np.clip(G2,0,255)
        pts=[]
        for k in range(0,16):
            tk=math.floor(tt*FPS*1.5)/FPS/1.5-k/FPS/1.5; h=tx.hit(tk)
            if h: pts.append((tk,cv2.perspectiveTransform(np.float32([[h[0]]]),M)[0,0]))
        h=tx.hit(tt); jets.append((src,cv2.perspectiveTransform(np.float32([[h[0]]]),M)[0,0] if h else None,h[1] if h else 0,pts))
    if pers is not None: fr=fr*(1-pers)+ORI[0]*pers
    for src,p,al,pts in jets:
        if pts: fr=mist(fr,pts,tt)
        if p is not None: fr=jet(fr,src,p,al,tt)
    return fr
ORI=[None]
def frame(n):
    t=n/FPS; k=max(i for i in range(len(SEG)) if T0[i]<=t+1e-6); c,a,b=SEG[k]; tt=a+t-T0[k]; F=clip(c)
    if c=='photo':
        u=(t-T0[k])/(b-a); z=1.0+.05*ss(u); M=np.float32([[z,0,545-545*z],[0,z,1400-1400*z]]); fr=plate(F.astype(np.float32).copy(),c,0); ORI[0]=fr.copy(); fr=wash(fr,c,0,tt,None); fr=cv2.warpAffine(fr,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    else:
        i=min(len(F)-1,int(round(tt*FPS))); mp=f'm/{c}/{i:04d}.png'; pm=cv2.imread(mp,0)[...,None].astype(np.float32)/255 if os.path.exists(mp) else None; fr=plate(F[i].astype(np.float32).copy(),c,i,pm); ORI[0]=fr.copy(); fr=wash(fr,c,i,tt,pm)
    # price hit: tiny punch
    for c2,tp in PUNCH:
        if c2==c and 0<=tt-tp<.3: z=1+.045*math.exp(-(tt-tp)*13); M=np.float32([[z,0,540-540*z],[0,z,1300-1300*z]]); fr=cv2.warpAffine(fr,M,(W,H),borderMode=cv2.BORDER_REPLICATE)
    # cut = a slap of water across the lens
    for j in range(1,len(SEG)):
        d=t-T0[j]
        if -.1<d<.14 and TR.get(j)=='water': fr=slap(fr,d,j)
        elif -.134<d<.17 and TR.get(j): fr=move(fr,d,j,TR[j])
    fr=mapcard(fr,t)
    return np.clip(fr,0,255).astype(np.uint8)
_mc=cv2.cvtColor(cv2.imread('mapcard2.png',-1),cv2.COLOR_BGRA2RGBA).astype(np.float32)
def mapcard(fr,t):
    """the station's Google Maps card (from the client's screenshot) drops in over the night sky while the name is said"""
    a,b=T0[9]+1.5,T0[10]+.90; 
    if not a<=t<=b: return fr
    u=cl((t-a)/.42); k=1-math.exp(-6.5*u)*math.cos(8.5*u); k=k if u<1 else 1; o=cl((b-t)/.2); yo=-620*(1-k)-700*(1-ss(o)); c=_mc.copy(); hx=cl((t-T0[9]-2.18)/.55)
    if hx>0:   # marker over the name, right to left
        x1=914; x0=int(x1-(x1-384)*ss(hx)); g=c[22:92,x0:x1,:3]; c[22:92,x0:x1,:3]=g*np.float32([255,226,70])/255
    h,w=c.shape[:2]; z=.97; w2,h2=int(w*z),int(h*z); M=np.float32([[z,0,(W-w2)/2],[0,z,330+yo]]); L=cv2.warpAffine(c,M,(W,760),flags=cv2.INTER_AREA); al=L[...,3:]/255; sh=cv2.GaussianBlur(np.roll(al[...,0],16,0),(0,0),16)[...,None]*.5; top=fr[:760]*(1-sh); fr[:760]=top*(1-al)+L[...,:3]*al; return fr
PUNCH=[('2272',1.25),('2274',.8),('2274',2.1),('2279',1.85),('2285',2.2)]
def _st(seed,sx,sy):
    r=np.random.RandomState(seed).rand(int(H/2/sy)+3,int(W/sx)+3).astype(np.float32); return cv2.resize(r,(W,H//2),interpolation=cv2.INTER_CUBIC)
ST1=_st(3,210,16); ST2=_st(4,120,5); ST3=_st(5,300,90)
def slap(fr,d,j):
    """a sheet of water crosses the lens: refraction + long streaks, covers the cut completely"""
    s=1 if j%2 else -1; p=(d+.1)/.24; q=ss(p/.34)*ss((1-p)/.5); w2=W//2; h2=H//2; off=int(p*w2*.9)
    a=ST1[:,w2-off:W-off]; b=ST2[:,w2-off:W-off]; c=ST3[:,w2-off:W-off]; x=np.linspace(0,1,w2,dtype=np.float32)[None]; lead=p*2.1-.35; cov=vs((lead-x+(c-.5)*.35+(a-.5)*.22)/.12)*vs((x-(p*2.1-1.15)+(c-.5)*.35+(a-.5)*.3)/.25)
    if s<0: a,b,c,cov=(z[:,::-1] for z in(a,b,c,cov))
    yy,xx=np.mgrid[0:h2,0:w2].astype(np.float32); dx=((a-.5)*150+(c-.5)*90)*cov*s; dy=((a-.5)*26+(b-.5)*10)*cov; sm=cv2.resize(fr.astype(np.float32),(w2,h2),interpolation=cv2.INTER_AREA); sm=cv2.blur(sm,(61,3)); rf=cv2.remap(sm,xx+dx,yy+dy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    hi=np.clip((a*.55+b*.45-.5)*2.6,0,1)[...,None]; edge=np.exp(-((lead-x+(c-.5)*.35+(a-.5)*.22)/.10)**2)[...,None]; wt=rf*(.72+.25*a[...,None])+np.float32([216,234,246])*(.10+.50*hi)+np.float32([235,245,252])*edge*.45*(.4+b[...,None]); k=np.clip(cov[...,None]*.97,0,1); out=cv2.resize(np.clip(wt,0,255),(W,H)); k=cv2.resize(k,(W,H))[...,None]; return fr*(1-k)+out*k
def move(fr,d,j,kind):
    """camera moves through the cut: whip = sideways throw, zoom = push through, zoomout = land from close"""
    u=(1+d/.134) if d<0 else (1-d/.17); u=cl(u); e=u*u*(1.6*u-.6) if u>.375 else 0.; e=u**2.4
    if kind=='whip':
        s=1 if j%3 else -1; sh=(-1 if d<0 else 1)*s*e*W*.85; bl=max(1,int(e*330)); q=cv2.warpAffine(fr.astype(np.float32),np.float32([[1,0,sh],[0,1,0]]),(W,H),borderMode=cv2.BORDER_REFLECT_101); return cv2.blur(cv2.blur(q,(bl,1),borderType=cv2.BORDER_REFLECT_101),(max(1,bl//2),1),borderType=cv2.BORDER_REFLECT_101)
    cy=H*.45; z=(1+.9*e) if (d<0) else ((1/(1+.28*e)) if kind=='zoom' else 1+.9*e); n=1 if e<.03 else int(9+30*e); S=2 if e>.25 else 1; b=fr.astype(np.float32); b=cv2.resize(b,(W//S,H//S),interpolation=cv2.INTER_AREA) if S>1 else b; acc=np.zeros_like(b)
    for k in range(n): zz=z*(1+(k/(n-1)-.5)*.34*e if n>1 else 1); acc+=cv2.warpAffine(b,np.float32([[zz,0,W/S/2*(1-zz)],[0,zz,cy/S*(1-zz)]]),(W//S,H//S),borderMode=cv2.BORDER_REFLECT_101)
    acc/=n; return cv2.resize(acc,(W,H),interpolation=cv2.INTER_CUBIC) if S>1 else acc
if __name__=='__main__':
    R=os.environ.get('R')
    if R:
        a,b=(int(x) for x in R.split(':')); b=min(b,round(DUR*FPS)); p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','fast','-crf','14',sys.argv[1]],stdin=subprocess.PIPE)
        for n in range(a,b): p.stdin.write(frame(n).tobytes())
        p.stdin.close(); p.wait()
    else:
        ts=[float(x) for x in sys.argv[2].split(',')]; w=int(os.environ.get('PW','300')); I=[cv2.resize(frame(round(t*FPS)),(w,w*16//9),interpolation=cv2.INTER_AREA) for t in ts]; n=int(os.environ.get('N','6'))
        while len(I)%n: I.append(np.zeros_like(I[0]))
        cv2.imwrite(sys.argv[1],cv2.cvtColor(np.vstack([np.hstack(I[i:i+n]) for i in range(0,len(I),n)]),cv2.COLOR_RGB2BGR))
