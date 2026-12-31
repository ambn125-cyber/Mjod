import cv2,sys,numpy as np
k=int(sys.argv[1]);cv2.setNumThreads(1);D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);yy,xx=np.mgrid[0:1920,0:1080].astype(np.float32)
for m in range(1,74):
    if m%4!=k:continue
    r=26+12.99*(1-np.exp(-m/13));j=int(r);f=r-j;A=cv2.imread(f"x/p{j:04d}.webp",-1);B=cv2.imread(f"x/p{j+1:04d}.webp",-1);a=cv2.imread(f"x/b{j:04d}.jpg");b=cv2.imread(f"x/b{j+1:04d}.jpg")
    g=[cv2.resize(cv2.cvtColor(q,6),(540,960)) for q in(a,b)];fl=lambda p,q:cv2.GaussianBlur(cv2.resize(D.calc(p,q,None),(1080,1920))*2,(0,0),4)
    u,v=fl(*g),fl(*g[::-1]);w=lambda im,F,s:cv2.remap(im,(xx-F[...,0]*s).astype(np.float32),(yy-F[...,1]*s).astype(np.float32),1,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    mix=lambda p,q:np.clip(w(p,u,f)*(1-f)+w(q,v,1-f)*f+.5,0,255).astype(np.uint8)
    n=651+26+m;cv2.imwrite(f"y/b{n:04d}.jpg",mix(a,b),[1,95]);cv2.imwrite(f"y/p{n:04d}.webp",mix(A,B),[64,95])
