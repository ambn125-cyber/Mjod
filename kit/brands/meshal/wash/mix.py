"""voice (pauses cut) + light SFX for the ground-wash ad. times come from comp.py, so the jet sounds exactly while it writes. python3 -I mix.py -> out/mix.wav, out/voice.wav, out/sfx.wav"""
import sys,subprocess; sys.argv=['x']; exec(open('comp.py').read().split("if __name__=='__main__'")[0])
SR=48000; N=int(round(DUR*SR)); B='../kit/brands/meshal/wash/sfx/'; KS='../kit/sfx/'
def load(p,af='anull'): return np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-v','error','-i',p,'-vn','-ac','1','-ar','48000','-af',af,'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
db=lambda x:10**(x/20); rms=lambda a:float(np.sqrt((a**2).mean())+1e-9)
# ---- voice: one unbroken line of speech; b-roll shots sit ON his voice
V=[('2272',0),('2274',1),('2279',2),('2281',4),('2283',5),('2284',6),('2285',7),('2291',9),('2291',10),('copy',11)]; SRC={'2279':(0.,2.7),'2285':(.1,2.97)}
v=np.zeros(N,np.float32); _v={}
for c,k in V:
    a,b=SRC.get(c,SEG[k][1:]); 
    if c not in _v: _v[c]=load(f'raw/{c}.mov','highpass=f=80,arnndn=m=../kit/tools/rnnoise_sh.rnnn:mix=0.85,equalizer=f=3500:t=q:w=1:g=2,loudnorm=I=-15:TP=-2:LRA=7,aresample=48000')
    x=_v[c][int(a*SR):int(b*SR)].copy(); f=int(.012*SR); x[:f]*=np.linspace(0,1,f); x[-f:]*=np.linspace(1,0,f); i=int(T0[k]*SR); x=x[:N-i]; v[i:i+len(x)]+=x
# ---- sfx
s=np.zeros((N,2),np.float32); rng=np.random.RandomState(4)
def put(x,t,lv,pan=0.):
    i=int(t*SR); 
    if i<0: x=x[-i:]; i=0
    x=x[:N-i]; s[i:i+len(x),0]+=x*db(lv)*min(1,1-pan); s[i:i+len(x),1]+=x*db(lv)*min(1,1+pan)
n1=load(B+'jet_tap.mp3')[int(.6*SR):int(8*SR)]; n2=np.tile(load(B+'jet_spray.mp3')[int(.15*SR):int(1.75*SR)],5); n3=load(B+'jet_low.mp3','highpass=f=150')[int(2*SR):int(9.4*SR)]; L=min(map(len,(n1,n2,n3))); J=n1[:L]/rms(n1)*.75+n2[:L]/rms(n2)*.45+n3[:L]/rms(n3)*.5; J/=rms(J); J=4*np.tanh(J/4)
runs=[]
for k,(c,a,b) in enumerate(SEG):
    for tr,q,tx,mat,src,ym,(ta,tb) in PL.get(c,[]):
        for r in tx.rows:
            t0,t1=max(r[0]-.04,a,ta),min(r[1]+.03,b,tb)
            if t1-t0>.06: runs.append([T0[k]+t0-a,T0[k]+t1-a])
runs.sort()
for t0,t1 in runs:
    n=int((t1-t0+.10)*SR); o=rng.randint(0,L-n); e=np.ones(n,np.float32); A,R=int(.018*SR),int(.11*SR); e[:A]=np.linspace(0,1,A); e[-R:]*=np.linspace(1,0,R)**1.5; w=1+.18*np.sin(np.arange(n)/SR*34+1); put(J[o:o+n]*e*w,t0,-33)
def hit(p,peak,ln,af='anull',start=0.):
    x=load(p,af)[int(start*SR):int((start+ln)*SR)]; x/=max(1e-6,np.abs(x).max()); f=int(.05*SR); x[-f:]*=np.linspace(1,0,f); return x,peak-start
sp=hit(B+'splash.mp3',.42,.75,start=.2); wh=hit(KS+'es_whoosh.wav',.24,.39); sw=hit('mk/1458.mp3',.65,.75,'highpass=f=250',start=.3) if os.path.exists('mk/1458.mp3') else wh; th=hit(KS+'ov_thud.mp3',.55,.5,start=.42)
for j,kind in TR.items():
    if kind=='water': put(sp[0],T0[j]-sp[1],-21)
    elif kind=='whip': put(wh[0],T0[j]-wh[1],-21)
    elif kind: put(wh[0],T0[j]-wh[1],-23)
off={c:T0[k]-a for k,(c,a,b) in reversed(list(enumerate(SEG)))}
for c,tp in PUNCH: put(th[0],off[c]+tp-th[1],-19)
pp=hit(KS+'es_pop.wav',.03,.27); put(pp[0],T0[9]+1.62,-21); put(wh[0],T0[10]+.80-wh[1],-25)
g=load('raw/2275.mov','highpass=f=300')[int(3.4*SR):int(5.4*SR)]   # his own recording of the hose under the last shot
e=np.ones(min(len(g),N-int(T0[12]*SR)),np.float32); f=int(.5*SR); e[-f:]=np.linspace(1,0,f); put(g[:len(e)]/rms(g)*e,T0[12],-40)
import wave
def lufs(x):
    p=subprocess.run(['ffmpeg','-hide_banner','-f','f32le','-ar','48000','-ac','2','-i','-','-af','ebur128','-f','null','-'],input=x.astype(np.float32).tobytes(),capture_output=True).stderr.decode(); return float([l for l in p.split('\n') if 'I:' in l][-1].split()[1])
v2=np.stack([v,v],1); v2*=db(-14-lufs(v2)); mix=v2+s
def save(n,x): 
    w=wave.open(n,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes()); w.close()
save('out/voice.wav',v2); save('out/sfx.wav',s); save('out/pre.wav',mix)
subprocess.run(['ffmpeg','-v','error','-y','-i','out/pre.wav','-af','alimiter=limit=0.80:level=0','out/mix.wav']); print('DUR',DUR,'runs',[[round(x,2) for x in r] for r in runs]); print('sfx peak %.1f'%(20*np.log10(np.abs(s).max())),'voice peak %.1f'%(20*np.log10(np.abs(v2).max())))
# longest hole in the voice
x=v2[:,0][:len(v2)//480*480].reshape(-1,480); q=20*np.log10(np.sqrt((x**2).mean(1))+1e-6)<-42; h=0
for i,o in enumerate(np.r_[q,False]):
    if o: h+=1
    else:
        if h>18: print('hole %.2f-%.2f'%((i-h)/100,i/100))
        h=0
