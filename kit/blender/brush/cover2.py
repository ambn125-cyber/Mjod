exec(open('comp2.py').read().split("if __name__")[0].replace("len(sys.argv)>2","False"))
fr=BB+(255-BB)*bokeh(2.)
me_=np.asarray(Image.open('cv/me.png').convert('RGBA'),np.float32).copy(); a=me_[...,3:4]/255; me_=np.dstack([me_[...,:3]*a,a]).astype(np.float32)
z=1.42; M=np.float32([[z,0,0],[0,z,650-565*z]]); me_=cv2.warpAffine(me_,M,(W,H),flags=cv2.INTER_CUBIC).clip(0,255)
al=np.clip(me_[...,3],0,1); al[:,:]=al; w=cv2.dilate((al*255).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(23,23))); w=cv2.GaussianBlur(w,(0,0),1.5).astype(np.float32)[...,None]/255
g=cv2.GaussianBlur(w[...,0],(0,0),38)[...,None]; fr=fr*(1-.35*g)
fr=fr*(1-w)+255*w; fr=fr*(1-al[...,None])+me_[...,:3]
# 3D brush + tooth in front, low
b=cv2.cvtColor(cv2.imread('b3/fr/press1/0029.png',-1),cv2.COLOR_BGRA2RGBA); b=cv2.resize(b,(W,H),interpolation=cv2.INTER_LANCZOS4).astype(np.float32); ba=b[...,3:4]/255; r0=b[...,:3]; m=np.clip((r0[...,0]-np.maximum(r0[...,1],r0[...,2])-70)/70,0,1)*ba[...,0]; m[:int(H*.35)]=0
b[...,:3]=r0*(1-m[...,None]*.8)+np.array((255,34,40))*m[...,None]*.8
b=np.dstack([b[...,:3]*ba,ba]).astype(np.float32); s=.56; Mb=cv2.getRotationMatrix2D((540,960),-10,s); Mb[0,2]+=20; Mb[1,2]+=650
b[:,:]=b; b=cv2.warpAffine(b,Mb,(W,H),flags=cv2.INTER_CUBIC); m=cv2.warpAffine(m,Mb,(W,H)); ba=np.clip(b[...,3],0,1)
o=cv2.GaussianBlur(cv2.dilate((ba*255).astype(np.uint8),np.ones((15,15),np.uint8)),(0,0),1.5).astype(np.float32)[...,None]/255
fr=fr*(1-o)+255*o; fr=fr*(1-ba[...,None])+np.clip(b[...,:3],0,255)
gl=np.clip(cv2.GaussianBlur(m,(0,0),26)*2.2+cv2.GaussianBlur(m,(0,0),70)*2.4,0,1)[...,None]; fr=255-(255-fr)*(1-gl*np.array((1,.1,.12)))
put(fr,capimg('فرشة',130,0),540,352); put(fr,capimg('تنبهك!',190,1),540,518)
cv2.imwrite('new/cover.png',fr.clip(0,255).astype(np.uint8)[...,::-1]); cv2.imwrite('pv/cover.png',cv2.resize(fr.clip(0,255).astype(np.uint8)[...,::-1],(540,960),interpolation=cv2.INTER_AREA))
