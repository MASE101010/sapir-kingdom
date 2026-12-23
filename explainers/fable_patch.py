"""Swap one phrase of a take at its own pauses: patch.py <take> <a0> <a1> <b0> <b1> <donor> <c0> <c1> <d0> <d1> <out>
the cut in/out of each file is the quietest 60 ms inside its window"""
import sys,subprocess,numpy as np
S=44100; A=sys.argv; pcm=lambda p:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(S),'-f','f32le','-'],capture_output=True).stdout,np.float32)
q=lambda x,a,b:min(np.arange(a,b-.06,.005),key=lambda t:(x[int(t*S):int((t+.06)*S)]**2).sum())+.03
lev=lambda x:20*np.log10(np.sqrt((x[np.abs(x)>.02]**2).mean()))
def f0(x):
    r=[]
    for k in range(0,len(x)-2048,1024):
        s=x[k:k+2048]; 
        if np.sqrt((s**2).mean())<.03: continue
        s=s-s.mean(); c=np.correlate(s,s,'full')[2047:]; l=np.argmax(c[S//350:S//75])+S//350
        if c[l]>.5*c[0]: r.append(S/l)
    return round(float(np.median(r)))
x,d=pcm(A[1]),pcm(A[6]); a,b=q(x,float(A[2]),float(A[3])),q(x,float(A[4]),float(A[5])); c,e=q(d,float(A[7]),float(A[8])),q(d,float(A[9]),float(A[10]))
old,new=x[int(a*S):int(b*S)],d[int(c*S):int(e*S)].copy(); g=lev(old)-lev(new); new*=10**(g/20); n=int(.012*S); h,t=x[:int(a*S)].copy(),x[int(b*S):].copy()
for v in (h,new): v[-n:]*=np.linspace(1,0,n)
for v in (new,t): v[:n]*=np.linspace(0,1,n)
db=lambda x,t:round(20*np.log10(np.sqrt((x[int((t-.03)*S):int((t+.03)*S)]**2).mean())+1e-9))
print('take',a,b,'donor',c,e,'gain',round(g,1),'cut levels',db(x,a),db(x,b),db(d,c),db(d,e),'f0 old/new/before',f0(old),f0(new),f0(x[int((a-3)*S):int(a*S)]),'len',round(len(old)/S,2),round(len(new)/S,2))
y=np.concatenate([h,new,t]); print('dur',len(y)/S,'peak',abs(y).max())
subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(S),'-ac','1','-i','-','-b:a','192k',A[11]],input=np.clip(y,-.99,.99).astype(np.float32).tobytes())
