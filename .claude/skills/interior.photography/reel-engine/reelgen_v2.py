import sys,json
sys.argv_backup=sys.argv
from reelgen_vo import *
import os
FD=os.path.join(os.path.dirname(os.path.abspath(__file__)),'fonts')+'/'
IN='/usr/share/fonts/opentype/inter/'
def FT(p,s): return ImageFont.truetype(p,s)
INK=(10,26,36); CREAMc=(247,243,235); MARK=(255,159,133); TEALc=(127,211,207); CORALc=(240,110,80)
def mk(w,h,fn):
    im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im); fn(d); return np.array(im).astype(np.float32)
def put(fr,lay,x,y,a):
    if a<=0.003: return fr
    h,w=lay.shape[:2]; x=int(round(x)); y=int(round(y))
    x0=max(x,0); y0=max(y,0); x1=min(x+w,W); y1=min(y+h,H)
    if x1<=x0 or y1<=y0: return fr
    sub=lay[y0-y:y1-y, x0-x:x1-x]; al=sub[...,3:4]/255.0*a
    fr[y0:y1,x0:x1]=fr[y0:y1,x0:x1]*(1-al)+sub[...,:3]*al
    return fr
def tl(d,xy,t,f,fill,sp=0):
    if sp==0: d.text(xy,t,font=f,fill=fill); return d.textlength(t,font=f)
    x,y=xy
    for c in t: d.text((x,y),c,font=f,fill=fill); x+=d.textlength(c,font=f)+sp
    return x-xy[0]
def plain(text,font,fill,pad=14):
    tmp=ImageDraw.Draw(Image.new('RGBA',(10,10))); w=int(tmp.textlength(text,font=font))+2*pad; h=int(font.size*1.45)
    return mk(w,h,lambda d:(d.text((pad+3,pad//2+4),text,font=font,fill=(0,0,0,110)),d.text((pad,pad//2),text,font=font,fill=fill)))
def marker(text,font,fill=INK,bar=MARK,padx=26,h=None):
    tmp=ImageDraw.Draw(Image.new('RGBA',(10,10))); tw=int(tmp.textlength(text,font=font)); w=tw+2*padx; h=h or int(font.size*1.22)
    def fn(d):
        d.rounded_rectangle((0,0,w,h),radius=int(h*0.18),fill=bar+(255,)); d.text((padx,int(h*0.5)),text,font=font,fill=fill,anchor='lm')
    return mk(w+2,h+2,fn)
def wipe(lay,p):
    out=lay.copy(); w=out.shape[1]; cut=int(w*min(max(p,0),1)); out[:,cut:,3]=0; return out
def pill(text,font,fg,bg=None,line=None,padx=30,h=70):
    tmp=ImageDraw.Draw(Image.new('RGBA',(10,10))); tw=int(sum(tmp.textlength(c,font=font)+3 for c in text)); w=tw+2*padx
    def fn(d):
        d.rounded_rectangle((1,1,w-1,h-1),radius=h//2,fill=(bg+(255,)) if bg else None,outline=(line+(255,)) if line else None,width=3)
        tl(d,(padx,h//2-font.size*0.62),text,font,fg+(255,),sp=3)
    return mk(w+2,h+2,fn)
SER=FT(FD+'SourceSerifPro-Semibold.ttf',100); SERI=FT(FD+'SourceSerifPro-SemiboldIt.ttf',150)
SERB=FT(FD+'SourceSerifPro-Semibold.ttf',128); SERBI=FT(FD+'SourceSerifPro-SemiboldIt.ttf',128)
IXB=FT(IN+'Inter-ExtraBold.otf',46); ISB=FT(IN+'Inter-SemiBold.otf',26); ISB2=FT(IN+'Inter-SemiBold.otf',38); IMD=FT(IN+'Inter-Medium.otf',40)
def render2(cfg,out):
    S,TR,total,fpb,end_beats=build(cfg)
    starts=[];t=0
    for sh in S: starts.append(t); t+=sh.n
    END_START=t; assert END_START+end_beats*fpb==total
    # ---- static elements
    brand=mk(900,60,lambda d:(d.rectangle((0,12,10,38),fill=CORALc+(255,)),tl(d,(26,8),'HOTEL & INTERIOR PHOTOGRAPHY',ISB,CREAMc+(255,),sp=6)))
    h1=plain(cfg['h1'][0],SER,CREAMc+(255,)); h2=marker(cfg['h1'][1],SERI,padx=30,h=178); h3=plain(cfg['h1'][2],SER,CREAMc+(255,))
    caps=[]
    for c0,c1,a,b,sub in cfg['cap']:
        parts=[]
        if a: parts.append(plain(a+' ',SERB,CREAMc+(255,)))
        parts.append(marker(b,SERBI,padx=24,h=150))
        wtot=sum(p.shape[1] for p in parts)
        RH=max(p.shape[0] for p in parts)+6; row=np.zeros((RH,wtot+10,4),np.float32); x=0
        for p in parts:
            hh=p.shape[0]; row[(RH-hh)//2:(RH-hh)//2+hh,x:x+p.shape[1]]=p; x+=p.shape[1]
        if row.shape[1]>930:
            sc_=930/row.shape[1]; row=cv2.resize(row,None,fx=sc_,fy=sc_,interpolation=cv2.INTER_AREA)
        chips=[pill(s,ISB,CREAMc,line=(200,205,208)) for s in sub]
        caps.append((c0,c1,row,chips))
    # end card
    ph=Image.open(os.environ.get('HITESH_IMG','/home/user/thenaturalangle/interiors/img/hitesh.webp')).convert('RGBA'); ph=Image.alpha_composite(Image.new('RGBA',ph.size,(30,66,82,255)),ph).convert('RGB'); s=ph.size[0]; ph=ph.crop((0,int(s*0.02),s,int(s*0.02)+s)).resize((300,300),Image.LANCZOS)
    mask=Image.new('L',(300,300),0); ImageDraw.Draw(mask).ellipse((0,0,299,299),fill=255)
    ring=Image.new('RGBA',(320,320),(0,0,0,0)); ImageDraw.Draw(ring).ellipse((0,0,319,319),fill=CORALc+(255,)); ring.paste(ph,(10,10),mask)
    RING=np.array(ring).astype(np.float32)
    nm=plain('Hitesh Chawla',FT(FD+'SourceSerifPro-Semibold.ttf',96),CREAMc+(255,))
    sb=mk(900,50,lambda d:tl(d,(0,6),'HOTEL & INTERIOR PHOTOGRAPHER',ISB,TEALc+(255,),sp=6))
    sbw=int(sum(ImageDraw.Draw(Image.new('RGBA',(5,5))).textlength(c,font=ISB)+6 for c in 'HOTEL & INTERIOR PHOTOGRAPHER'))
    btn=mk(780,128,lambda d:(d.rounded_rectangle((0,0,779,127),radius=64,fill=MARK+(255,)),d.text((390,64),cfg.get('btn','GET A FIXED QUOTE'),font=IXB,fill=INK+(255,),anchor='mm')))
    t1=plain(cfg['end'][0],IMD,CREAMc+(255,)); t2=plain(cfg['end'][1],IMD,(190,205,212,255))
    echips=[pill(s_,ISB,CREAMc,line=TEALc) for s_ in cfg['end_chips']]
    hd=plain('@hiteshchawla.interiors',ISB2,TEALc+(255,))
    def cx(l): return (W-l.shape[1])/2
    # ---- backgrounds
    yy=np.arange(H,dtype=np.float32)[:,None,None]; SCR=(np.clip((yy-700)/760,0,1)**1.25*0.74)
    xx,yy2=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32)); r=np.sqrt(((xx-W/2)/(W/2))**2+((yy2-H/2)/(H/2))**2)
    VIG=(1-0.20*np.clip(r-0.55,0,1)**1.6)[...,None].astype(np.float32)
    eb=load(cfg['images'][0]); s0=max(W/eb.shape[1],H/eb.shape[0]); eb=cv2.resize(eb,None,fx=s0,fy=s0,interpolation=cv2.INTER_AREA if s0<1 else cv2.INTER_CUBIC)
    x0=max((eb.shape[1]-W)//2,0); y0=max((eb.shape[0]-H)//2,0); eb=eb[y0:y0+H,x0:x0+W]
    EB=cv2.GaussianBlur(eb,(0,0),18).astype(np.float32)*0.22+np.array([10,26,36],np.float32)*0.78
    hook_start=starts[0]; hook_n=S[0].n
    H0=cfg['hook_t']  # (t_l1,t_l2,t_l3,t_out)
    ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
    HALF=3
    for f in range(total):
        tt=f/30.0
        if f>=END_START:
            k=(f-END_START)/30.0; fr=EB.copy()
            if f-END_START<10: last=S[-1].frame(S[-1].n-1)*VIG; m=ease((f-END_START)/10); fr=fr*m+last*(1-m)
            fr=put(fr,RING,(W-320)/2,390+30*(1-easeout(k/0.5)),easeout(k/0.4))
            fr=put(fr,nm,cx(nm),740+24*(1-easeout((k-0.15)/0.4)),easeout((k-0.15)/0.4))
            fr=put(fr,sb,(W-sbw)/2,860+16*(1-easeout((k-0.3)/0.4)),easeout((k-0.3)/0.4))
            bs=0.92+0.08*easeout((k-0.5)/0.35); bl=btn if bs>=1 else cv2.resize(btn,None,fx=bs,fy=bs,interpolation=cv2.INTER_AREA)
            fr=put(fr,bl,(W-bl.shape[1])/2,990+(btn.shape[0]-bl.shape[0])/2,easeout((k-0.5)/0.3))
            fr=put(fr,t1,cx(t1),1160+16*(1-easeout((k-0.75)/0.4)),easeout((k-0.75)/0.4))
            fr=put(fr,t2,cx(t2),1218+16*(1-easeout((k-0.85)/0.4)),easeout((k-0.85)/0.4))
            totw=sum(c.shape[1] for c in echips)+24*(len(echips)-1); xs=(W-totw)/2
            for ci,c in enumerate(echips):
                fr=put(fr,c,xs,1340+14*(1-easeout((k-1.0-ci*0.12)/0.35)),easeout((k-1.0-ci*0.12)/0.35)); xs+=c.shape[1]+24
            fr=put(fr,hd,cx(hd),1480,easeout((k-1.4)/0.4))
        else:
            i=max(j for j in range(len(S)) if starts[j]<=f); lf=f-starts[i]; sh=S[i]; fr=sh.frame(lf)*VIG
            if i+1<len(S) and lf>=sh.n-HALF: fr=transition(TR[i],fr,S[i+1].frame(0)*VIG,(lf-(sh.n-HALF)+1)/(2*HALF+1))
            if i>0 and lf<HALF: fr=transition(TR[i-1],S[i-1].frame(S[i-1].n-1)*VIG,fr,(lf+HALF+1)/(2*HALF+1))
            if i>0 and TR[i-1]=='flash' and lf<6: fr=fr+(255-fr)*0.55*(1-lf/6)
            # scrim only while text is on
            sa=ease((tt-0.15)/0.4)*(1-ease((tt-(H0[3]+0.1))/0.35))
            for c0,c1,row,chips in caps: sa=max(sa,ease((tt-(c0-0.1))/0.25)*(1-ease((tt-(c1-0.1))/0.25)))
            if sa>0: fr=fr*(1-SCR*sa)
            # hook
            fo=1-ease((tt-H0[3])/0.3)
            if fo>0:
                fr=put(fr,brand,72,250,ease((tt-0.15)/0.3)*fo)
                a1=easeout((tt-H0[0])/0.35); fr=put(fr,h1,60,945+34*(1-a1),a1*fo)
                a2=easeout((tt-H0[1])/0.3); fr=put(fr,wipe(h2,easeout((tt-H0[1])/0.32)),72,1120+10*(1-a2),min(1,a2*3)*fo)
                a3=easeout((tt-H0[2])/0.35); fr=put(fr,h3,60,1330+34*(1-a3),a3*fo)
            # captions
            for ci,(c0,c1,row,chips) in enumerate(caps):
                if c0-0.05<=tt<=c1+0.4:
                    ain=easeout((tt-c0)/0.28); aout=1-ease((tt-c1)/0.25)
                    a=ain*aout; y=1180+40*(1-ain)
                    cnt=mk(300,48,lambda d,ci=ci:tl(d,(0,4),f'0{ci+1}  /  0{len(caps)}',ISB,TEALc+(255,),sp=5))
                    fr=put(fr,cnt,72,y-50,a)
                    fr=wipe_put(fr,row,64,y,a,easeout((tt-c0-0.08)/0.3)) if False else put(fr,row,64,y,a)
                    xs=72
                    for ch in chips: fr=put(fr,ch,xs,y+row.shape[0]+8+10*(1-ain),a); xs+=ch.shape[1]+16
        ff.stdin.write(np.clip(fr,0,255).astype(np.uint8).tobytes())
    ff.stdin.close(); ff.wait()
if __name__=='__main__':
    cfg=json.load(open(sys.argv[1])); render2(cfg,sys.argv[2]); print('done',sys.argv[2])
