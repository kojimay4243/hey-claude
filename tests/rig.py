"""仮想の部屋: 既定のスピーカー(spk) → 部屋の響き → マイク。人の声も部屋で鳴らす"""
import subprocess, threading, numpy as np, time, os, wave, json, sys
SR=16000
def sh(*c): return subprocess.run(c,capture_output=True,text=True)
def rd(p,sr=SR):
    if p.endswith('.flac') or True:
        r=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(sr),'-f','s16le','-'],capture_output=True).stdout
    return np.frombuffer(r,np.int16).astype(np.float32)/32768
class Room:
    def __init__(s, echo_gain=0.5, noise=0.002):
        (sh('pulseaudio','-k'), time.sleep(.3)) if 'HOME_P' not in os.environ else None
        subprocess.Popen(['pulseaudio','--exit-idle-time=-1','--disallow-exit','-n','--load=module-native-protocol-unix','--load=module-null-sink sink_name=spk','--load=module-null-sink sink_name=room','--load=module-remap-source master=room.monitor source_name=mic'],stderr=subprocess.DEVNULL)
        for _ in range(40):
            if sh('pactl','info').returncode==0: break
            time.sleep(.1)
        sh('pactl','set-default-sink','spk'); sh('pactl','set-default-source','mic')
        rng=np.random.default_rng(0); n=int(.18*SR); ir=rng.normal(size=n)*np.exp(-np.arange(n)/(0.035*SR))*.12; ir[:int(.004*SR)]=0; ir[int(.004*SR)]=1; s.ir=(ir*echo_gain).astype(np.float32)
        s.noise=noise; s.q=np.zeros(0,np.float32); s.lock=threading.Lock(); s.on=True; s.rec=[]
        threading.Thread(target=s._loop,daemon=True).start()
    def _loop(s):
        i=subprocess.Popen(['parec','--raw','--format=s16le','--rate=16000','--channels=1','--latency-msec=20','--device=spk.monitor'],stdout=subprocess.PIPE)
        o=subprocess.Popen(['pacat','--playback','--raw','--format=s16le','--rate=16000','--channels=1','--latency-msec=40','--device=room'],stdin=subprocess.PIPE)
        N=320; tail=np.zeros(len(s.ir)-1,np.float32); rng=np.random.default_rng(1)
        while s.on and (b:=i.stdout.read(N*2)):
            x=np.frombuffer(b,np.int16).astype(np.float32)/32768
            y=np.convolve(x,s.ir); y[:len(tail)]+=tail; e=y[:N]; tail=y[N:]
            with s.lock: v=s.q[:N]; s.q=s.q[N:]
            m=e+rng.normal(size=N).astype(np.float32)*s.noise
            m[:len(v)]+=v
            o.stdin.write((np.clip(m,-1,1)*32767).astype(np.int16).tobytes()); o.stdin.flush()
    def say(s,x,gain=.3,wait=True):
        x=x/max(1e-6,np.abs(x).max())*gain
        with s.lock: s.q=np.concatenate([s.q,x.astype(np.float32)])
        t_end=time.time()+len(s.q)/SR
        if wait: time.sleep(len(x)/SR)
        return t_end
