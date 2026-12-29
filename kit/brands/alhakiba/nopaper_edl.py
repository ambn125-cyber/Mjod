# out_t0,out_t1, src_t0,src_t1, crop keys [(u, x0,y0,w)] in 600-wide units (h=w*16/9); None = as is
import cv2, sys, subprocess, numpy as np
src,out=sys.argv[1:3]; FPS=30; N=1106
F=lambda t:int(round(t*FPS))
EDL=[
(9.0333,10.4333,25.92,27.30,[(0,5,55,490),(1,5,185,400)]),      # scarf
(12.4333,13.70,31.93,32.72,[(0,20,418,362),(1,30,424,358)]),    # pink gloves+socks
(16.3667,17.6333,7.66,8.95,[(0,75,215,478),(1,95,275,442)]),    # big bag B
(19.60,22.1667,29.80,31.79,[(0,60,462,338),(1,20,430,350)]),    # pink set
(22.1667,23.7333,5.60,7.10,[(0,55,130,524),(1,85,215,478)]),    # big bag A
(23.7333,25.1667,23.69,24.20,[(0,15,150,485),(1,15,170,470)]),  # hat
(25.1667,26.5333,24.56,25.25,[(0,0,110,446),(1,0,170,436)]),    # gloves pack
(26.5333,27.5667,26.95,27.45,[(0,45,360,358),(1,48,372,352)]),   # scarf close
(27.5667,29.5667,27.60,29.60,[(0,180,320,418),(1,195,340,404)]),# blue set
(29.5667,31.20,32.60,33.36,[(0,215,424,358),(1,200,424,358)]),  # pink socks
(31.20,33.7333,7.66,8.98,[(0,95,275,442),(1,105,325,412)]),    # bag -> site
(33.7333,35.40,14.60,16.27,[(0,120,330,400),(1,150,370,370)]),  # kid hands
]
import os
for q in EDL:
    for u,x,y,w in q[4]: assert x>=0 and y>=0 and x+w<=600.5 and y+w*16/9<=1067.5,(q[0],x,y,w)
cv2.setNumThreads(1)
kids=[]
for ix in range(len(EDL)):
    pid=os.fork()
    if pid==0:
        if os.environ.get('ONLY') and str(ix) not in os.environ['ONLY'].split(','): os._exit(0)
        EDL=[EDL[ix]]; break
    kids.append(pid)
else:
    assert all(os.waitpid(p,0)[1]==0 for p in kids); ix=-1
os.makedirs(out+'_f',exist_ok=True)
cap=cv2.VideoCapture(src); fr=[]
need=set()
if ix>=0:
    q=EDL[0]; need=set(range(int(q[2]*FPS)-1,int(q[3]*FPS)+3))
i=0; keep={}
while ix>=0 and i<=max(need):
    if not cap.grab(): break
    if i in need: keep[i]=cap.retrieve()[1]
    i+=1
n=i; dis=cv2.DISOpticalFlow_create(1); H,W=1920,1080
gx,gy=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
cache={}
def at(x):
    i=int(np.floor(x)); a=x-i
    if a<.04: return keep[i]
    if a>.96: return keep[i+1]
    if i not in cache:
        cache.clear(); g=[cv2.cvtColor(cv2.resize(keep[j],(540,960)),cv2.COLOR_BGR2GRAY) for j in (i,i+1)]
        cache[i]=[cv2.resize(dis.calc(p,q,None),(W,H))*2 for p,q in ((g[0],g[1]),(g[1],g[0]))]
    f0,f1=cache[i]
    A=cv2.remap(keep[i],gx-a*f0[...,0],gy-a*f0[...,1],1,borderMode=1)
    B=cv2.remap(keep[i+1],gx-(1-a)*f1[...,0],gy-(1-a)*f1[...,1],1,borderMode=1)
    return cv2.addWeighted(A,1-a,B,a,0)
def crop(f,x,y,w):
    s=1.8*w/1080; M=np.float32([[s,0,x*1.8],[0,s,y*1.8]])
    o=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=1)
    z=1/s
    if z>1.1: o=cv2.addWeighted(o,1+.45*min(z-1,.8),cv2.GaussianBlur(o,(0,0),2.2),-.45*min(z-1,.8),0)
    return o
if ix>=0:
    a,b,s,e,k=EDL[0]
    for i in range(F(a),F(b)):
        u=(i-F(a))/max(1,F(b)-F(a)-1); c=[k[0][j]*(1-u)+k[1][j]*u for j in (1,2,3)]
        cv2.imwrite(f'{out}_f/{i}.jpg',crop(at((s+(e-s)*u)*FPS),*c),[1,98])
    os._exit(0)
p=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -i {src} -map 0:v -map 1:a? -c:v libx264 -preset fast -crf 14 -pix_fmt yuv420p -c:a copy {out}".split(),stdin=subprocess.PIPE)
cap=cv2.VideoCapture(src); i=0
R=[(F(q[0]),F(q[1])) for q in EDL]
while cap.grab():
    f=cv2.imread(f'{out}_f/{i}.jpg') if any(a<=i<b for a,b in R) else cap.retrieve()[1]
    p.stdin.write(f.tobytes()); i+=1
p.stdin.close(); p.wait(); print(i)
