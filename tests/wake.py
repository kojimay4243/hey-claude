import sys,os,numpy as np; H=os.path.dirname(__file__); sys.path[:0]=[H,H+'/..']
from rig import rd; from hey_claude import *; from livekit import rtc
cond,part=sys.argv[1],int(sys.argv[2]); asr=ASR(2); r=asr.r
def dec(x,front=0,back=.2):
    x=x*min(8,.6/max(1e-4,abs(x).max())); x=np.concatenate([np.zeros(int(front*SR),np.float32),x,np.zeros(int(back*SR),np.float32)]); s=r.create_stream(); s.accept_waveform(SR,x); r.decode_stream(s); return s.result.text
rng=np.random.default_rng(part)
def proc(u):
    u=u[np.argmax(abs(u)>.02):]; u=u/abs(u).max()*.3
    if cond=='far':
        n=int(.35*SR); ir=rng.normal(size=n)*np.exp(-np.arange(n)/(.09*SR))*.09; ir[0]=1; u=np.convolve(u,ir)*.4
    x=np.concatenate([np.zeros(2*SR),u,np.zeros(SR//2)]).astype(np.float32); lvl={'clean':.0007,'noise':.015,'far':.003}[cond]
    return x+rng.normal(size=len(x)).astype(np.float32)*lvl
def apm(m):
    p=rtc.AudioProcessingModule(echo_cancellation=True,high_pass_filter=True); o=[]; z=np.zeros(160,np.int16).tobytes()
    for i in range(0,len(m)-160,160):
        p.process_reverse_stream(rtc.AudioFrame(z,SR,1,160)); f=rtc.AudioFrame((np.clip(m[i:i+160],-1,1)*32767).astype(np.int16).tobytes(),SR,1,160); p.process_stream(f); o.append(np.frombuffer(bytes(f.data.cast('B')),np.int16))
    return np.concatenate(o).astype(np.float32)/32768
P=['q1','q2','name','cut','long','stop2']; V=[0,1,2,3,4,5,6,7,8,9,'oj'][part::2]; res={}; miss=[]
for k in P:
    for v in V:
        x=proc(rd(f'/tmp/v/{k}_{v}.wav')); y=apm(x)[int(1.5*SR):]; x=x[int(1.5*SR):]
        T={'raw':dec(x),'apm':dec(y),'apm+front.5':dec(y,.5),'raw+front.5':dec(x,.5)}
        for n,t in T.items(): res[n]=res.get(n,0)+(find_wake(t) is not None)
        res['any']=res.get('any',0)+any(find_wake(t) is not None for t in T.values())
        if find_wake(T['apm']) is None: miss.append((k,v,T['raw'],T['apm'],T['apm+front.5']))
print(cond,part,'of',len(P)*len(V),res); [print('  ',m) for m in miss]
