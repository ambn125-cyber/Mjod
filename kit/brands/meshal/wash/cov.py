import sys; sys.argv=['x']; exec(open('comp.py').read().split("if __name__=='__main__'")[0])
im=plate(cv2.cvtColor(cv2.imread('photo.png'),cv2.COLOR_BGR2RGB).astype(np.float32),'photo',0); z=1.28; M=np.float32([[z,0,540-575*z],[0,z,1120-1190*z]]); im=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC)
PL['cov']=[(None,trap(545,1215,1650,1020,800),Tex([('غسّل سيارتك من',.0,.0,1.0,.38,.0,.1),(SMALL,.44,.44,1.0,1.0,.1,.2),('ريال',.0,.52,.38,.98,.2,.3)],1000,61),'g',(900,2020),1140,(0,9))]
f=wash(im.copy(),'cov',0,5.,None); f=np.clip(f,0,255).astype(np.uint8); cv2.imwrite('out/cover.png',cv2.cvtColor(f,cv2.COLOR_RGB2BGR))
g=cv2.cvtColor(f,cv2.COLOR_RGB2BGR); a=cv2.resize(g,(540,960)); b=np.zeros((960,540,3),np.uint8); b[120:840]=a[120:840]; cv2.imwrite('out/cv.jpg',np.hstack([a,b]))
