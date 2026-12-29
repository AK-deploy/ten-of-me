# Thirteen ten-second pieces for a small royal band. 120 to the minute, so ten seconds are twenty beats: four rounds of five.
# Every piece ends on the shutter at exactly 10.0 s, most with a phrase said three times (a tihai).
import warnings, json, os, subprocess, sys, numpy as np, concurrent.futures as cf
SR=48000; L='/Library/Application Support/Logic/Sampler Instruments/'; W='09 Orchestral/01 Woodwinds/'; B='09 Orchestral/02 Brass/'
INS=dict(cl=W+'Clarinet Solo Staccato.exs',clL=W+'Clarinet Solo Legato.exs',fl=W+'Flute Solo Staccato.exs',flL=W+'Flute Solo Legato.exs',tu=B+'Tuba Solo Staccato.exs',tuL=B+'Tuba Solo Legato.exs',tp=B+'Trumpets Staccato.exs',tb=B+'Trombones Staccato.exs',tbL=B+'Trombones Legato.exs',hn=B+'French Horns Staccato.exs',hnL=B+'French Horns Legato.exs',gt='08 Guitars/Acoustic Guitar.exs',st='09 Orchestral/09 Strings/String Ensemble.exs',ba='02 Bass/01 Acoustic Bass/Upright Jazz Bass.exs')
rng=np.random.default_rng(10); D=62; MO=[0,2,4,7,9]; HA=[0,2,4,7,11]; MM=[0,1,4,5,7,8,11]
def deg(s,i): return s[i%len(s)]+12*(i//len(s))
class Song:
    def __init__(s,total=12.4): s.p={}; s.dr=np.zeros((int(total*SR),2)); s.total=total
    def n(s,ins,beat,note,ln=.45,v=88,tag=''): # beat is half a second
        s.p.setdefault(ins+tag,[]).append(dict(t=max(0,beat*.5+rng.normal(0,.0045)),n=int(note),v=int(np.clip(v+rng.normal(0,5),20,127)),d=ln*.5)); return s
    def line(s,ins,seq,base=D,v=88,at=0,tag='',leg=.9): 
        for b,x,l in seq: s.n(ins,at+b,base+x,l*leg,v+(6 if b%5 in(0,2) else 0),tag)
        return s
    def hit(s,x,beat,g=1,pan=0,sec=None): 
        i=int((sec if sec is not None else beat*.5)*SR+rng.normal(0,90)); i=max(0,i); e=min(len(s.dr),i+len(x)); s.dr[i:e,0]+=x[:e-i]*g*np.cos((pan+1)*np.pi/4)*1.2; s.dr[i:e,1]+=x[:e-i]*g*np.sin((pan+1)*np.pi/4)*1.2; return s
# ---- drums and metals, made from their own overtones
def T(d): return np.arange(int(d*SR))/SR
def modal(fs,ds,gs,d,att=.0012): t=T(d); y=sum(g*np.exp(-t/q)*np.sin(2*np.pi*f*t+i) for i,(f,q,g) in enumerate(zip(fs,ds,gs))); return y*np.minimum(1,t/att)
def nz(d,lo,hi,dec): n=int(d*SR); X=np.fft.rfft(rng.normal(size=n)); f=np.fft.rfftfreq(n,1/SR); X*=((f>lo)&(f<hi)); y=np.fft.irfft(X,n); return y/np.abs(y).max()*np.exp(-T(d)/dec)
F0=293.66
def dhin(g=1): return g*(modal([F0,F0*2,F0*3,F0*4.02,F0*5],[.34,.26,.16,.09,.06],[.5,.42,.25,.12,.06],.9)+.25*nz(.9,1500,7000,.006))
def nam(g=1): return g*(modal([F0*2,F0*3,F0*4.02,F0*5.05,F0*7],[.12,.13,.08,.05,.03],[.5,.4,.25,.2,.1],.4)+.5*nz(.4,2000,9000,.005))
def thom(g=1,f=82): t=T(.9); fr=f*(1+.45*np.exp(-t/.035)+.05*np.sin(2*np.pi*3*t)*np.exp(-t/.3)); return g*(np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-t/.23)+.12*nz(.9,200,1800,.012))
def ki(g=1): return g*nz(.12,700,4200,.013)
def dhol(g=1): return g*(thom(1,62)*1.3+.6*nz(.9,100,900,.03))
def manj(g=1,d=1.3): return g*.32*modal([2320,3517,4890,5512,7430,9100],[.5,.42,.3,.26,.16,.1],[1,.8,.7,.4,.35,.2],d)
def ghun(g=1): y=np.zeros(int(.22*SR)); 
def ghun(g=1):
    y=np.zeros(int(.26*SR))
    for _ in range(9): i=int(abs(rng.normal(0,.022))*SR); f=rng.uniform(4200,8800); x=modal([f,f*1.51],[.045,.03],[1,.5],.16)*rng.uniform(.3,1); y[i:i+len(x)]+=x[:len(y)-i]
    return g*.16*y
def gong(g=1): return g*.5*modal([98,147.5,211,294,389,512,730],[2.2,1.8,1.4,1,.7,.5,.3],[1,.7,.6,.5,.3,.25,.15],3,.006)
def bell(f,g=1,d=1.8): return g*.3*modal([f,f*2.0,f*2.76,f*5.4],[d*.4,d*.25,d*.14,d*.05],[1,.45,.3,.15],d)
def round5(s,a=0,b=4,g=1,busy=0): # thom - ki dhin - nam: two and three
    for c in range(a,b):
        o=c*5; s.hit(thom(.55*g),o).hit(nam(.3*g),o+1,pan=.15).hit(thom(.42*g),o+2).hit(dhin(.36*g),o+2,pan=.1).hit(nam(.3*g),o+3,pan=.15).hit(dhin(.3*g),o+4,pan=.1); 
        for x in (.5,1.5,2.5,3.5,4.5): s.hit(ki(.12*g),o+x,pan=.2)
        if busy: [s.hit(ki(.13*g),o+x+.25,pan=.25).hit(nam(.13*g),o+x+.75,pan=.2) for x in range(5)]
        s.hit(manj(.26*g,.8),o,pan=-.4).hit(manj(.18*g,.5),o+2,pan=-.4)
def land(s,g=1,big=0): s.hit(dhol(.7*g),20).hit(dhin(.45*g),20).hit(manj(.5*g,1.8),20,pan=-.3); (s.hit(gong(.7*g),20) if big else 0)
def oom(s,chords,v=74,ins='tu',low=D-24):
    for i,c in enumerate(chords): o=i*5; s.n(ins,o,low+c,.8,v+6).n(ins,o+2,low+c+(-5 if c+7>9 else 7),.8,v); 
def chop(s,chords,ins='gt',v=62,base=D-12):
    for i,c in enumerate(chords): 
        for b in (1,3,4): [s.n(ins,i*5+b+k*.02,base+c+x,.35,v) for k,x in enumerate((0,4 if c not in(9,2) else 3,7))]
TH=[(0,4,.5),(.5,7,.5),(1,9,1),(2,12,.7),(2.75,9,.25),(3,7,.5),(3.5,4,.5),(4,2,1),(5,4,.5),(5.5,2,.5),(6,0,1),(7,2,.5),(7.5,4,.5),(8,7,1),(9,9,1),(10,12,.5),(10.5,14,.5),(11,16,1),(12,14,.5),(12.5,12,.5),(13,9,.5),(13.5,7,.5),(14,4,1)]
def tihai(s,ins,base=D,v=92,ph=((0,7,.5),(.5,9,.5),(1,12,.45)),tag=''):
    for k in (15.5,17,18.5): s.line(ins,ph,base,v,k,tag)
def finl(s,insts,base=D,v=100): 
    for i,b,x in insts: s.n(i,20,base+b+x,1.7,v)
S={}
def me():
    s=Song(); s.line('cl',TH,D,86); tihai(s,'cl'); oom(s,[0,0,9,0]); chop(s,[0,0,9,0]); round5(s,0,3,.8); [s.hit(nam(.3),k+x).hit(thom(.4),k+1) for k in(15.5,17,18.5) for x in(0,.5)]; finl(s,[('cl',12,0),('tu',-24,0),('gt',-12,0),('gt',-12,7),('tp',0,4)]); land(s); return s
def two(): # one tune, then the same tune again behind it from the other side
    s=Song(); A=[x for x in TH if x[0]<10]; s.line('cl',A,D,88,0,'L'); s.line('cl',A,D,88,9.9,'R') if 0 else s.line('fl',[(b,x+12,l) for b,x,l in A if b<8],D,86,11.7,'R'); 
    for b,x in ((8.8,12),(9.1,11),(9.4,9),(9.7,7),(10,5),(10.3,4),(10.6,2),(10.9,0)): s.n('ba',b,D-12+x,.25,70)
    oom(s,[0,0,9,0]); chop(s,[0,0],v=58); round5(s,0,2,.7); round5(s,2,4,.7); s.line('cl',[(16,4,.5),(16.5,7,.5),(17,9,1),(18,7,.5),(18.5,9,.5),(19,12,.5),(19.5,9,.5)],D,88,0,'L'); finl(s,[('cl',12,0),('fl',24,0),('tu',-24,0),('gt',-12,4)]); land(s); return s
def child(): # runs when he wriggles, one held breath when he is still
    s=Song(); W=[(1.8,4.2),(6.8,9.0),(11.4,13.8),(16.4,18.4)]; up=[0,2,4,7,9,12,14,16,19,21]; 
    for i,(a,b) in enumerate(W):
        k=0; t=a
        while t<b: x=up[(k*3+i)%len(up)] if i%2 else up[min(9,k%10)]; s.n('fl',t,D+x,.22,96); s.hit(nam(.22),t,pan=.2) if k%2==0 else s.hit(ki(.16),t); t+=.25; k+=1
        s.hit(ghun(.9),a).hit(ghun(.8),a+.5).hit(ghun(.8),a+1).hit(ghun(.8),a+1.5)
    for a,b,x in ((0,1.7,7),(4.3,6.6,9),(9.1,11.2,12),(13.9,16.2,9),(18.5,19.8,7)): s.n('clL',a,D+x-12,(b-a),60); [s.n('st',a,D-12+y,(b-a),46) for y in(0,7)]; s.n('ba',a,D-24,.8,70); s.n('ba',a+1,D-17,.6,60)
    finl(s,[('fl',12,0),('gt',0,4),('tu',-24,0)]); land(s,.8); return s
def cats(): # tiptoe
    s=Song(); wal=[0,3,5,6,7,6,5,3,0,-2,0,3,5,7,8,7,5,3,2,-1]; [s.n('ba',i,D-24+x,.5,84) for i,x in enumerate(wal)]; mel=[(.5,12,.3),(1,15,.3),(1.75,14,.25),(2.5,12,.4),(5.5,7,.3),(6,10,.3),(6.75,9,.25),(7.5,7,.4),(10.5,12,.3),(11,15,.3),(11.5,17,.3),(12,18,.6),(13,17,.3),(13.5,15,.3),(14,12,.6)]; s.line('cl',mel,D,80); 
    for k in (15.5,17,18.5): s.line('cl',[(0,7,.3),(.5,8,.3),(1,11,.4)],D,86,k)
    for i in range(20): s.hit(ki(.2),i,pan=.2).hit(nam(.13),i+.5,pan=.3); (s.hit(manj(.12,.4),i+.5,pan=-.4) if i%2 else 0)
    finl(s,[('cl',12,0),('ba',-24,0),('fl',12,3),('gt',-12,7)]); land(s,.7); return s
def fly():
    s=Song(); s.line('flL',[(0,7,1.5),(1.5,9,.5),(2,12,2.6),(5,14,1),(6,16,1),(7,19,2.8),(10,21,1),(11,19,1),(12,16,1),(13,14,1),(14,12,1.4),(15.5,14,1),(16.5,16,1),(17.5,19,1),(18.5,21,1.4)],D,84,leg=1.02); 
    for i,c in enumerate([0,5,9,7]): [s.n('st',i*5,D-12+c+x,5,58) for x in(0,4 if c!=9 else 3,7)]; [s.n('gt',i*5+k*.5,D-12+c+[0,7,12,16 if c!=9 else 15,19,16 if c!=9 else 15,12,7,12,7][k],.6,58) for k in range(10)]; s.n('ba',i*5,D-24+c,2,72).n('ba',i*5+3,D-24+c,1.4,62)
    for b in range(20): s.hit(manj(.12,.6),b,pan=-.3)
    [s.hit(bell(f,.35),b,pan=.5) for b,f in((10.4,1175),(11,1318),(11.7,1175),(12.4,988))]; finl(s,[('flL',24,0),('st',0,0),('st',0,4),('st',0,7),('tu',-24,0)]); land(s,.7); return s
def head(): # creeps up, a slide, a bump, creeps on
    s=Song(); a=[(0,0,.4),(1,3,.4),(2,2,.4),(2.5,0,.3),(3,-1,.4),(4,0,.6),(5,0,.4),(6,3,.4),(7,5,.4),(7.5,3,.3),(8,2,.4),(9,3,.5)]; s.line('tu',a,D-24,84); s.line('cl',[(b+.5,x+12,.25) for b,x,l in a],D-12,70); 
    for i in range(14): s.n('flL',9.8+i*.09,D+24-i*1.4,.12,72)
    s.hit(dhol(.9),0,sec=5.52).hit(manj(.35),0,sec=5.52,pan=-.3); s.line('tu',[(12.5,0,.4),(13,3,.4),(14,2,.4),(14.5,0,.3)],D-24,84); s.line('cl',[(12.75,12,.25),(13.5,15,.25),(14.25,14,.25)],D-12,72)
    for k in (15.5,17,18.5): s.line('cl',[(0,8,.3),(.5,7,.3),(1,3,.4)],D,86,k); s.n('tu',k,D-24,.4,80)
    for i in range(10): s.hit(ki(.2),i,pan=.2); s.hit(thom(.35),i) if i%2==0 else s.hit(nam(.2),i)
    for i in range(12,20): s.hit(ki(.2),i,pan=.2); s.hit(thom(.35),i) if i%2==0 else s.hit(nam(.2),i)
    finl(s,[('cl',0,0),('cl',0,3),('tu',-24,0),('tb',-12,7)]); land(s); return s
def spark():
    s=Song(); s.line('flL',[(0,12,1),(1,14,.5),(1.5,16,.5),(2,19,2),(4,23,1),(5,24,2),(7,23,.5),(7.5,19,.5),(8,16,2),(10,14,1),(11,16,.5),(11.5,19,.5),(12,23,1.5),(13.5,19,.5),(14,16,1),(15,14,.5),(15.5,16,.5),(16,19,1),(17,23,1),(18,24,2)],D,80,leg=1.02)
    for i,c in enumerate([0,4,-3,7]): [s.n('st',i*5,D-12+c+x,5,60) for x in((0,4,7,11) if c in(0,7) else (0,3,7,10))]; [s.n('gt',i*5+k*.25,D+[0,4,7,11,12,11,7,4,0,4,7,11,12,16,12,11,7,4,7,11][k]+(c if c<5 else -5)-0,.5,50) for k in range(20)]; s.n('ba',i*5,D-24+c,2.4,76).n('ba',i*5+2.5,D-24+c+7-12*(c>4),2.2,66)
    for b in np.arange(0,20,.5): s.hit(ghun(.45),b,pan=.3)
    for b,f in((2,1760),(4,2217),(7,1976),(9,2637),(12,2217),(14,1760),(17,2637)): s.hit(bell(f,.22),b,pan=rng.uniform(-.6,.6))
    round5(s,2,4,.5); finl(s,[('flL',24,0),('st',0,0),('st',0,4),('st',0,11),('tu',-24,0)]); land(s,.8,1); return s
def tray():
    s=Song(); s.line('gt',[(0,12,.5),(.5,16,.5),(1,19,.5),(1.5,16,.5),(2,21,1),(3,19,.5),(3.5,16,.5)],D,76); k=0
    for t in np.arange(4.4,9.2,.25): s.n('cl',t,D+[12,14,16,19,21,19,16,14][k%8]-(0 if k<10 else 12*0),.2,84-k*1.6); s.hit(ki(.2-.006*k),t,pan=.2+.02*k); k+=1
    s.line('fl',[(10,28,.3),(10.5,31,.3),(11,33,.5),(12,31,.3),(12.5,28,.3),(13,26,.3),(13.5,28,.3),(14,24,.6)],D,78); tihai(s,'fl',D+12,82); oom(s,[0,0,9,7],62,'ba'); [s.hit(bell(f,.25),b,pan=.4) for b,f in((10,2349),(11,2960),(12,2349),(13,1975),(14,2349))]; round5(s,2,4,.45); finl(s,[('fl',36,0),('gt',0,0),('gt',0,4),('ba',-24,0)]); land(s,.6); return s
def ghost():
    s=Song(); [s.n('st',0,D-24+x,9.5,56) for x in(0,7,12)]; [s.n('st',10,D-24+x,9.6,60) for x in(1,8,13)]; s.line('clL',[(1,12,2),(3,13,1),(4,12,.6),(4.6,8,2),(7,7,1),(8,8,.6),(8.6,4,1.8),(11,13,2),(13,16,1),(14,13,.6),(14.6,12,2.2),(17,8,1),(18,11,1.8)],D-12,70,leg=1.05); s.line('flL',[(2,24,1.6),(6,25,1.8),(12,28,1.6),(16,25,2.6)],D,44,leg=1.1)
    for b in (0,5,10,15): s.hit(gong(.35),b); s.n('ba',b,D-24+(1 if b==10 else 0),2,80)
    for b in range(20): s.hit(thom(.22,55),b).hit(thom(.13,55),b+.35)
    for b,x in((16,.2),(17,.25),(18,.3),(18.5,.3),(19,.35),(19.25,.35),(19.5,.4),(19.75,.4)): s.hit(ki(x),b)
    finl(s,[('st',-24,0),('st',-12,1),('st',-12,8),('tuL',-24,0),('clL',12,4)],v=90); land(s,.8,1); return s
def elephant():
    s=Song(); s.line('tu',[(0,0,.9),(1,0,.4),(2,4,.9),(3,2,.9),(4,0,.9),(5,-5,.9),(6,-5,.4),(7,0,.9),(8,-3,.9),(9,-5,.9),(10,0,.9),(11,0,.4),(12,4,.9),(13,7,.9),(14,4,.9),(15,2,.9),(16,2,.4),(17,4,.9),(18,-3,.9),(19,-5,.9)],D-24,98); s.line('tb',[(0,0,.6),(2,4,.6),(5,-5,.6),(7,0,.6),(10,0,.6),(12,4,.6),(13,7,.6),(15,2,.6),(17,4,.6),(18.5,2,.4),(19,-1,.8)],D-12,80)
    for c in (5.2,): [s.n('tp',c+i*.16,D+12+x,.3,110) for i,x in enumerate((0,5,7,9,12))]; s.n('tbL',c+.7,D+9,1.2,96)
    s.line('cl',[(1.5,12,.3),(3.5,14,.3),(4.5,12,.3),(8.5,9,.3),(9.5,7,.3),(11.5,16,.3),(13.5,19,.3),(14.5,16,.3),(16.5,14,.3),(17.5,16,.3)],D,72)
    for b in range(20): s.hit(dhol(.62 if b%5 in(0,2) else .3),b); s.hit(nam(.2),b+.5,pan=.2)
    for b in (0,2,5,7,10,12,15,17): s.hit(manj(.3),b,pan=-.4)
    finl(s,[('tu',-24,0),('tb',-12,0),('tb',-12,4),('tp',0,7),('tp',0,12)]); land(s,1,1); return s
def arms(): # three stances, struck at 3.2 and 6.5
    s=Song(); 
    for k,(a,b,o) in enumerate(((0,6.4,0),(6.4,13,2),(13,20,4))):
        t=a; j=0
        while t<b-.2: s.n('gt',t,D+deg(MO,[0,2,1,3,2,4,3,5,4,3,2,1][j%12]+o),.3,78 if j%5 else 92); s.hit((dhin,ki,nam,ki,thom)[j%5](.4 if j%5 in(0,4) else .22),t,pan=.15); t+=.25 if b-t<1.6 else (.5 if j%5 in(0,3) else .25); j+=1
        s.n('ba',a,D-24+(0,7,-5)[k],1.6,86); s.hit(dhol(.6),a).hit(manj(.5),a,pan=-.3).hit(ghun(1),a); [s.hit(ghun(.5),x) for x in np.arange(a+1,b-.4,1)]; [s.n('st',a,D-12+(0,7,2)[k]+x,(b-a)*.95,42) for x in(0,7)]
        s.n('fl',a,D+12+(0,4,7)[k],.8,92); s.line('fl',[(1,(4,7,9)[k],.4),(1.5,(7,9,12)[k],.4),(2,(9,12,16)[k],1.2)],D+12,80,a)
    finl(s,[('fl',24,0),('gt',0,0),('gt',0,7),('tu',-24,0),('cl',12,4)]); land(s); return s
def ten(): # ten heads, ten steps up
    s=Song(); up=[0,1,4,5,7,8,11,12,13,16]
    for i,x in enumerate(up): b=i*2; [s.n(k,b,D-12+x+o,.8,86+i*4) for k,o in(('tb',0),('tp',12))]; s.n('tu',b,D-24+(0 if i%2==0 else 1),.8,96); s.n('hn',b+.5,D-12+x,.3,70+i*3); s.n('cl',b+1,D+x+4,.25,70+i*3); s.n('cl',b+1.5,D+x+1,.25,70+i*3); s.hit(dhol(.6+.035*i),b).hit(thom(.35),b+1).hit(nam(.25),b+.5).hit(nam(.25),b+1.5).hit(manj(.2+.03*i),b,pan=-.3)
    for i in range(4,10): [s.hit(ki(.12+.02*i),i*2+q,pan=.2) for q in(.25,.75,1.25,1.75)]
    [s.hit(nam(.4),18+q) for q in np.arange(0,2,.25)]; [s.n('st',0,D-24+x,9.8,52) for x in(0,7)]; [s.n('st',10,D-24+x,9.6,66) for x in(0,7,12,16)]; finl(s,[('tp',12,0),('tp',12,4),('tb',0,0),('tb',-12,7),('tu',-24,0),('hn',0,4)],v=118); land(s,1.15,1); return s
def pyr(): # up the pyramid, a step a second, everybody hurrying after him
    s=Song(); up=[0,4,7,9,12,14,16,19,21,23]
    for i,x in enumerate(up):
        b=i*2; s.n('cl',b,D+x,.8,86+i*3); s.n('cl',b+1,D+x+(3 if x%12 in(4,9,11) else 4),.35,80+i*2); s.n('cl',b+1.5,D+x+7-12*(x>14),.35,80+i*2); s.n('tu',b,D-24+[0,0,7,2,0,7,-5,0,2,7][i],.9,90+i*2); s.n('ba',b+1,D-24+[7,7,2,9,7,2,-1,7,9,-1][i],.8,74)
        [s.n('gt',b+q,D-12+[0,0,7,9,0,7,7,0,2,7][i]+z,.35,64+i*2) for q in(.5,1.5) for z in(0,4 if i!=3 else 3,7)]; s.hit(thom(.5),b).hit(dhin(.35),b).hit(nam(.3),b+1,pan=.2).hit(ki(.18),b+.5,pan=.2).hit(ki(.18),b+1.5,pan=.2).hit(manj(.2+.02*i),b,pan=-.4)
        if i>=4: s.n('fl',b+.5,D+12+x-(12 if x>16 else 0),.3,78+i*2); s.n('tp',b,D+x-12,.4,70+i*3)
        if i>=7: [s.hit(nam(.16+.04*(i-7)),b+q,pan=.2) for q in np.arange(.25,2,.5)]
    finl(s,[('cl',24,0),('tp',12,0),('tp',12,4),('fl',24,7),('tb',0,0),('tb',-12,7),('tu',-24,0),('hn',0,4)],v=114); land(s,1.1,1); return s
def al():
    s=Song(); s.line('cl',TH,D,92); s.line('tp',[(b,x,l) for b,x,l in TH if b>=5],D,84); s.line('fl',[(b,x+12,l) for b,x,l in TH if b>=10],D,88); oom(s,[0,0,9,0],90); chop(s,[0,0,9,0],v=70); s.line('tb',[(5,0,.8),(7,-3,.8),(8,4,.8),(10,9-12,.8),(12,0,.8),(13,4,.8)],D-12,78)
    [tihai(s,i,b,96) for i,b in(('cl',D),('tp',D),('fl',D+12))]; tihai(s,'tb',D-12,90,((0,0,.5),(.5,-3,.5),(1,0,.45))); round5(s,0,3,.95,1); [s.hit(dhol(.5),c) for c in(0,2,5,7,10,12)]; [s.hit(dhin(.4),k+x).hit(dhol(.45),k+1) for k in(15.5,17,18.5) for x in(0,.5)]; [s.hit(ghun(.5),b) for b in np.arange(0,20,1)]; finl(s,[('cl',12,0),('tp',0,4),('tp',12,0),('fl',24,0),('tu',-24,0),('tb',-12,7),('hn',0,0),('gt',-12,0)],v=112); land(s,1.1,1); return s
def sting(kind):
    s=Song(3.2)
    if kind==0: s.line('tb',[(0,3,.5),(.7,2,.5),(1.4,1,.5)],D-12,88); s.n('tbL',2.1,D-12,2,92); s.hit(ki(.3),0)
    else:
        for i in range(kind): s.n('cl',i*.5,D+(7,9,12)[i],.4,96); s.n('tp',i*.5,D+(0,4,7)[i],.4,84); s.hit(dhin(.35),i*.5)
        s.n('cl',kind*.5,D+(9,12,16)[kind-1],1.2,102); s.n('tu',kind*.5,D-24,1,94); s.n('tp',kind*.5,D+(4,7,12)[kind-1],1.2,92); s.hit(manj(.4),kind*.5).hit(dhol(.4*kind/3+.2),kind*.5)
    return s
ALL=dict(me=me,two=two,child=child,cats=cats,fly=fly,head=head,spark=spark,tray=tray,ghost=ghost,elephant=elephant,arms=arms,ten=ten,pyr=pyr,all=al,sting0=lambda:sting(0),sting1=lambda:sting(1),sting2=lambda:sting(2),sting3=lambda:sting(3))
PAN=dict(cl=-.15,clL=-.15,fl=.3,flL=.3,tu=0,tuL=0,tp=.35,tb=-.35,tbL=-.35,hn=-.4,gt=.2,st=0,ba=0,hnL=-.4); LV=dict(cl=1,clL=.95,fl=1,flL=.95,tu=1,tuL=1,tp=.62,tb=.7,tbL=.8,hn=.6,gt=.95,st=.6,ba=1.15,hnL=.6)
def pluck(n,v,d): # a plucked string over a gourd: noise round a loop, a little buzz from the flat bridge
    f=440*2**((n-69)/12); N=SR/f; L_=int(N-.5); fr=N-.5-L_; ln=int(min(2.6,d+1.5)*SR); r=np.random.default_rng(n*7+v); ex=r.uniform(-1,1,L_+1); b=.35+.5*v/127; ex=np.convolve(ex,[b,1-b],'same'); k=max(1,int(L_*.17)); ex=ex-np.roll(ex,k); from scipy.signal import lfilter
    x=np.zeros(ln); x[:L_+1]=ex; g=.5*(.9985 if f<200 else .9972)**(1); a=np.zeros(L_+3); a[0]=1; a[L_]-=g*(1-fr); a[L_+1]-=g*(1-fr)+g*fr; a[L_+2]-=g*fr; y=lfilter([1],a,x); t=np.arange(ln)/SR; y/=np.abs(y).max()+1e-9; bz=np.tanh(y*3.2)*np.exp(-t/.28); y=y*.82+(bz-np.convolve(bz,np.ones(9)/9,'same'))*.5
    rel=np.clip(1-(t-d-.12)/.35,0,1); return y*rel*(v/100)**1.4*np.minimum(1,t/.0008)
def room(d=1.5): n=int(d*SR); r=np.random.default_rng(4); ir=r.normal(size=(n,2))*np.exp(-np.arange(n)/SR/.38)[:,None]; X=np.fft.rfft(ir,axis=0); f=np.fft.rfftfreq(n,1/SR); X*=(1/(1+(f/3800)**2))[:,None]*(f>180)[:,None]; ir=np.fft.irfft(X,n,axis=0); return ir/np.sqrt((ir**2).sum(0))
IR=room()
def conv(x): n=len(x)+len(IR); return np.fft.irfft(np.fft.rfft(x,n,axis=0)*np.fft.rfft(IR,n,axis=0),n,axis=0)[:len(x)]
def render(k,out='game/assets/snd'):
    from scipy.io import wavfile
    s=ALL[k](); d=f'shots/mus/{k}'; os.makedirs(d,exist_ok=True); json.dump(dict(total=s.total,parts=[dict(name=n,file=L+INS[n.rstrip('LR') if n not in INS else n],notes=N) for n,N in s.p.items() if n!='gt']),open(d+'/s.json','w')); subprocess.run(['shots/play',d+'/s.json',d],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    mix=np.zeros((int(s.total*SR),2))
    for n in s.p:
        if n=='gt':
            x=np.zeros((len(mix)+3*SR,2))
            for q in s.p[n]: y=pluck(q['n'],q['v'],q['d']); i=int(q['t']*SR); w=(q['n']-60)/60; x[i:i+len(y),0]+=y*(1-w*.5); x[i:i+len(y),1]+=y*(1+w*.5)
        else:
            with warnings.catch_warnings(): warnings.simplefilter('ignore'); _,x=wavfile.read(f'{d}/{n}.wav')
        x=x[:len(mix)].astype(float); pk=np.sqrt((x**2).mean())+1e-9; ins=n if n in INS else n[:-1]; pan=PAN[ins]+(-.65 if n!=ins and n[-1]=='L' else .65 if n!=ins else 0); pan=float(np.clip(pan,-.9,.9)); g=LV[ins]*.055/max(pk,.004); g=min(g,14); mix[:len(x)]+=x*g*np.array([np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4)])*1.3
    mix+=s.dr*.5; mix=mix+conv(mix)*.22; mix*=.9/np.percentile(np.abs(mix),99.93); mix=np.tanh(mix*.95); f=int(.35*SR); mix[-f:]*=np.linspace(1,0,f)[:,None]
    wavfile.write(f'{d}.wav',SR,(mix*32000).astype('<i2')); os.makedirs(out,exist_ok=True); subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'{d}.wav','-ar','44100','-c:a','libmp3lame','-b:a','112k',f'{out}/{k}.mp3'],check=True); return k,round(float(np.sqrt((mix**2).mean())),3),{n:len(N) for n,N in s.p.items()}
if __name__=='__main__':
    ks=sys.argv[1:] or list(ALL)
    if not os.path.exists('shots/play'): subprocess.run(['swiftc','-O','../built-to-be-checked/skills/hackathon-build/examples/film/play.swift','-o','shots/play'],check=True)
    with cf.ThreadPoolExecutor(6) as ex:
        for r in ex.map(render,ks): print(*r,flush=True)
