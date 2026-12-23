"""Swap whole sentences inside their own slots, so every other line keeps its time (and the rendered picture stays valid).
slots: (slot from, slot to, donor file, donor from, donor to, onset in the film). The slot's silence is rebuilt around the new sentence."""
import subprocess,numpy as np,sys
S=44100; D='explainers/dubs/'
pcm=lambda p:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(S),'-f','f32le','-'],capture_output=True).stdout,np.float32)
lev=lambda x:20*np.log10(np.sqrt((x[np.abs(x)>.02]**2).mean()))
def edges(x,thr=.006):                       # where the voice really starts and stops
    e=np.sqrt(np.convolve(x**2,np.ones(441)/441,'same')); k=np.where(e>thr)[0]; return k[0]/S,k[-1]/S
def build(out,slots,src=D+'9005.mp3'):
    x=pcm(src).copy(); shift=0
    for a,b,f,c,d,on in slots:
        s=pcm(D+f+'.mp3')[int(c*S):int(d*S)].copy(); g=lev(x[int((a+shift)*S):int((b+shift)*S)])-lev(s); g=max(-3,min(3,g)); s*=10**(g/20); e0,e1=edges(s)
        i0=max(0,int((e0-.05)*S)); s=s[i0:int((e1+.09)*S)]; n=int(.02*S); s[:n]*=np.linspace(0,1,n); s[-n:]*=np.linspace(1,0,n); lead=on-.05-a; room=b-a-lead-len(s)/S
        print(f,'gain',round(g,1),'voice',round(e1-e0,2),'silence before',round(lead,2),'after',round(room,2)); extra=0
        if room<0.06: extra=.12-room
        z=np.zeros(int((b-a+extra)*S),np.float32); k=int(lead*S); z[k:k+len(s)]=s[:len(z)-k]; x=np.concatenate([x[:int((a+shift)*S)],z,x[int((b+shift)*S):]]); shift+=extra
    print(out,'shift',round(shift,2),'dur',round(len(x)/S,2)); subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(S),'-ac','1','-i','-','-b:a','192k',out],input=np.clip(x,-.99,.99).tobytes())
if __name__=='__main__':
    x=pcm(D+'9005.mp3'); e=np.sqrt(np.convolve(x**2,np.ones(882)/882,'same'))
    def quiet(a,b): t=np.arange(a,b,.01); r=[e[int(q*S)] for q in t]; m=[round(float(q),2) for q,v in zip(t,r) if v<.006]; return (m[0],m[-1]) if m else None
    for n,a,b in (('4|5',12.7,13.3),('5|6',17.9,18.6),('14|15',52.0,52.6),('15|16',56.6,57.4),('18|19',69.3,69.9),('end',70.9,71.46)): print(n,quiet(a,b))
