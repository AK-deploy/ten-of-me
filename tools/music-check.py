# every note: does it sound, is it on pitch; and does each piece land at 10.0 s
import json,glob,sys,warnings,numpy as np; from scipy.io import wavfile; warnings.simplefilter('ignore')
bad={}
for f in sorted(glob.glob('shots/mus/*/s.json')):
    d=f[:-7]; k=d.split('/')[-1]; J=json.load(open(f))
    for p in J['parts']:
        sr,x=wavfile.read(f"{d}/{p['name']}.wav"); x=x.astype(float).mean(1); ref=np.sqrt((x**2).mean())
        for n in p['notes']:
            i=int((n['t']+.03)*sr); w=x[i:i+int(max(.1,min(.4,n['d']))*sr)]; f0=440*2**((n['n']-69)/12); 
            if len(w)<800: continue
            r=np.sqrt((w**2).mean()); X=np.abs(np.fft.rfft(w*np.hanning(len(w)),65536)); fr=np.fft.rfftfreq(65536,1/sr); best=None
            def near(c): m=(fr>c*.97)&(fr<c*1.03); return fr[m][X[m].argmax()]/c, X[m].max()
            q,a=near(f0); q2,a2=near(f0*2); cents=1200*np.log2(q if a>a2*.15 else q2); on=max(a,a2)/X.max()
            if r<ref*.12: bad.setdefault((p['name'],'silent'),[]).append((k,n['n']))
            elif abs(cents)>35 or on<.08: bad.setdefault((p['name'],'pitch'),[]).append((k,n['n'],round(cents),round(on,2)))
    sr,x=wavfile.read(d+'.wav'); m=np.abs(x.astype(float)/32768).mean(1); e=np.convolve(m,np.ones(480)/480,'same')[::480]; 
    if k[:5]!='sting': on=np.diff(np.log(e+1e-3)); i=int(9.85*100); j=i+on[i:i+30].argmax(); print(k,'landing at',round(j/100,2),'peak',round(float(np.abs(x).max()/32768),2),'first sound',round(float(np.argmax(e>.01)/100),2))
for a,b in bad.items(): print(a,len(b),b[:6])
