"""take + the last line from 9005ga (MESHALIM), nothing else touched: python3 explainers/fable_join.py <take> <cut> <out>"""
import sys,subprocess,numpy as np
S=44100; pcm=lambda i:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'explainers/dubs/{i}.mp3','-ac','1','-ar',str(S),'-f','f32le','-'],capture_output=True).stdout,np.float32)
lev=lambda x:20*np.log10(np.sqrt((x[np.abs(x)>.01]**2).mean())); x=pcm(sys.argv[1]); g=pcm('9005ga')
q=lambda x,a,b:min(np.arange(a,b-.06,.01),key=lambda t:(x[int(t*S):int((t+.06)*S)]**2).sum())+.03
c=float(sys.argv[2]); cut=q(x,c-.45,c+.05); a,b=q(g,1.67,1.94),q(g,3.44,3.7); t=g[int(a*S):int(b*S)]*10**((lev(x[int(c*S):])-lev(g))/20); h=x[:int(cut*S)].copy(); n=int(.012*S)
for v in (h,t): v[-n:]*=np.linspace(1,0,n)
t[:n]*=np.linspace(0,1,n); y=np.concatenate([h,np.zeros(int(.12*S),np.float32),t]); print('cut',cut,'dur',len(y)/S,'peak',abs(y).max())
subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(S),'-ac','1','-i','-','-b:a','192k',sys.argv[3]],input=np.clip(y,-.99,.99).astype(np.float32).tobytes())
