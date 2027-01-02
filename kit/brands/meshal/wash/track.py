"""plane tracking: H[t] maps reference-frame px -> frame t px.  python3 -I track.py name clip ref a b x0,y0,x1,y1 (region in ref)"""
import sys,cv2,numpy as np,os
nm,clip,ref,a,b=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:6]); X0,Y0,X1,Y1=map(int,sys.argv[6].split(','))
c=cv2.VideoCapture(f's/{clip}.mp4'); F=[]
while 1:
    ok,f=c.read()
    if not ok: break
    F.append(cv2.createCLAHE(3,(8,8)).apply(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)))
b=min(b,len(F)-1)
def pm(t):
    p=f'm/{clip}/{t:04d}.png'; return cv2.dilate(cv2.imread(p,0),np.ones((31,31))) if os.path.exists(p) else np.zeros((1920,1080),np.uint8)
R=np.zeros((1920,1080),np.uint8); R[Y0:Y1,X0:X1]=255; R[pm(ref)>40]=0
P=cv2.goodFeaturesToTrack(F[ref],1400,.004,9,mask=R); print(nm,'features',len(P))
LK=dict(winSize=(31,31),maxLevel=4,criteria=(3,40,.01)); out={ref:np.eye(3)}; q={}
for rng in(range(ref+1,b+1),range(ref-1,a-1,-1)):
    H=np.eye(3); V=np.eye(3); prev=ref
    for t in rng:
        # step prediction: previous frame -> this one
        pp=cv2.perspectiveTransform(P,H); n,s,_=cv2.calcOpticalFlowPyrLK(F[prev],F[t],pp.astype(np.float32),None,**LK); mk=pm(t)
        g=(s[:,0]==1)&(n[:,0,0]>5)&(n[:,0,0]<1075)&(n[:,0,1]>5)&(n[:,0,1]<1915); g&=np.array([mk[int(np.clip(y,0,1919)),int(np.clip(x,0,1079))]<40 for x,y in n[:,0]])
        if g.sum()<12: print(nm,'lost at',t,g.sum()); break
        H1,_=cv2.findHomography(P[g],n[g],cv2.RANSAC,3)
        if H1 is None: break
        # refine directly against the reference picture
        W=cv2.warpPerspective(F[ref],H1,(1080,1920)); pp=cv2.perspectiveTransform(P,H1).astype(np.float32); ins=(pp[:,0,0]>20)&(pp[:,0,0]<1060)&(pp[:,0,1]>20)&(pp[:,0,1]<1900)&g
        k=0
        if ins.sum()>20:
            n,s,_=cv2.calcOpticalFlowPyrLK(W,F[t],pp[ins],None,winSize=(25,25),maxLevel=2); d=np.linalg.norm(n[:,0]-pp[ins][:,0],axis=1); g2=(s[:,0]==1)&(d<14)
            if g2.sum()>20:
                H2,i2=cv2.findHomography(P[ins][g2],n[g2],cv2.RANSAC,2.5)
                if H2 is not None and i2.sum()>.35*len(i2): H1=H2; k=int(i2.sum())
        H=H1; out[t]=H; prev=t; q[t]=k
T=sorted(out); np.savez(f'h/{nm}.npz',t=T,H=np.array([out[t]/out[t][2,2] for t in T])); print(nm,T[0],T[-1],'refined',sum(v>0 for v in q.values()),'/',len(q),'min inl',min([v for v in q.values()] or [0]))
