import numpy as np,subprocess
from plan2 import *
SR=48000;D=fr(68)/30;n=int(D*SR);b=BEAT
def ld(f,ss=0,t=None):
    c=['ffmpeg','-v','error','-ss',str(ss)]+(['-t',str(t)] if t else [])+['-i',f,'-ac','2','-ar',str(SR),'-f','f32le','-']
    return np.frombuffer(subprocess.run(c,capture_output=True,check=True).stdout,np.float32).reshape(-1,2).copy()
s=ld('mus/song.wav');T0=8.336-8*b;o=np.zeros((n,2),np.float32)
J=int(32*b*SR)-int(.012*SR);x=int(.012*SR);a0=int(T0*SR);sk=int(round(16*b*SR))
o[:J+x]=s[a0:a0+J+x];o[J:J+x]*=np.linspace(1,0,x)[:,None]
seg=s[a0+J+sk:a0+n+sk].copy();seg[:x]*=np.linspace(0,1,x)[:,None];o[J:]+=seg
t=np.arange(n)/SR
# near-silence on the dark beat, then the drop
o*=np.interp(t,[0,.1,2,7*b-.05,7*b+.05,8*b-.02,8*b,52*b-.1,52*b+.2,D-1.6,D-.02],[.9,1.6,1.9,2,.5,.35,1,1,1.65,1.65,.25])[:,None]
def put(x,at,db,fo=.05):
    k=int(fo*SR);x=x.copy();x[-k:]*=np.linspace(1,0,k)[:,None];x[:96]*=np.linspace(0,1,96)[:,None]
    a=int(at*SR);c=max(0,-a);a=max(a,0);m=min(len(x)-c,n-a);o[a:a+m]+=x[c:c+m]*10**(db/20)
put(ld('sfx/door.wav',0,1.45),0,7,.15)
put(ld('sfx/switch.mp3'),8*b-.03,9);put(ld('sfx/boom.mp3',0,2.6),8*b-.05,-7,1.2)
w1=ld('sfx/w1.wav');w2=ld('sfx/w2.wav',0,1.0)
for q,db in {16:-8,20:-10,24:-7,32:-8,40:-9,44:-9,48:-9,52:-6,60:-8}.items():put(w2,q*b-.27,db)
for q in(12,14,28,30,36):put(w1,q*b-.26,-10)
put(ld('sfx/curtain.mp3',.05,.75),36*b+.03,3)
bd=ld('sfx/birds.mp3',6,16*b*.78);tb=np.arange(len(bd))/SR;bd*=np.interp(tb,[0,1,4.2,tb[-1]],[0,1,1,0])[:,None];put(bd,52*b-.5,4)
put(ld('sfx/close.mp3'),64*b-.52,13)
print('peak',abs(o).max())
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(SR),'-i','-','-af','volume=-4.9dB,alimiter=limit=.75:level=0','-c:a','pcm_s24le','mix2.wav'],input=o.astype(np.float32).tobytes(),check=True)
