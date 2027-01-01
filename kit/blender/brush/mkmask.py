
import os,cv2,numpy as np,sys
os.environ["OMP_NUM_THREADS"]="2"; sys.argv=["x"]
exec(open("comp.py").read().split("if __name__")[0])
from rembg import new_session,remove
se=new_session("u2net_human_seg"); F=load(SH[7]); os.makedirs("mk",exist_ok=True); prev=None
k,K_=int(os.environ["k"]),2; P=[]
for i in range(len(F)):
    if i%2!=k: continue
    sm=cv2.resize(F[i],(540,960),interpolation=cv2.INTER_AREA); m=remove(Image.fromarray(sm),session=se,only_mask=True); m=np.asarray(m,np.uint8)
    cv2.imwrite(f"mk/{i+1:04d}.png",cv2.resize(m,(1080,1920),interpolation=cv2.INTER_CUBIC))
