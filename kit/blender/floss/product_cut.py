import cv2,numpy as np
im=cv2.imread('prod.png').astype(np.float32); H,W=im.shape[:2]
def poly(p,bl=1.6):
    m=np.zeros((H*2,W*2),np.uint8); cv2.fillPoly(m,[(np.array(p)*2).astype(np.int32)],255,cv2.LINE_AA); m=cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32); return cv2.GaussianBlur(m,(0,0),bl)/255
def sm(pts,n=400):   # smooth curve through the points, in y order
    p=np.array(pts,float); t=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; u=np.linspace(0,t[-1],n); x=np.interp(u,t,p[:,0]); y=np.interp(u,t,p[:,1]); k=np.hanning(25); k/=k.sum()
    f=lambda a:np.convolve(np.pad(a,12,mode='reflect',reflect_type='odd'),k,'valid'); return list(zip(f(x),f(y)))
B=1390
L1=sm([(234,756),(207,812),(184,872),(175,915),(170,1000),(167,1120),(167,1250),(172,1390),(175,1490),(174,1590),(172,1690),(168,1790),(166,1834)])
R1=sm([(484,756),(524,822),(548,880),(552,915),(554,1000),(556,1200),(558,1390),(561,1490),(566,1590),(570,1690),(576,1790),(579,1832)])
seam=[(166+ (579-166)*u, 1834+30*np.sin(np.pi*u)**.8-2*u) for u in np.linspace(0,1,60)]
body=poly([(x+3,y) for x,y in L1]+seam+[(x-3,y) for x,y in R1[::-1]])
col=poly([(249,688),(232,750),(238,762),(480,762),(485,745),(476,715),(468,688),(440,678),(400,682),(405,690),(310,690),(300,676),(262,680)],1.2)
base=poly([(326,612),(322,650),(308,690),(312,700),(402,700),(404,688),(392,655),(388,612)],1.2)
tube=poly([(326,616),(330,400),(329,250),(325,160),(310,112),(268,62),(270,46),(288,42),(345,88),(364,135),(370,170),(378,350),(384,616)],1.2)
LT=sm([(167,1838),(163,1890),(146,1990),(132,2090),(121,2190),(111,2290),(102,2390),(96,2490),(92,2590),(91,2660)],300)
RT=sm([(579,1836),(588,1890),(608,1990),(626,2090),(640,2190),(650,2290),(660,2390),(668,2490),(671,2590),(671,2645)],300)
bot=[(103,2690),(150,2718),(230,2742),(330,2755),(420,2755),(530,2742),(610,2718),(654,2690)]
tank=poly(LT+bot+RT[::-1])*(1-body)
v=im.copy(); mxr=im[...,1]+16+.10*im[...,0]; v[...,2]=np.minimum(im[...,2],mxr); bb=cv2.GaussianBlur((im[...,1:2]>120).astype(np.float32),(0,0),3)[...,None]; bodyc=v*(1-bb)+im*bb
# colours: tank glass loses the purple/wood that shows through
g=(im@np.array([.114,.587,.299],np.float32))[...,None]; smoke=g*np.array([.74,.85,.94],np.float32)+np.array([8,6,4],np.float32)
tk=im*.10+smoke*.90; lo=cv2.GaussianBlur(tk,(0,0),2); tk=tk+(tk-lo)*.5
tb=im.copy(); d=np.clip((g-170)/70,0,1); tcol=np.array([255,240,236],np.float32)*(.72+.28*d); ta=tube[...,None]*np.clip(.42+.58*d+.4*np.clip((np.abs(im-cv2.GaussianBlur(im,(0,0),6)).sum(2,keepdims=True)-14)/40,0,1),0,1)
def over(C,A,c,a): A2=a+A*(1-a); return (c*a+C*(1-a)),A2
def stack(l):
    C=np.zeros((H,W,3),np.float32); A=np.zeros((H,W,1),np.float32)
    for c,a in l:
        a=a[...,None] if a.ndim==2 else a; C,A=over(C,A,c,a)
    return np.dstack([C,A])
plug=poly([(180,1836),(182,1870),(172,1898),(210,1906),(212,1995),(260,2012),(330,2021),(420,2018),(490,2008),(526,1988),(528,1906),(573,1893),(572,1836)])
pipe=poly(sm([(276,2018),(268,2090),(250,2200),(243,2290),(250,2380),(290,2462)],120)+sm([(330,2466),(292,2370),(284,2290),(290,2200),(306,2090),(318,2018)],120)); wt=poly([(290,2462),(312,2440),(345,2432),(380,2444),(400,2468),(360,2480),(310,2480)])
pb=im*.25+smoke*.75
hole=np.clip(plug+pipe+wt,0,1); hm=cv2.dilate((hole>.02).astype(np.uint8)*255,np.ones((15,15),np.uint8))
sml=cv2.resize(tk,(W//4,H//4),interpolation=cv2.INTER_AREA).clip(0,255).astype(np.uint8); ip=cv2.inpaint(sml,cv2.resize(hm,(W//4,H//4),interpolation=cv2.INTER_NEAREST),5,cv2.INPAINT_TELEA); ip=cv2.resize(cv2.GaussianBlur(ip,(0,0),3),(W,H)).astype(np.float32); hs=cv2.GaussianBlur(hm.astype(np.float32),(0,0),6)[...,None]/255
te=tk*(1-hs)+ip*hs; lid=np.zeros((H,W),np.uint8); cv2.ellipse(lid,(373,1852),(206,26),0,0,360,255,7,cv2.LINE_AA); lid=cv2.GaussianBlur(lid,(0,0),1.2).astype(np.float32)/255
top=np.zeros((H,W),np.uint8); cv2.ellipse(top,(373,1852),(206,26),0,0,360,255,-1,cv2.LINE_AA); top=top.astype(np.float32)/255
S={'full':[(tk,tank*.96),(tb*0+tcol,ta),(im,base),(bodyc,body),(im,col)],
   'body':[(pb+40,pipe*.8),(pb+60,wt),(pb,plug),(tb*0+tcol,ta),(im,base),(bodyc,body),(im,col)],
   'tank':[(te,np.maximum(tank,top*.9*(1-0))*.90),(te*0+np.array([46,54,62],np.float32),top*.45),(te*0+np.array([182,190,198],np.float32),lid*.8)]}
for n,l in S.items():
    o=stack(l); np.save(f'p_{n}.npy',cv2.resize(o,(W//2*1,H//2*1),interpolation=cv2.INTER_AREA).astype(np.float32))   # premultiplied BGR
bg=np.zeros((H//2,W//2*3+100,3),np.float32)+np.array([240,104,48],np.float32)
for i,n in enumerate(S): o=np.load(f'p_{n}.npy'); x=i*(W//2+25)+25; bg[:,x:x+W//2]=bg[:,x:x+W//2]*(1-o[...,3:4])+o[...,:3]
cv2.imwrite('prodcut.png',bg.clip(0,255))
