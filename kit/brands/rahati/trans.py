"""trans.py f0 f1 : p3/f0.mp4 → p4/f0.mp4, moves on the first / last frames of a shot (spin, zoom-through, small pulse) with real motion blur"""
import subprocess,sys,numpy as np,cv2
cv2.setNumThreads(1); f0,f1=int(sys.argv[1]),int(sys.argv[2]); n=f1-f0; W,H=1080,1920
K={522:"spin",2490:"spin",3615:"spin",1079:"zoom",2257:"zoom",3322:"zoom",96:None,1465:None,2832:None,3730:None,0:None}
hd,tl=K.get(f0,"pulse"),K.get(f1) if f1 in K else None; dr=-1 if 2490 in(f0,f1) else 1
def warp(fr,z,a,k): 
    M=cv2.getRotationMatrix2D((W/2,H/2),a,z); return cv2.warpAffine(fr,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def pos(kind,side,u):                    # u: 1 at the cut → 0 far from it
    e=u**2.4
    if kind=="spin": return 1+.45*e,(1 if side=="A" else -1)*dr*75*e
    if kind=="zoom": return (1+1.1*e if side=="A" else 1-.42*e),0
    return 1+.085*u**2,0
P=subprocess.Popen(["ffmpeg","-v","error","-i",f"p3/{f0}.mp4","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
O=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","30","-i","-","-c:v","libx264","-preset","veryfast","-crf","13","-threads","1","-pix_fmt","yuv420p",f"p4/{f0}.mp4"],stdin=subprocess.PIPE)
NA,NB=7,9
for i in range(n):
    b=P.stdout.read(W*H*3); kind=None
    if hd and i<NB: kind,side,c,L=hd,"B",i+.5,NB
    elif tl and n-i<=NA: kind,side,c,L=tl,"A",n-i-.5,NA
    if kind:
        fr=np.frombuffer(b,np.uint8).reshape(H,W,3); m=1 if kind=="pulse" else 10; acc=np.zeros((H,W,3),np.float32)
        for j in range(m):
            u=1-min(1,max(0,(c+(j/m-.5 if m>1 else 0)*1.0)/L)); acc+=warp(fr,*pos(kind,side,u),0)
        b=(acc/m).astype(np.uint8).tobytes()
    O.stdin.write(b)
O.stdin.close(); O.wait()
