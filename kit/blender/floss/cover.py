import os
os.environ.setdefault('OMP_NUM_THREADS','1')
exec(open('comp.py').read().split("if __name__")[0].replace("len(sys.argv)>2","False"))
if not os.path.exists('me.png'):
    from rembg import remove,new_session
    f=subprocess.run(['ffmpeg','-v','error','-ss','2.2','-i','c/2133.mp4','-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    im=Image.fromarray(np.frombuffer(f,np.uint8).reshape(H,W,3)); remove(im,session=new_session('isnet-general-use')).save('me.png')
me=np.asarray(Image.open('me.png').convert('RGBA'),np.float32).copy(); a=me[...,3:4]/255; me=np.dstack([me[...,:3]*a,a]).astype(np.float32)
fr=BB+(255-BB)*bokeh(2.)
z=1.32; M=np.float32([[z,0,W-W*z+10],[0,z,1075-640*z]]); me=cv2.warpAffine(me,M,(W,H),flags=cv2.INTER_CUBIC).clip(0,255); al=np.clip(me[...,3],0,1)
w=cv2.dilate((al*255).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(23,23))); w=cv2.GaussianBlur(w,(0,0),1.5).astype(np.float32)[...,None]/255
g=cv2.GaussianBlur(w[...,0],(0,0),38)[...,None]; fr=fr*(1-.35*g); fr=fr*(1-w)+255*w; fr=fr*(1-al[...,None])+me[...,:3]
P=PR['full']; x,y,sc=205,1370,.66
L=np.zeros((H,W,3),np.float32); put(L,np.dstack([P[...,3]]*4),x,y,sc,1,8); o=cv2.GaussianBlur(cv2.dilate((L[...,0]*255).clip(0,255).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(21,21))),(0,0),1.5).astype(np.float32)[...,None]/255
fr=fr*(1-o)+255*o; put(fr,P,x,y,sc,1,8)
put(fr,capimg('وش يبقى',150,0),540,335); put(fr,capimg('بأسنانك؟!',190,1),540,510)
o=fr.clip(0,255).astype(np.uint8)[...,::-1]; cv2.imwrite('cover.png',o)
p=cv2.resize(o,(540,960),interpolation=cv2.INTER_AREA); q=p[120:840].copy(); cv2.imwrite('pv/cover.png',np.hstack([p,np.vstack([q,np.zeros((240,540,3),np.uint8)])]))
