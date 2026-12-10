import sys,json,subprocess,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import reelgen_v2 as G
from reelgen_vo import build
i=int(sys.argv[1]); od=os.path.join(os.environ['BATCH_OUT'],f'day{i:02d}')
cfg=json.load(open(od+'/reel.json'))
S,TR,total,fpb,end_beats=build(cfg)
starts=[];t=0
for sh in S: starts.append(t); t+=sh.n
end_t=t/30.0; dur=total/30.0
ev=[('impact',0.30),('impact',cfg['hook_t'][1]),('shutter',end_t+0.25)]
for k in range(1,len(S)):
    ty=TR[k-1]
    if ty in('whip','whip-r','zoom'): ev.append(('whoosh',max(starts[k]/30.0-0.12,0)))
    elif ty=='flash': ev.append(('shutter',starts[k]/30.0))
ev=[e for e in ev if e[1]<dur-0.3]
G.render2(cfg,od+'/v.mp4')
A=os.environ['AUDIO_DIR']+'/'
cmd=['ffmpeg','-y','-v','error','-i',od+'/v.mp4','-ss',str(cfg['audio_start']),'-t',str(dur),'-i',A+'t_%s.mp3'%cfg['track']]
for n,_ in ev: cmd+=['-i',A+f'{n}.mp3']
fc=[f'[1:a]afade=t=in:st=0:d=0.4,afade=t=out:st={dur-1.4:.2f}:d=1.4,loudnorm=I=-17:TP=-2:LRA=11,volume=0.8[m]']
lab=['[m]']
for k,(n,t) in enumerate(ev):
    vol={'impact':0.55,'whoosh':0.45,'shutter':0.5}[n]; ms=int(t*1000)
    fc.append(f'[{k+2}:a]adelay={ms}|{ms},volume={vol}[s{k}]'); lab.append(f'[s{k}]')
fc.append(''.join(lab)+f'amix=inputs={len(lab)}:normalize=0:duration=first,alimiter=limit=0.95[a]')
cmd+=['-filter_complex',';'.join(fc),'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-t',str(dur),od+f'/reel{i}.mp4']
subprocess.run(cmd,check=True); print('ok',i,len(ev),'sfx')
