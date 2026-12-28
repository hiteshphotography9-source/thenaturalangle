import cv2,numpy as np,subprocess,sys
from plan2 import *
cv2.setNumThreads(2);W,H=1080,1920
job=sys.argv[1]
c,a,b,cube=dict(A=(66,0,8.1,'A'),D=(68,8.2,17.2,'D'),H=(70,1.2,6.9,'H'),L=(80,4.3,8.4,'L'))[job]
T=f's2/{job}.trf'
subprocess.run(['ffmpeg','-v','error','-y','-ss',str(a),'-t',str(b-a),'-i',f'src/{c}.mp4','-vf',f'transpose=2,scale=1440:2560,vidstabdetect=shakiness=5:accuracy=9:result={T}','-f','null','-'],check=True)
raw=subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a),'-i',f'src/{c}.mp4','-vf',f'transpose=2,scale=1440:2560:flags=lanczos,vidstabtransform=input={T}:smoothing=16:optzoom=1:interpol=bicubic,scale=1080:1920:flags=lanczos,hqdn3d=1:1:4:4,lut3d=shots/{cube}.cube:interp=tetrahedral,unsharp=5:5:0.3:3:3:0'+(',gblur=sigma=0.6:sigmaV=2.2' if job=='H' else ''),'-pix_fmt','bgr24','-f','rawvideo','-'],stdout=subprocess.PIPE,check=True).stdout
F=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3);print(job,len(F),flush=True)
gx,gy=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32));dis=cv2.DISOpticalFlow_create(2);fl={}
def flow(j):
    if j not in fl:
        if len(fl)>4:fl.clear()
        A,B=[cv2.cvtColor(cv2.resize(F[x],(W//2,H//2),interpolation=3),6) for x in(j,j+1)]
        fl[j]=[cv2.resize(cv2.GaussianBlur(f,(0,0),2),(W,H))*2 for f in(dis.calc(A,B,None),dis.calc(B,A,None))]
    return fl[j]
def render(name,P):
    n=len(P)-1
    e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','9','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709',f's2/{name}.mp4'],stdin=subprocess.PIPE)
    for i in range(n):
        p=min(max(float(P[i]-a)*25,0),len(F)-2.01);sp=float(P[i+1]-P[i])*25;j=int(p);t=p-j;f,bk=flow(j)
        if t<.03:im=F[j].astype(np.float32)
        else:im=cv2.remap(F[j],gx-f[...,0]*t,gy-f[...,1]*t,1,borderMode=1).astype(np.float32)*(1-t)+cv2.remap(F[j+1],gx-bk[...,0]*(1-t),gy-bk[...,1]*(1-t),1,borderMode=1).astype(np.float32)*t
        fw=f*np.float32(sp*.4);mx=float(np.percentile(np.abs(fw[::8,::8]),95))
        if mx>1.5:
            K=int(min(17,max(5,round(mx/1.6))));u8=np.clip(im+.5,0,255).astype(np.uint8);ac=np.zeros_like(im)
            for z in range(K):
                q=np.float32(z/(K-1)-.5);cv2.accumulate(cv2.remap(u8,gx-fw[...,0]*q,gy-fw[...,1]*q,1,borderMode=1),ac)
            im=ac/K
        e.stdin.write(np.clip(im+.5,0,255).astype(np.uint8).tobytes())
    e.stdin.close();e.wait();print(name,'ok',n,flush=True)
def ease(n,s,t,v):
    u=np.linspace(0,1,2001);v=np.interp(u,*v);cs=np.concatenate([[0],np.cumsum((v[1:]+v[:-1])/2)]);cs/=cs[-1];return s+(t-s)*np.interp(np.arange(n+1)/n,u,cs)
B=lambda x,y:fr(y)-fr(x)
if job=='A':
    render('A',ease(B(0,7),.42,7.7,([0,.12,.6,.85,1],[1.1,1.1,.9,1.3,2.6])))
    n=B(60,68);m=B(60,64);q=ease(m,5.6,.62,([0,.1,.8,1],[1.6,1.2,1,.35]));render('Z',np.concatenate([q[:-1],ease(n-m,.62,.42,([0,1],[1,.6]))]))
if job=='D':render('D',ease(B(20,24),8.6,16.8,([0,.18,.8,1],[2.6,.8,.7,2.6])))
if job=='H':render('H',ease(B(36,40),1.6,6.4,([0,.15,.8,1],[1.6,1,.8,2.4])))
if job=='L':render('L',ease(B(48,52),4.75,7.7,([0,.15,.8,1],[2.4,.9,.8,2.2])))
