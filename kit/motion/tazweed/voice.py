import json,subprocess,wave,numpy as np
X=[]
for n in[x for x in("A","M","C") if __import__("os").path.exists(x+".mov")]:
    subprocess.run(["ffmpeg","-v","error","-y","-i",n+".mov","-ac","1","-ar","48000",n+"48.wav"]);w=wave.open(n+"48.wav");a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)/32768
    J=json.load(open(n+".json"));g=np.zeros(len(a));
    for c,s,e in J:
        s,e=int(s*48000),min(len(a),int(e*48000));y=a[s:e];r=np.array([np.sqrt((y[i:i+2400]**2).mean()) for i in range(0,max(1,len(y)-2400),2400)]);v=np.sqrt((np.sort(r)[len(r)//3:]**2).mean());k=.13/v
        print(c,round(20*np.log10(k),1),"floor",round(20*np.log10(np.sort(r)[0]*k+1e-6)));y2=y*np.clip(k,.6,2);f=min(480,len(y2)//4);g[s:e]=y2
    X.append(g[:int(J[-1][2]*48000)])
x=np.clip(np.concatenate(X),-1,1);w=wave.open("voice.wav","wb");w.setparams((1,2,48000,0,"NONE",""));w.writeframes((x*32767).astype(np.int16).tobytes());print(len(x)/48000)
