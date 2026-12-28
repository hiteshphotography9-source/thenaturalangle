import cv2,numpy as np,subprocess,sys,os
from plan2 import *
cv2.setNumThreads(1)
prev=len(sys.argv)>2
nm,k,b0,b1,C0,C1,S0,S1,TZ,TX,TY,rp=[s for s in ST if s[0]==sys.argv[1]][0]
W,H=(270,480) if prev else (1080,1920)
p=[f'../gk/{f}/Greater-Kailash-Final-{k}.jpg' for f in('v5','v4','up')];p=[x for x in p if os.path.exists(x)][0]
im=cv2.imread(p);ih,iw=im.shape[:2]
if k=='12':
    y0,y1=int(.56*ih),int(.74*ih);r=im[y0:y1];hv=cv2.cvtColor(r,40);m=((hv[...,0]>98)&(hv[...,0]<125)&(hv[...,1]>110)&(hv[...,2]>90)).astype(np.uint8);m=cv2.morphologyEx(m,2,np.ones((5,5),np.uint8))
    print('blue px',int(m.sum()),flush=True);m=cv2.dilate(m,np.ones((31,31),np.uint8));im[y0:y1]=cv2.inpaint(r,m,9,cv2.INPAINT_TELEA)
# scale image so the widest view is ~1.25x oversampled
sc=min(1,H/(S1*.85*ih)*1.15);im=cv2.resize(im,None,fx=sc,fy=sc,interpolation=3) if sc<1 else im;ih,iw=im.shape[:2]
gg=GR.get(nm,1.)
if nm in LIFT:im=cv2.LUT(im,np.array([255*(.985*(x/255)**LIFT[nm]) for x in range(256)]).round().astype(np.uint8))
if gg<1:im=cv2.LUT(im,np.array([255*((x/255)**(1+(1-gg)*1.25))*(1-(1-gg)*.12) for x in range(256)]).round().astype(np.uint8))
d=np.load(f'd3/{k}.npy');dh,dw=d.shape
if k=='12': d=d.copy()
d=cv2.GaussianBlur(cv2.dilate(d,np.ones((5,5),np.uint8)),(0,0),1.2).astype(np.float32)
# slope-limited upper envelope: guarantees the warp never folds, so edges cannot tear
sl=.88/(TZ*.5*S0+max(abs(TX),abs(TY)))/dh
for _ in range(int(1/sl)+2 if nm in('L1','E') else 0):
    q=np.maximum(d,cv2.dilate(d,np.array([[0,1,0],[1,1,1],[0,1,0]],np.uint8))-sl);q=np.maximum(q,cv2.dilate(d,np.ones((3,3),np.uint8))-sl*1.414)
    if np.abs(q-d).max()<1e-5:break
    d=q
d=cv2.GaussianBlur(d,(0,0),1.6);w=(.06+.94*d).astype(np.float32)
n=fr(b1)-fr(b0)
u=np.linspace(0,1,2001);v=1+rp*(np.abs(2*u-1)**2.4*3.2-.94);v=np.maximum(v,.12)
if nm=='L1':v=np.interp(u,[0,.19,.22,.35,.9,1],[.25,.25,2.6,1.0,.75,1.8])
cs=np.concatenate([[0],np.cumsum((v[1:]+v[:-1])/2)]);cs/=cs[-1]
E=lambda f:float(np.interp(f/n,u,cs))
hs=2;yy,xx=np.mgrid[0:H//hs,0:W//hs].astype(np.float32);ux=((xx+.5)*hs-W/2)/H;uy=((yy+.5)*hs-H/2)/H
def view(e):
    S=S0+(S1-S0)*e;cx=(C0[0]+(C1[0]-C0[0])*e)*iw/ih;cy=C0[1]+(C1[1]-C0[1])*e;tz=TZ*e;tx=TX*(e-.5);ty=TY*(e-.5)
    hx=ux*S;hy=uy*S;X=cx+hx;Y=cy+hy
    for _ in range(14):
        z=cv2.remap(w,X*dh-.5,Y*dh-.5,1,borderMode=1);m=1-tz*z
        X=.35*X+.65*(cx+hx*m-tx*z);Y=.35*Y+.65*(cy+hy*m-ty*z)
    X=cv2.resize(X*ih-.5,(W,H));Y=cv2.resize(Y*ih-.5,(W,H));return X,Y
def rend(e):
    X,Y=view(e);return cv2.remap(im,X,Y,cv2.INTER_LANCZOS4 if not prev else 1,borderMode=1).astype(np.float32),X,Y
lit=None
def light(a,i):
    f0=fr(8)-fr(7);j=i-f0
    if j>=7:return a
    lin=(a/255)**2.2;Yl=lin.max(2);g=cv2.GaussianBlur(np.clip((Yl-.55)/.35,0,1),(0,0),W/22)[...,None]
    dark=lin*np.array([.085,.055,.038],np.float32)
    if j<0:o=dark
    else:
        amb=[.05,.5,.12,.72,.9,1,1][j];hot=[.9,1,.35,1,1,1,1][j]
        o=dark+(lin-dark)*np.clip(amb+hot*g*1.2,0,1)+[.10,.05,0,.07,.04,.02,.01][j]*g*np.array([.55,.8,1],np.float32)
    return np.clip(o,0,1)**(1/2.2)*255
out=[sys.argv[2]] if prev else None
if prev:
    r=[]
    for i in np.linspace(0,n-1,6).astype(int):
        a,_,_=rend(E(i));r.append(light(a,i) if nm=='L1' else a)
    if nm=='L1':r=[light(rend(E(i))[0],i) for i in(0,14,16,19,40,n-1)]
    cv2.imwrite(f's2/p_{nm}.png',np.hstack(r));sys.exit()
e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','9','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709','-threads','1',f's2/{nm}.mp4'],stdin=subprocess.PIPE)
for i in range(n):
    e0,e1=E(i),E(i+1);a,X,Y=rend(e0);sX,sY=view(e0+(e1-e0)*.5)
    mg=np.hypot(sX-X,sY-Y)[::16,::16]/max(1e-6,abs(X[H//2,W//2+1]-X[H//2,W//2]));mv=float(np.percentile(mg,92))
    if mv>2.2:
        K=int(min(15,max(3,round(mv/1.6))));ac=np.zeros((H,W,3),np.float32)
        for z in range(K):
            q=z/(K-1);cv2.accumulate(cv2.remap(im,X+(sX-X)*q,Y+(sY-Y)*q,1,borderMode=1),ac)
        a=ac/K
    if nm=='L1':a=light(a,i)
    e.stdin.write(np.clip(a+np.random.default_rng(i).normal(0,.6,(H,W,1)).astype(np.float32)+.5,0,255).astype(np.uint8).tobytes())
e.stdin.close();e.wait();print(nm,'ok',n,flush=True)
