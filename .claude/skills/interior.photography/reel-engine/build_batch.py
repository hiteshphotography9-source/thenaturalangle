import sys, json, os, subprocess, datetime
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
sys.path.insert(0, os.path.dirname(__file__))
import importlib; P=importlib.import_module(os.environ.get('PLAN_MODULE','plan_batch1')); globals().update({k:v for k,v in vars(P).items() if not k.startswith('_')})
SK=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','scripts','make_content.py')
START=datetime.date.fromisoformat(os.environ.get('BATCH_START','2026-12-11'))
def crop(img,cx=.5,cy=.5):
    w,h=Image.open(img).size; a=0.8
    if w/h>a:
        cw=a*h/w; x0=min(max(cx-cw/2,0),1-cw); return [round(x0,4),0,round(x0+cw,4),1]
    ch=w/(a*h); y0=min(max(cy-ch/2,0),1-ch); return [0,round(y0,4),1,round(y0+ch,4)]
def spec(i,d):
    date=(START+datetime.timedelta(days=i)).isoformat()
    ci,cx,title=d['cover'][:3]; cy=d['cover'][3] if len(d['cover'])>3 else .5
    slides=[dict(layout='cover',image=ci,crop=crop(ci,cx,cy),title=title)]
    for k,(im,cx_,cy_,lab,t) in enumerate(d['frames'],1):
        slides.append(dict(layout='mat',image=im,crop=crop(im,cx_,cy_),n=f'0{k}',label=lab,title=t))
    slides.append(dict(layout='close',thumbs=[dict(image=t,x=.4) for t in d['thumbs']],title='Your property,<br>framed <i>like this.</i>',
        body='Hotels, resorts, restaurants and offices.<br><b>Free photo audit:</b> send your listing link in DM.',line='Delhi NCR · Across India · Since 2016'))
    pi,pcx,pt=d['post'][:3]; pcy=d['post'][3] if len(d['post'])>3 else .5
    post=dict(layout='full',image=pi,crop=crop(pi,pcx,pcy),title=pt)
    cap=d['cap']+'\n\n'+CTA+'\n'+LOC+'\n\n'+d['tags']
    pcap=d['pcap']+'\n\n'+CTA+'\n'+LOC+'\n\n'+d['tags']
    return dict(theme=d['theme'],date=date,slides=slides,post=post,caption=cap,post_caption=pcap)
def reelcfg(i,d):
    r=d['reel']; bpm,st=TRK[r['track']]; beats=round(20*bpm/60)
    caps=[]; ts=[(3.7,5.2),(5.3,7.4),(7.5,9.6),(9.7,11.8),(11.9,13.9)]
    for (c0,c1),(a,b) in zip(ts,r['caps']): caps.append([c0,c1,a,b,[]])
    return dict(name=f'd{i+1}',track=r['track'],images=r['imgs'],labels=r['labels'],bpm=bpm,beats=beats,audio_start=st,h1=r['h1'],
      hook_t=[0.29,1.35,2.0,3.35],cap=caps,btn='FREE PHOTO AUDIT',end=['DM your listing link for a free photo audit','Delhi NCR, shooting across India since 2016'],
      end_chips=['HOTELS  ·  RESORTS  ·  RESTAURANTS','FREE PHOTO AUDIT'])
if __name__=='__main__':
    what=sys.argv[1]; idx=[int(x) for x in sys.argv[2:]] or range(14)
    for i in idx:
        d=DAYS[i]; od=os.path.join(os.environ['BATCH_OUT'],f'day{i+1:02d}'); os.makedirs(od,exist_ok=True)
        if what=='car':
            json.dump(spec(i,d),open(od+'/spec.json','w'),indent=1,ensure_ascii=False)
            subprocess.run(['python3','-I',SK,od+'/spec.json',od],check=True)
        if what=='cfg': json.dump(reelcfg(i,d),open(od+'/reel.json','w'),indent=1)
