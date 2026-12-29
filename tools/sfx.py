# small sounds of the studio, made here
import sys,subprocess,os; sys.path.insert(0,'tools'); from music import *; from scipy.io import wavfile
def out(k,y,g=.85,br='80k'):
    y=np.asarray(y,float); y=y if y.ndim==2 else np.stack([y,y],1); y=y/np.abs(y).max()*g; os.makedirs('shots/mus',exist_ok=True); wavfile.write(f'shots/mus/{k}.wav',SR,(y*32000).astype('<i2')); subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'shots/mus/{k}.wav','-ar','44100','-c:a','libmp3lame','-b:a',br,f'game/assets/snd/{k}.mp3'],check=True)
def put(a,b,t,g=1): i=int(t*SR); e=min(len(a),i+len(b)); a[i:e]+=b[:e-i]*g; return a
Z=lambda d: np.zeros(int(d*SR))
# shutter: a brass flap, a wooden box, and the powder going off
y=Z(1.6); put(y,modal([1850,2740,3900],[.03,.02,.015],[1,.6,.4],.2)+nz(.2,900,6000,.008),0,.8); put(y,thom(1,120),.012,.5); put(y,nz(.3,300,2500,.02),.055,.7); p=nz(1.5,120,1800,.22)*np.minimum(1,T(1.5)/.012); put(y,p,.03,1.1); put(y,thom(1,48),.03,.9); out('shutter',y)
# brush: four wet strokes, left and right
y=np.zeros((int(1.75*SR),2))
for i in range(5):
    d=.3; t=T(d); s=nz(d,1400,6500,9)*np.sin(np.pi*t/d)**1.4*(1+.35*np.sin(2*np.pi*37*t)); j=int((.03+i*.33)*SR); pan=np.linspace(0,1,len(s)) if i%2==0 else np.linspace(1,0,len(s)); y[j:j+len(s),0]+=s*(1-pan); y[j:j+len(s),1]+=s*pan
out('brush',y,.4)
# ping: a plucked string with a small bell on top, D5; the game plays it up the scale
y=Z(1.4); put(y,pluck(74,95,.7),0,.8); put(y,bell(F0*4,.8,1.2),0,.5); out('ping',y,.6)
y=Z(.5); t=T(.5); f=300+900*(t/.5)**.6; put(y,nz(.5,300,3000,9)*np.sin(np.pi*t/.5)**2,0,.6); put(y,np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t/.5)**2,0,.25); out('whoosh',y,.5)
y=Z(.6); put(y,dhol(1),0); put(y,ki(.5),0); out('thud',y,.7)
y=Z(.25); put(y,modal([900,1420,2300],[.03,.02,.012],[1,.7,.4],.2),0); put(y,nz(.1,1500,6000,.004),0,.5); out('click',y,.4)
y=Z(.8); [put(y,nz(.06,2500,9000,.006),rng.uniform(0,.6),rng.uniform(.3,1)) for _ in range(46)]; out('burn',y,.45)
# tick for the ten heads: a wooden catch
y=Z(.2); put(y,modal([640,1010,1730],[.022,.018,.01],[1,.7,.5],.15),0); out('tick',y,.35)
# the room between photographs: a drone of four strings, looped
D8=8.0; n=int(D8*SR); y=np.zeros((n*2,2))
for r in range(2):
    for i,(b,nn) in enumerate(((0,45),(1.0,50),(1.9,50),(2.8,38),(4,45),(5.0,50),(5.9,50),(6.8,38))):
        s=pluck(nn,58,3.2); t=np.arange(len(s))/SR; s=s+.25*np.tanh(4*s)*np.exp(-t/.9); j=int((b+r*D8)*SR); e=min(n*2,j+len(s)); w=.35+.3*(i%2); y[j:e,0]+=s[:e-j]*(1-w); y[j:e,1]+=s[:e-j]*w
z=y+conv(y)*.35; out('drone',z[n:],.5,'96k')
