# hand-marked cut of Tazweed's real tanker (truck_src.png) + rebuilt wheel bottoms (an ad line covered them)
# python3 -I truck_cut.py truck_src.png truck.png [preview.png]
import sys,cv2,numpy as np
from scipy.interpolate import splprep,splev
o=cv2.imread(sys.argv[1]).astype(np.float32); H,W=o.shape[:2]; Y,X=np.mgrid[0:H,0:W].astype(np.float32); K=8
def poly(p):
    m=np.zeros((H*K//2,W*K//2),np.uint8); cv2.fillPoly(m,[np.int32(np.array(p,float)*K/2)],255); return cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255
def sm(p,n=90): t,_=splprep(np.array(p,float).T,s=2); return list(zip(*splev(np.linspace(0,1,n),t)))
# --- wheels: lower part = the same wheel turned half a circle
WH=[(133,276,46),(582.7,274,45),(727,274,45)]; M=np.zeros((H,W),np.float32)
for cx,cy,r in WH:
    R=np.hypot(X-cx,Y-cy); f=cv2.remap(o,2*cx-X,2*cy-Y,cv2.INTER_CUBIC); f=np.where((R>31)[...,None],np.minimum(f,np.float32([25,20,20])),f)
    k=np.clip((Y-287)/6,0,1)*(np.abs(X-cx)<r+14)*(R<r+4); o=o*(1-k[...,None])+f*k[...,None]
    M=np.maximum(M,np.clip((r-R)+.5,0,1)*(Y>250))
cab=poly([(24,287),(24.5,214),(25.5,180),(29,169),(34,160),(40,149),(47,134),(54,112),(58,95),(49,92),(55,84),(64,77),(76,73),(82,70),(100,68.5),(127,66),(128.5,51),(134,48.5),(140,49),(142.5,64),(162,62),(163,55),(171,55),(174,60),(186,62),(194,67),(199,77),(205,79),(214,89),(217,100),(217,150),(222,170),(222,215),(225,294),(213,297),(200,297),(185,285),(45,285),(45,287)])
tank=poly(sm([(300,213),(284,208),(270,196),(259,178),(251,155),(247.5,130),(247,108),(248.5,88),(252.5,71),(258.5,55),(267.5,41),(279.5,31),(292,26),(308,24.5)])+[(352,24),(353,17),(360,17),(361,23),(515,21.5),(783,20)]+sm([(783,20),(798,23),(811,30),(822.5,40),(832,55),(838,73),(841,92),(841.5,112),(838,138),(830,165),(820,190),(806,205),(790,213)]))
bea=np.maximum(poly([(830,38),(845,37.5),(845.5,62),(834,63)]),poly([(840,104),(860,104.5),(872,109),(872,114),(858,114.5),(840,120)]))
box=poly([(840,139),(981,139),(983.5,224.5),(826,225),(815,215),(806,204),(822,186),(833,160)])
ch=poly([(200,170),(222,152.5),(250.5,152.5),(252,165),(262,200),(290,212),(515,212),(800,205),(830,222),(979,224),(979,240),(985,242),(985,252),(979,254),(975,276),(1004,277.5),(1004,285),(976,284),(973,287.5),(821,287.5),(821,277),(797,272),(795,297),(782,297),(770,290),(682,288),(626,288),(540,290),(513,282),(421,280.5),(421,289),(354,289),(350,281),(293,280.5),(285,290),(225,293)])
a=np.max([cab,tank,bea,box,ch,M],0); a[Y>(321)]=0
txt=(Y>292)&(M<.02); a=np.where(txt&(Y>297),0,a)
# street seen through the frame -> dark frame
hsv=cv2.cvtColor(o.clip(0,255).astype(np.uint8),cv2.COLOR_BGR2HSV); g=((hsv[...,0]>22)&(hsv[...,0]<80)&(hsv[...,1]>60)&(X>215)&(X<300)&(Y>150)&(Y<222)&(tank<.5))|((X>796)&(X<828)&(Y>206)&(Y<277)&(tank<.5)&(box<.5)&~((X>819)&(Y>238)))|((X>213)&(X<300)&(Y>279)&(M<.5))
g=cv2.GaussianBlur(cv2.dilate(g.astype(np.uint8),np.ones((3,3))).astype(np.float32),(0,0),1)[...,None]; o=o*(1-g)+np.minimum(o*.35,np.float32([34,28,26]))*g
a=cv2.GaussianBlur(a,(0,0),.7); a=np.clip((a-.35)/.6,0,1)                          # pull the edge in: no street fringe
low=np.clip((Y-205)/40,0,1)[...,None]*(tank<.5)[...,None]; o=o*(1-low)+255*(np.clip(o,0,255)/255)**.82*low
o=np.where((Y>200)[...,None]&(np.ptp(o,2)[...,None]<60)&(tank<.5)[...,None],o*.55+o.mean(2,keepdims=True)*.45,o)   # blue cast of the night gradient
r=np.dstack([o,a*255]).clip(0,255); ys,xs=np.where(a>.05); r=r[ys.min():ys.max()+1,xs.min():xs.max()+1]; cv2.imwrite(sys.argv[2],r.astype(np.uint8)); print(r.shape)
if len(sys.argv)>3: al=r[...,3:]/255; cv2.imwrite(sys.argv[3],cv2.resize(np.float32([165,178,186])*(1-al)+r[...,:3]*al,None,fx=1.6,fy=1.6,interpolation=cv2.INTER_CUBIC))
