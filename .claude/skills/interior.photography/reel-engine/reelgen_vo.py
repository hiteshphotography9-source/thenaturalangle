import cv2, numpy as np, subprocess, math, sys, json, os
from PIL import Image, ImageDraw, ImageFont
W,H,FPS=1080,1920,30
GAL='/home/user/interior-site/img/'
def path_of(i):
    return i
def ease(p): p=min(max(p,0),1); return 0.5-0.5*math.cos(math.pi*p)
def easeout(p): p=min(max(p,0),1); return 1-(1-p)**3
def easein(p): p=min(max(p,0),1); return p**2.2
_c={}
def load(i):
    if i not in _c:
        im=cv2.imread(path_of(i))
        if im is None: im=cv2.cvtColor(np.array(Image.open(path_of(i)).convert('RGB')),cv2.COLOR_RGB2BGR)
        _c[i]=cv2.cvtColor(im,cv2.COLOR_BGR2RGB)
    return _c[i]
class Win:
    def __init__(s,i,ow,oh):
        im=load(i); h,w=im.shape[:2]; s.ow,s.oh=ow,oh; s.lowres=w<2600
        s.cover=max(ow/w,oh/h); s.pre=s.cover*(1.5 if s.lowres else 1.8); s.pre=min(s.pre,1.0) if not s.lowres else s.pre
        s.img=cv2.resize(im,None,fx=s.pre,fy=s.pre,interpolation=cv2.INTER_AREA if s.pre<1 else cv2.INTER_CUBIC); s.h,s.w=s.img.shape[:2]
        c=cv2.resize(im,None,fx=s.cover,fy=s.cover,interpolation=cv2.INTER_AREA if s.cover<1 else cv2.INTER_CUBIC)
        y0=max((c.shape[0]-oh)//2,0); x0=max((c.shape[1]-ow)//2,0); c=c[y0:y0+oh,x0:x0+ow]
        s.bg=cv2.GaussianBlur(c,(0,0),22).astype(np.float32)*0.55; s.zfit=(ow/w)/s.cover
        s.zmax=1.0+(0.15 if s.lowres else 0.5)
    def render(s,z,fx,fy):
        if s.lowres and z>1: z=1+(z-1)*0.45
        sc=s.cover*z/s.pre; iw,ih=s.w*sc,s.h*sc
        if iw>=s.ow: x0=min(max(fx*s.w-s.ow/sc/2,0),s.w-s.ow/sc); tx=-x0*sc
        else: tx=(s.ow-iw)/2
        if ih>=s.oh: y0=min(max(fy*s.h-s.oh/sc/2,0),s.h-s.oh/sc); ty=-y0*sc
        else: ty=(s.oh-ih)/2
        M=np.array([[sc,0,tx],[0,sc,ty]],np.float32)
        fr=cv2.warpAffine(s.img,M,(s.ow,s.oh),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
        if iw<s.ow or ih<s.oh:
            m=cv2.warpAffine(np.full((s.h,s.w),255,np.uint8),M,(s.ow,s.oh),flags=cv2.INTER_LINEAR)
            a=(m.astype(np.float32)/255.0)[...,None]; return fr.astype(np.float32)*a+s.bg*(1-a)
        return fr.astype(np.float32)
class Single:
    def __init__(s,i,n,z0,z1,fx0,fx1,fy0,fy1,pulse=False,fpb=20):
        s.n=n; s.w=Win(i,W,H); s.pulse=pulse; s.fpb=fpb
        if z1=='fit': z1=s.w.zfit
        if z0=='fit': z0=s.w.zfit
        s.p=(z0,z1,fx0,fx1,fy0,fy1)
    def frame(s,f):
        z0,z1,fx0,fx1,fy0,fy1=s.p; t=f/max(s.n-1,1); p=easeout(t) if z1<z0 else ease(t)
        z=z0+(z1-z0)*p; fx=fx0+(fx1-fx0)*p; fy=fy0+(fy1-fy0)*p
        if s.pulse: z*=1+0.018*math.exp(-((f%s.fpb)/s.fpb)*7)
        return s.w.render(z,fx,fy)
def shift(img,dx):
    if dx==0: return img
    o=np.full_like(img,(14,24,32))
    if dx>0: o[:,dx:]=img[:,:W-dx]
    else: o[:,:W+dx]=img[:,-dx:]
    return o
F='/usr/share/fonts/truetype/'
fS=lambda n,sz: ImageFont.truetype(F+n,sz)
serif=fS('liberation/LiberationSerif-Regular.ttf',92); serifI=fS('liberation/LiberationSerif-Italic.ttf',92)
sans=fS('dejavu/DejaVuSans-Bold.ttf',32); sans2=fS('dejavu/DejaVuSans.ttf',40); sansB=fS('dejavu/DejaVuSans-Bold.ttf',46); sansL=fS('dejavu/DejaVuSans-Bold.ttf',28)
CREAM=(243,239,232,255); CORAL=(240,132,106,255); TEAL=(127,211,207,255)
def spaced(d,xy,txt,font,fill,sp=7,anchor='l'):
    x,y=xy; widths=[d.textlength(c,font=font)+sp for c in txt]; tw=sum(widths)-sp
    if anchor=='m': x=x-tw/2
    for c,wd in zip(txt,widths): d.text((x,y),c,font=font,fill=fill); x+=wd
_lab={}
def LABEL(txt):
    if txt not in _lab:
        im=Image.new('RGBA',(W,60),(0,0,0,0)); d=ImageDraw.Draw(im); tw=sum(d.textlength(c,font=sansL)+5 for c in txt)
        d.rectangle((36,6,36+tw+36,54),fill=(10,26,36,200)); spaced(d,(54,12),txt,sansL,CREAM,sp=5); _lab[txt]=np.array(im).astype(np.float32)
    return _lab[txt]
def comp(base,lay,a,y=0):
    h=lay.shape[0]; reg=base[y:y+h]; al=lay[...,3:4]/255.0*a; base=base.copy(); base[y:y+h]=reg*(1-al)+lay[...,:3]*al; return base
def layer(fn):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); fn(d); return np.array(im).astype(np.float32)
class Stack:
    def __init__(s,n,top,bot,labels):
        s.n=n; s.ph=(H-8)//2; s.top=(Win(top[0],W,s.ph),)+top[1:]; s.bot=(Win(bot[0],W,s.ph),)+bot[1:]; s.labels=labels
    def panel(s,spec,f):
        w,z0,z1,fx0,fx1,fy=spec; p=ease(f/max(s.n-1,1)); return w.render(z0+(z1-z0)*p,fx0+(fx1-fx0)*p,fy)
    def frame(s,f):
        out=np.full((H,W,3),(14,24,32),np.float32); a=easeout(f/10)
        t=s.panel(s.top,f); b=s.panel(s.bot,f); dx=int((1-a)*-W); dx2=int((1-a)*W)
        out[0:s.ph]=shift(t,dx); out[H-s.ph:H]=shift(b,dx2)
        for k,(y,lab) in enumerate([(s.ph-70,s.labels[0]),(H-70,s.labels[1])]):
            la=ease((f-8-k*4)/8)
            if la>0 and lab: out=comp(out,LABEL(lab),la,y)
        return out
def blurh(img,k): return cv2.blur(img,(k,1)) if k>1 else img
def zoomc(img,s):
    cx,cy=W/2,H/2; M=np.array([[s,0,cx-cx*s],[0,s,cy-cy*s]],np.float32); return cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def transition(ty,a,b,m):
    m=min(max(m,0),1)
    if ty in('cut','flash'): return a if m<0.5 else b
    if ty=='dis': e=ease(m); return a*(1-e)+b*e
    if ty in('whip','whip-r'):
        d=1 if ty=='whip' else -1; off=min(max(int(ease(m)*W),0),W); o=np.empty_like(a)
        if d==1: o[:,:W-off]=a[:,off:]; o[:,W-off:]=b[:,:off]
        else: o[:,off:]=a[:,:W-off]; o[:,:off]=b[:,W-off:]
        return blurh(o,int(8+70*math.sin(math.pi*m)))
    if ty=='zoom':
        if m<0.5: return zoomc(a,1+0.35*easein(m*2))
        return zoomc(b,1.28-0.28*easeout((m-0.5)*2))
    return b
def build(cfg):
    bpm=cfg['bpm']; fpb=round(1800/bpm); B=cfg['beats']; total=B*fpb
    sec=lambda s: max(1,round(s*30/fpb))
    imgs=cfg['images']; labels=cfg.get('labels',['',''])
    hook_beats=sec(3.0); end_beats=sec(4.0); S=[]; TR=[]
    if cfg.get('opener'):
        S.append(Single(cfg['opener'],sec(2.0),1.45,1.85,0.775,0.775,0.60,0.56,fpb=fpb)); TR.append('dis')
    S.append(Single(imgs[0],hook_beats*fpb,1.75,1.0,0.43,0.54,0.60,0.50,fpb=fpb)); hook_idx=len(S)-1
    seq=[('push',1.4),('stack',1.4),('fit',2.0),('quick',0.7),('quick',0.7),('pull',1.4),('stack',2.0),('tilt',1.4),('push',1.4),('stack',1.4),('quick',0.7),('pull',1.4),('fit',2.0),('tilt',1.4)]
    trs=['cut','whip','zoom','cut','cut','flash','dis','cut','whip-r','cut','cut','dis','zoom','cut']
    used=sum(x.n for x in S)//fpb if False else 0
    frames_left=total-sum(x.n for x in S)-end_beats*fpb
    ii=1; k=0; flip=1; TR.append('dis' if cfg.get('opener') else 'cut')
    TR=[t for t in TR]  # transition after shot idx
    # TR list: after each shot
    TRl=['dis'] if cfg.get('opener') else []
    TRl.append('cut')
    while frames_left>0:
        ty,sc=seq[k%len(seq)]; n=sec(sc)*fpb
        if n>frames_left or frames_left-n<sec(0.7)*fpb and frames_left-n>0: n=frames_left
        pick=lambda: imgs[(ii)%len(imgs)]
        if frames_left-n<=0 and ty not in('fit',): ty='fit' if n>=sec(1.4)*fpb else 'pull'
        if ty=='stack':
            a=imgs[ii%len(imgs)]; b=imgs[(ii+1)%len(imgs)]; ii+=2
            S.append(Stack(n,(a,1.0,1.12,0.42,0.52,0.5),(b,1.12,1.0,0.60,0.46,0.5),[labels[0],labels[1]]))
        else:
            i_=imgs[ii%len(imgs)]; ii+=1; fx0=0.5-0.09*flip; fx1=0.5+0.09*flip; flip=-flip
            if ty=='push': S.append(Single(i_,n,1.0,1.28,fx0,fx1,0.5,0.5,pulse=(k%2==0),fpb=fpb))
            elif ty=='pull': S.append(Single(i_,n,1.32,1.0,fx1,fx0,0.5,0.5,fpb=fpb))
            elif ty=='quick': S.append(Single(i_,n,1.0 if k%2 else 1.3,1.28 if k%2 else 1.0,fx0,fx1,0.5,0.5,fpb=fpb))
            elif ty=='tilt': S.append(Single(i_,n,1.34,1.34,0.5,0.5,0.72 if flip>0 else 0.30,0.32 if flip>0 else 0.70,fpb=fpb))
            elif ty=='fit': S.append(Single(i_,n,1.3,'fit',0.5,0.5,0.5,0.5,fpb=fpb))
        frames_left-=n; TRl.append(trs[k%len(trs)]); k+=1
    return S,TRl,total,fpb,end_beats
def render(cfg,out):
    S,TR,total,fpb,end_beats=build(cfg)
    starts=[];t=0
    for sh in S: starts.append(t); t+=sh.n
    END_START=t; assert END_START+end_beats*fpb==total,(END_START,end_beats,fpb,total)
    hl=cfg['hook']
    def hookA(d):
        spaced(d,(W/2,270),'HOTEL & INTERIOR PHOTOGRAPHY',sans,CREAM,sp=6,anchor='m'); d.line((W/2-60,325,W/2+60,325),fill=CORAL,width=3)
        d.text((90,1010),"Guests don't",font=serif,fill=CREAM); d.text((90,1115),"book rooms.",font=serif,fill=CREAM)
    def hookB(d):
        d.text((90,1240),"They book ",font=serif,fill=CREAM); d.text((90+d.textlength("They book ",font=serif),1240),"photos.",font=serifI,fill=CORAL)
    HOOKA=layer(hookA); HOOKB=layer(hookB)
    CAPS=[(cfg['cap'][k][0],cfg['cap'][k][1],layer(lambda d,t=cfg['cap'][k][2]: (d.text((W/2+3,1442+3),t,font=serif,fill=(0,0,0,150),anchor='mm'), d.text((W/2,1442),t,font=serif,fill=CREAM,anchor='mm')))) for k in range(len(cfg['cap']))]
    def endcard(d):
        cx=W/2; d.text((cx,720),'Hitesh Chawla',font=serif,fill=CREAM,anchor='mm'); spaced(d,(cx,830),'HOTEL & INTERIOR PHOTOGRAPHER',sans,TEAL,sp=5,anchor='m')
        d.line((cx-70,905,cx+70,905),fill=CORAL,width=3); d.text((cx,990),'@hiteshchawla.interiors',font=sansB,fill=CREAM,anchor='mm')
        d.text((cx,1090),'GET A FIXED QUOTE',font=sansB,fill=TEAL,anchor='mm'); d.text((cx,1160),'Send your listing link in DM',font=sans2,fill=(225,228,230,255),anchor='mm')
    END=layer(endcard)
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); r=np.sqrt(((xx-W/2)/(W/2))**2+((yy-H/2)/(H/2))**2)
    VIG=(1-0.20*np.clip(r-0.55,0,1)**1.6)[...,None].astype(np.float32); SH=np.clip((yy-980)/600,0,1)[...,None]*0.55
    eb=load(imgs0:=cfg['images'][0]); s0=max(W/eb.shape[1],H/eb.shape[0]); eb=cv2.resize(eb,None,fx=s0,fy=s0,interpolation=cv2.INTER_AREA if s0<1 else cv2.INTER_CUBIC)
    x0=max((eb.shape[1]-W)//2,0); y0=max((eb.shape[0]-H)//2,0); eb=eb[y0:y0+H,x0:x0+W]
    EB=cv2.GaussianBlur(eb,(0,0),18).astype(np.float32)*0.22+np.array([10,26,36],np.float32)*0.78
    hook_i=1 if cfg.get('opener') else 0; hook_start=starts[hook_i]; hook_n=S[hook_i].n
    ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
    HALF=3
    for f in range(total):
        if f>=END_START:
            k=f-END_START; fr=EB.copy(); fr=comp(fr,END,ease((k-4)/14))
            if k<10: last=S[-1].frame(S[-1].n-1)*VIG; m=ease(k/10); fr=fr*m+last*(1-m)
        else:
            i=max(j for j in range(len(S)) if starts[j]<=f); lf=f-starts[i]; sh=S[i]; fr=sh.frame(lf)*VIG
            if i+1<len(S) and lf>=sh.n-HALF: fr=transition(TR[i],fr,S[i+1].frame(0)*VIG,(lf-(sh.n-HALF)+1)/(2*HALF+1))
            if i>0 and lf<HALF: fr=transition(TR[i-1],S[i-1].frame(S[i-1].n-1)*VIG,fr,(lf+HALF+1)/(2*HALF+1))
            if i>0 and TR[i-1]=='flash' and lf<6: fr=fr+(255-fr)*0.55*(1-lf/6)
            if cfg.get('opener') and i==0: fr=fr*np.array([1.05,1.0,0.93],np.float32)
            g=f-hook_start
            if 0<=g<hook_n+25:
                fo=(1-ease((g-(hook_n+8))/12)); aA=ease((g-9)/8)*fo; aB=ease((g-57)/8)*fo
                fr=fr*(1-SH*max(aA,aB)*0.9); fr=comp(fr,HOOKA,aA); fr=comp(fr,HOOKB,aB)
            for (c0,c1,LY) in CAPS:
                t=f/30.0
                if c0-0.05<=t<=c1+0.1:
                    ac=ease((t-c0)/0.2)*(1-ease((t-(c1-0.15))/0.25))
                    fr=fr*(1-SH*ac*0.5); fr=comp(fr,LY,ac)
        ff.stdin.write(np.clip(fr,0,255).astype(np.uint8).tobytes())
    ff.stdin.close(); ff.wait()
if __name__=='__main__':
    cfg=json.load(open(sys.argv[1])); render(cfg,sys.argv[2]); print('done',sys.argv[2])
