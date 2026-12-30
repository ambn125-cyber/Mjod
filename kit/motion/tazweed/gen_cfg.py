import json,os,subprocess
W="/home/user/Mjod/work_tz/";A=json.load(open(W+"A.json"));C=json.load(open(W+"C.json"));MD=0.0
OA=A[-1][2];OC=OA+MD
HEAD={"1955":(384,567),"1958":(535,671),"1959":(425,607),"1960":(538,629),"1961":(462,620),"1962":(411,596),"1963":(427,600),"1964":(489,580),"1965":(353,584),"1982":(815,555),"1983":(756,542),"1985":(745,567),"1988":(767,633),"1989":(750,527),"1990":(835,589),"1993":(695,627),"1997":(855,547)}
CUT=json.load(open(W+'cuts.json'))   # true first frame of every take in pfA / pfC (found by frame difference)
seg=[]
for L,o,d in((A,0,"pfA"),(C,OC,"pfC")):
    for i,(c,a,b) in enumerate(L):
        y,x=HEAD[c];s=1.1 if d=="pfA" else 1.06;dx=max(-1080*(s-1),min(0,540-x*s));dy=max(1920-1920*s,815-y*s)
        seg.append(dict(c=c,t0=round(a+o,3),t1=round(b+o,3),dir=f"file://{W}{d}/",f0=CUT[d[2]][i],f1=CUT[d[2]][i+1],s=s,dx=round(dx),dy=round(dy)))
c=lambda x:round(OC+x,3)
T=dict(cold=1.95,coldEnd=2.75,open=4.42,trips=5.85,swap=7.3,year=8.15,once=9.6,gauge=10.45,note=12.95,app=14.85,tap=15.75,come=16.3,fill=17.0,
 site=c(1.05),land=c(3.25),code=c(3.9),std=c(4.5),build=c(5.75),sixty=c(7.55),kingdom=c(8.45),slots=c(10.2),supply=c(11.15),install=c(11.65),fill2=c(12.62),net=c(13.15),off=c(15.2),nine=c(16.22),every=c(17.0),end=c(18.5),num=c(18.95),say=c(21.4))
T["PL"]=f"file://{W}run/"
T["OPEN"]=[[T["open"],c(-.15)],[c(.75),999]]
T["ST"]=[["tank",T["open"],0],["trips",T["trips"]-.1,0],["year",T["year"]-.05,0],["level",T["gauge"]-.05,0],["site",c(.7),1],["code",T["code"]-.1,0],["map",c(6.85),0],["all",c(10.15),0],["net",T["net"]-.05,0],["offer",T["off"]-.05,0],["end",T["end"]-.05,0]]
CC=[[.05,1.5,"كم مرة <b>خلص عليك الغاز</b>"],[1.5,2.05,"وأنت <b>تطبخ</b>"],[2.05,2.95,"أو في <b>عز البرد؟</b>"],[3.1,4.4,"خليني أعلمكم عن"],[4.45,5.8,"<b>خزان الغاز</b> من تزويد"],[5.9,8.2,"يريحك من <b>تبديل الأسطوانات</b>"],[8.3,10.4,"كثير من البيوت <b>مرة بالسنة</b>"],[10.55,12.75,"مؤشر يوريك <b>كم باقي</b>"],[12.9,14.85,"<b>إشعار</b> قبل ما يخلص"],[14.95,16.35,"اطلب من <b>التطبيق</b>"],[16.4,17.35,"ويجونك <b>لين البيت</b>"]]
CC+=[[c(a),c(b),s] for a,b,s in[(.05,1.1,"وش اللي <b>يطمنك؟</b>"),(1.2,3.0,"اختيار <b>موقع الخزان</b>"),(3.05,3.95,"لين <b>يركبونه لك</b>"),(4.0,5.7,"<b>معايير السلامة</b> المعتمدة"),(5.75,6.85,"<b>كود البناء</b> السعودي"),(6.95,8.4,"خدمتهم أكثر من <b>60 سنة</b>"),(8.5,10.0,"<b>كل مناطق</b> المملكة"),(10.1,11.1,"يتكفلون <b>بكل شيء</b>"),(11.15,13.15,"توريد وتركيب <b>وتعبئة</b>"),(13.25,15.2,"وحتى <b>تمديد شبكة الغاز</b>"),(15.3,17.7,"على <b>جميع الخزانات</b>"),(17.75,18.55,"<b>لفترة محدودة</b>"),(18.65,20.4,"اطلب من <b>متجر تزويد</b>"),(20.45,22.5,"أو كلمهم على <b>الرقم</b>")]]
HK=[dict(dir=f"file://{W}hk/c",t0=0,t1=1.0,f0=0,n=52),dict(dir=f"file://{W}hk/o",t0=1.0,t1=2.0,f0=6,n=61,v=1.5)]
if os.environ.get("MT"):   # try the middle stations before his takes arrive
    b=100;T.update(cook=b+.5,heat=b+1.6,cyl=b+3.1,suck=b+4.6,pay=b+6.2,y30=b+7.6,y40=b+8.4,valve=b+10,leak=b+11,above=b+12.6,under=b+13.6,vert=b+14.6,horiz=b+15.2,come2=b+16.2,check=b+17,spot=b+17.8);T["ST"]+=[[n,b+d,0] for n,d in(("home",0),("eq18",3),("years",6),("valve",9.5),("kinds",12.3),("team",16))]
if __name__=="__main__":
    os.makedirs(W+"run",exist_ok=True);open(W+"run/cfg.js","w").write("".join(f"window.{k}={json.dumps(v,ensure_ascii=False)};" for k,v in dict(TT=T,CC=CC,SEG=seg,HK=HK).items()))
    print(round(seg[-1]["t1"],2))
