import sys,cv2,numpy as np,onnxruntime as ort
o=ort.SessionOptions(); o.intra_op_num_threads=1; S=ort.InferenceSession('/root/.rembg/models/u2net_human_seg/u2net_human_seg.onnx',o,providers=['CPUExecutionProvider']); N=S.get_inputs()[0].name
def seg(c):
    x=cv2.resize(c,(320,320),interpolation=cv2.INTER_AREA)[...,::-1].astype(np.float32)/255; x=(x/x.max()-[.485,.456,.406])/[.229,.224,.225]
    p=S.run(None,{N:x.transpose(2,0,1)[None].astype(np.float32)})[0][0,0]; p=(p-p.min())/(p.max()-p.min()+1e-6); return cv2.resize(p,(c.shape[1],c.shape[0]),interpolation=cv2.INTER_CUBIC)
# n cx0,cy0,cx1,cy1 half  (centre of the person first -> last frame)
n=sys.argv[1]; x0,y0,x1,y1,h0,h1=map(float,sys.argv[2:8]); k,K=int(sys.argv[8]),int(sys.argv[9])
c=cv2.VideoCapture(f's/{n}.mp4'); T=int(c.get(7)); import os; os.makedirs(f'm/{n}',exist_ok=True)
for i in range(T):
    ok,f=c.read()
    if i%K!=k: continue
    u=i/(T-1); cx,cy,h=x0+(x1-x0)*u,y0+(y1-y0)*u,h0+(h1-h0)*u; a,b=max(0,int(cx-h)),min(1080,int(cx+h)); t,d=max(0,int(cy-h)),min(1920,int(cy+h)); q=f[t:d,a:b]; p=seg(q)
    g=cv2.ximgproc.guidedFilter(q,p.astype(np.float32),6,40) if hasattr(cv2,'ximgproc') else p
    m=np.zeros((1920,1080),np.uint8); m[t:d,a:b]=(np.clip((g-.35)/.35,0,1)*255); cv2.imwrite(f'm/{n}/{i:04d}.png',m)
