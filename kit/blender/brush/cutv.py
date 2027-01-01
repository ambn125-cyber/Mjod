import numpy as np,soundfile as sf,json
x,sr=sf.read('vc.wav'); S=[(.86,3.46,0),(3.82,7.26,.22),(8.65,10.56,.28),(11.85,15.74,.28),(17.20,19.61,.35),(20.74,24.26,.30),(25.62,27.77,.32),(28.32,30.68,.28),(32.01,34.97,.35)]
out=[np.zeros(int(.04*sr))]; t=.04; T=[]
for a,b,g in S:
    out.append(np.zeros(int(g*sr))); t=sum(map(len,out))/sr
    s=x[int((a-.05)*sr):int((b+.09)*sr)].copy(); n=int(.02*sr); m=int(.05*sr); s[:n]*=np.linspace(0,1,n); s[-m:]*=np.linspace(1,0,m); out.append(s); T.append((round(t,2),round(t+len(s)/sr,2)))
v=np.concatenate(out+[np.zeros(int(2.5*sr))]); sf.write('v.wav',v,sr); print(T,len(v)/sr)
