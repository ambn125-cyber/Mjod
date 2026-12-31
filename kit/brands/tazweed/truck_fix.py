import cv2,numpy as np
im=cv2.imread('truck.png',-1).astype(np.float32); a=im[...,3:]/255; im[...,:3]*=a
rear=(165,464); front=(497,552)
def M(k):
    p=k/1000.
    H=np.array([[1+450*p,0,-450*450*p],[290*p,1,-290*450*p],[p,0,1-450*p]],float)
    # y'=(290+(y-290)*w) , x'=450+(x-450)*w , w=1/(1+p(x-450))
    H=np.array([[1+450*p,0,450*(1-450*p)-450],[290*p,1,290*(1-450*p)-290],[p,0,1-450*p]],float)
    f=lambda q:(lambda v:v[:2]/v[2])(H@np.array([*q,1.]))
    r,fr=f(rear),f(front); s=(fr[1]-r[1])/(fr[0]-r[0])
    return np.array([[1,0,0],[-s,1,0],[0,0,1.]])@H,s
out=[]
for k in (.8,.88):
    H,s=M(k) if k else (np.eye(3),0)
    h,w=im.shape[:2]; c=cv2.perspectiveTransform(np.float32([[[0,0],[w,0],[0,h],[w,h]]]),H)[0]
    mn=c.min(0)-10; mx=c.max(0)+10; S=1.
    T=np.array([[S,0,-mn[0]*S],[0,S,-mn[1]*S],[0,0,1]])
    o=cv2.warpPerspective(im,T@H,tuple(int(v*S) for v in (mx-mn)),flags=cv2.INTER_CUBIC).clip(0,255)
    al=o[...,3:]/255; ys,xs=np.where(al[...,0]>.05); o=o[ys.min():ys.max()+1,xs.min():xs.max()+1]; al=o[...,3:]/255
    st=o.copy(); st[...,:3]=np.where(al>0,o[...,:3]/np.maximum(al,1e-3),0).clip(0,255); cv2.imwrite(f'truck_{int(k*100)}.png',st)
    bg=np.full((620,1000,3),(165,178,186),np.float32); z=min(960/o.shape[1],560/o.shape[0]); q=cv2.resize(o,None,fx=z,fy=z,interpolation=cv2.INTER_AREA)
    y=590-q.shape[0]; bg[y:y+q.shape[0],20:20+q.shape[1]]=bg[y:y+q.shape[0],20:20+q.shape[1]]*(1-q[...,3:]/255)+q[...,:3]; bg[590:598]=255; print(k,round(s,3),o.shape)
    out.append(bg)

import cv2,numpy as np
K=2; G=24
o=cv2.imread('truck_88.png',-1); o=cv2.resize(o,None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC).astype(np.float32)
o[...,:3]*=o[...,3:]/255                                   # premultiplied
H,W=o.shape[:2]; g=G*K; Y,X=np.mgrid[0:H,0:W].astype(np.float32)/K
def poly(p,b=1.5):
    m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.int32(np.array(p)*K)],255,cv2.LINE_AA); return cv2.GaussianBlur(m,(0,0),b).astype(np.float32)/255
cab=poly([(778,-9),(775,44),(766,54),(759,76),(754,92),(750,140),(746,220),(744,292),(731,318),(722,345),(700,362),(690,362),(690,530),(1100,530),(1100,-9)])
box=poly([(698,232),(746,230),(746,300),(732,330),(698,330)],1); front=np.maximum(cab,box)
front=np.maximum(front,poly([(690,328),(745,328),(745,370),(690,370)],1))
# ---- tank with its own round front end
t=o.copy()
src=np.clip(2*690-X,560,690); t2=cv2.remap(o,np.float32(src*K),np.float32(np.clip(Y,0,H/K-1)*K),cv2.INTER_LINEAR)
t2[...,:]=np.where((X>690)[...,None],t2,o)
top=lambda x:31+0*x
cy,ry,cx,rx=178.,147.,688.,50.
e=((X-cx)/rx)**2+((Y-cy)/ry)**2
inside=np.where(X<cx,1.,np.clip((1-e)*26,0,1))
# solid colour inside the end where the mirrored source is outside the tank
al=t2[...,3:]/255; col=np.where(al>.6,t2[...,:3]/np.maximum(al,1e-3),np.nan)
fill=np.nan_to_num(col,nan=0); w=(al>.6).astype(np.float32)
fb=cv2.GaussianBlur(fill*w,(0,0),12)/np.maximum(cv2.GaussianBlur(w,(0,0),12),1e-3)[...,None]; col=np.where(al>.6,fill,fb)
d=np.clip((X-cx+14)/(rx+14),0,1); sh=1-.34*d**1.7-.10*np.clip((Y-cy)/ry,0,1)*d
ring=np.exp(-((X-(cx-6+0.0*Y)-(-10*(((Y-cy)/ry)**2)))/2.2)**2)*.16*(np.abs(Y-cy)<ry)
rgb=col*(np.where(X>cx-14,sh,1)-ring)[...,None]
keep=(X<cx)|(np.abs(Y-cy)<ry); am=np.where(X<cx,o[...,3]/255,inside*keep)
tank=np.dstack([rgb*am[...,None],am*255]); tank*= (np.clip((332-Y)*2,0,1)*(X>640)+(X<=640))[...,None]
rear=np.zeros((H,W+g,4),np.float32); rear[:,:W]=tank
# ---- chassis under the gap: stretch the frame between tank and cab
ch=np.zeros_like(rear); a,b=632*K,692*K; seg=o[322*K:,a:b]; ch[322*K:,a:b+g]=cv2.resize(seg,(b-a+g,seg.shape[0]),interpolation=cv2.INTER_LINEAR)
rear*=1-np.pad((X>640)&(Y>332),((0,0),(0,g))).astype(np.float32)[...,None]
f=np.zeros_like(rear); fm=front[...,None]*o
# darker back edge of the cab
edge=np.clip(cv2.GaussianBlur(cab,(0,0),5*K),0,1); dk=1-.38*np.clip((0.86-edge)/.36,0,1)*(Y<292); fm[...,:3]*=np.where((cab>.02)&(box<.5),dk,1)[...,None]
f[:,g:]=fm
out=np.zeros_like(rear)
for l in (ch,rear,f): out=l+out*(1-l[...,3:]/255)
out=cv2.resize(out,None,fx=1/K,fy=1/K,interpolation=cv2.INTER_AREA).clip(0,255); al=out[...,3:]/255
st=out.copy(); st[...,:3]=np.where(al>0,out[...,:3]/np.maximum(al,1e-3),0).clip(0,255); cv2.imwrite('truck_gap.png',st.astype(np.uint8)); print(st.shape)
v=np.full(out.shape[:2]+(3,),(165,178,186),np.float32)*(1-al)+out[...,:3]; cv2.imwrite('gap_v.png',v)
