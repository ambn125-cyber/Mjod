import subprocess,sys,json
P={"M":[("1968",.2,3.83),("1972",.44,4.93),("1973",.72,5.45),("1974",.2,4.32),("1978",0,5.4)]}
for n,L in P.items():
    f="";t=0;m=[]
    for i,(c,a,b) in enumerate(L):
        a=round(a*30)/30;b=round(b*30)/30;d=b-a
        f+=f"[{i}:v]trim={a:.4f}:{b:.4f},setpts=PTS-STARTPTS[v{i}];[{i}:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={d-.015:.4f}:d=0.015[a{i}];";m.append((c,round(t,3),round(t+d,3)));t+=d
    f+="".join(f"[v{i}][a{i}]" for i in range(len(L)))+f"concat=n={len(L)}:v=1:a=1[v][a]"
    subprocess.run(["ffmpeg","-v","error","-y"]+sum([["-i",f"raw/v/{c}.mov"] for c,_,_ in L],[])+["-filter_complex",f,"-map","[v]","-map","[a]","-c:v","libx264","-preset","veryfast","-crf","14","-c:a","pcm_s16le",f"{n}.mov"],check=True)
    json.dump(m,open(f"{n}.json","w"));print(n,round(t,2),m)
    subprocess.run(["ffmpeg","-v","error","-y","-i",f"{n}.mov","-ac","1","-ar","16000",f"{n}.wav"])
