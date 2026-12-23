import subprocess,numpy as np,json
def pcm(i): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'explainers/dubs/{i}.mp3','-ac','1','-ar','44100','-f','s16le','-'],capture_output=True).stdout,np.int16).astype(np.float32)/32768
src={i:pcm(i) for i in ('9005a','9005b','9005fb','9005ga')}
lev=lambda x:20*np.log10(np.sqrt((x[np.abs(x)>.01]**2).mean()))
w=json.load(open('out/stt/9005a.json')); W=[x for s in w for x in s['w']]
def q(i,t0,t1):     # the quietest 60 ms between t0 and t1
    x=src[i]; best=min(np.arange(t0,t1-.06,.01),key=lambda t:(x[int(t*44100):int((t+.06)*44100)]**2).sum()); return best+.03
st=lambda word,n=0:[x for x in W if x[0].strip(' ,.?!')==word][n]
seg=[('9005fb',0,q('9005fb',7.75,8.2),0),('9005a',q('9005a',7.73,8.1),q('9005a',12.75,13.1),.3),('9005b',q('9005b',12.62,12.92),q('9005b',18.24,18.64),0)]
e=[q('9005a',18.47,18.88),q('9005a',26.9,27.35),q('9005a',42.63,42.95)]
seg+=[('9005a',e[0],e[1],.2),('9005a',e[1],e[2],.3),('9005fb',q('9005fb',7.76,8.2),q('9005fb',12.29,12.86),.15)]
bite=q('9005a',49.51,49.85); moral=st('גם')[1]; print('moral at',moral)
g=[r for r in ((57.49,57.97),(60.0,60.36),(61.33,61.56)) if r[0]<moral+.6][-1]; mc=q('9005a',*g); print('moral cut',mc)
seg+=[('9005a',q('9005a',46.73,47.05),bite,.35),('9005a',bite,mc,.4),('9005a',mc,q('9005a',71.34,71.62),.15),('9005ga',q('9005ga',1.67,1.94),q('9005ga',3.44,3.7),.3)]
ref=lev(src['9005a']); out=[]
for i,a,b,gap in seg:
    x=src[i][int(a*44100):int(b*44100)].copy()*10**((ref-lev(src[i]))/20); n=int(.012*44100); x[:n]*=np.linspace(0,1,n); x[-n:]*=np.linspace(1,0,n); out+=[x,np.zeros(int(gap*44100),np.float32)]; print(i,round(a,2),round(b,2),gap)
y=np.concatenate(out); print('peak',abs(y).max(),'dur',len(y)/44100); y=np.clip(y,-.99,.99)
subprocess.run(['ffmpeg','-y','-v','error','-f','s16le','-ar','44100','-ac','1','-i','-','-b:a','192k','explainers/dubs/9005.mp3'],input=(y*32767).astype(np.int16).tobytes())
