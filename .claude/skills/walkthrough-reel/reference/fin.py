import cv2,numpy as np,subprocess
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from plan2 import *
W,H=1080,1920
def F(f,s,w):
    x=ImageFont.truetype(f'fonts/{f}.ttf',s);x.set_variation_by_axes([w]);return x
def txt(t,f,sp=0,pad=40):
    w=int(sum(f.getlength(c)+sp for c in t) if sp else f.getlength(t))+2*pad;h=int(f.size*1.5)+2*pad;a=Image.new('L',(w,h),0);d=ImageDraw.Draw(a);x=pad
    if sp:
        for c in t:d.text((x,pad),c,font=f,fill=255);x+=f.getlength(c)+sp
    else:d.text((pad,pad),t,font=f,fill=255)
    return np.asarray(a,np.float32)/255
COL=np.array([243,250,255],np.float32)
def comp(im,m,x,y,op=1,sh=.55):
    h,w=m.shape;x=int(round(x));y=int(round(y));x0,y0=max(0,x),max(0,y);x1,y1=min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0 or op<=0:return
    m=m[y0-y:y1-y,x0-x:x1-x]
    s=np.clip(cv2.GaussianBlur(m,(0,0),13)*1.5+cv2.GaussianBlur(m,(0,0),4)*.5,0,1)*sh*op;r=im[y0:y1,x0:x1].astype(np.float32);r=r*(1-s[...,None]);a=(m*op)[...,None];im[y0:y1,x0:x1]=np.clip(r*(1-a)+COL*a+.5,0,255)
out=lambda t:1-(1-min(max(t,0),1))**4
def rise(m,p,clipy):   # text rises from behind an invisible line
    k=int((1-p)*clipy);r=np.zeros_like(m)
    if k<m.shape[0]:r[k:]=m[:m.shape[0]-k] if k else m
    r[clipy:]=0;return r
big=F('CormorantGaramond',104,600);num=F('Montserrat',27,600)
order=['L1','E','G','I','K','L','N'];st={s[0]:(s[2],s[3]) for s in ST+VD}
lab=[]
for i,k in enumerate(order):
    a,b=st[k];a=8 if k=='L1' else a;t0=fr(a)+4;t1=fr({'L1':12,'E':28,'N':56}.get(k,b))-5
    lab.append((t0,t1,txt(LAB[k],big),txt(f'0{i+1}',num,3)))
hook=txt('Step inside.',F('CormorantGaramond',138,600));e1=txt('The Natural Angle',F('CormorantGaramond',128,600));e2=txt('PROPERTY PHOTOGRAPHY & FILM',F('Montserrat',31,500),7)
allS=sorted([(s[2],s[0]) for s in ST+VD]);N=fr(68)
e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-i','mix2.wav','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','fast','-crf','16','-maxrate','20M','-bufsize','32M','-profile:v','high','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart','GK2.mp4'],stdin=subprocess.PIPE)
i=0
for b0,nm in allS:
    c=cv2.VideoCapture(f's2/{nm}.mp4');cnt=0
    while 1:
        ok,im=c.read()
        if not ok:break
        cnt+=1
        for t0,t1,m,nn in lab:
            if t0<=i<t1:
                op=min(1,(t1-i)/5);p=out((i-t0)/14)
                comp(im,rise(m,p,178),84-40,1262,op);comp(im,nn,88-40,1190,op*min(1,(i-t0)/8))
                L=int(150*out((i-t0-3)/16));
                if L>1:im[1428:1431,90:90+L]=np.clip(im[1428:1431,90:90+L]*(1-op)+COL*op,0,255)
        if 6<=i<fr(7)-4:comp(im,rise(hook,out((i-6)/16),230),(W-hook.shape[1])/2,1180,min(1,(fr(7)-4-i)/6))
        s0=fr(63)
        if i>=s0:
            op=min(1,(i-s0)/12)*min(1,max(0,(N-3-i)/7));p=out((i-s0)/22)
            # soft darkening behind the brand
            g=.42*op;im=np.clip(im*(1-g),0,255).astype(np.uint8)
            comp(im,rise(e1,p,216),(W-e1.shape[1])/2,770,op,.4)
            L=int(60*out((i-s0-5)/18))
            if L:im[980:983,540-L:540+L]=np.clip(im[980:983,540-L:540+L]*(1-op)+COL*op,0,255)
            comp(im,e2,(W-e2.shape[1])/2+3,985,op*min(1,max(0,(i-s0-8)/14)),.4)
        e.stdin.write(im.tobytes());i+=1
    print(nm,b0,cnt,i,flush=True)
e.stdin.close();e.wait();print('total',i,N)
