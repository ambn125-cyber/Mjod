import cv2,json,numpy as np,os
P=600
def fit(D,S,Y0):
    a,b=S["f"];X=[];C=[]
    ln=np.array(S["line"],float);xs=np.arange(1080);L=np.interp(xs,ln[:,0],ln[:,1])
    for i in range(a,b,max(1,(b-a)//5)):
        g=cv2.GaussianBlur(cv2.imread(f"{D}/b{i:04d}.jpg"),(0,0),3).astype(np.float32);m=np.zeros((1920,1080),np.uint8);k=cv2.imread(f"{D}/m{i:04d}.png",0)
        if k is not None: m[Y0:Y0+k.shape[0]]=k
        m=cv2.dilate(m,np.ones((61,61),np.uint8));yy,xx=np.mgrid[0:1920:8,0:1080:8];ok=(yy<L[xx]-45)&(m[yy,xx]<20)
        px=g[yy,xx];B,G,R=px[...,0],px[...,1],px[...,2];gr=np.abs(cv2.Laplacian(cv2.GaussianBlur(g[...,1],(0,0),4),cv2.CV_32F,ksize=5))[yy,xx]
        ok&=(R>95)&(R<205)&(np.abs(R-G)<16)&(G-B>6)&(G-B<26)&(gr<40)
        X.append(np.c_[xx[ok],yy[ok]]);C.append(px[ok])
    X=np.concatenate(X).astype(float);C=np.concatenate(C);f=lambda x,y:np.c_[np.ones(len(x)),x,y,x*x]
    u=f(X[:,0]/1080,X[:,1]/1920);keep=np.ones(len(X),bool)
    for _ in range(8):
        w=np.linalg.lstsq(u[keep],C[keep],rcond=None)[0];r=np.abs(C-u@w).max(1);keep=r<max(6,np.percentile(r[keep],80))
    H,W=[(1920+P)//8+1,1080//8];yy,xx=np.mgrid[0:H,0:W];y=np.clip((yy*8-P),X[keep][:,1].min(),X[keep][:,1].max());z=(f((xx.ravel()*8)/1080,y.ravel()/1920)@w).reshape(H,W,3)
    z=cv2.resize(np.clip(z,60,225).astype(np.float32),(1080,1920+P),interpolation=cv2.INTER_CUBIC);n=np.random.default_rng(1).normal(0,1.6,z.shape[:2])[...,None]
    return np.clip(z+n,0,255).astype(np.uint8),keep.sum(),len(keep)
if __name__=="__main__":
    T=[]
    for n in"AMC":
        if not os.path.exists(f"w{n}.json"): continue
        j=json.load(open(f"w{n}.json"))
        for S in j["shots"]:
            if not os.path.exists(f"pf{n}/m{(S['f'][0]+S['f'][1])//2:04d}.png"): continue
            z,k,t=fit(f"pf{n}",S,j["box"][0]);cv2.imwrite(f"run/w_{S['n']}.jpg",z,[1,95]);b=cv2.imread(f"pf{n}/b{(S['f'][0]+S['f'][1])//2:04d}.jpg");T.append(cv2.resize(np.hstack([b,z[P:]]),(432,384)));print(S["n"],k,t,flush=True)
    while len(T)%5: T.append(T[0]*0)
    cv2.imwrite("plates.jpg",np.vstack([np.hstack(T[k:k+5]) for k in range(0,len(T),5)]))
