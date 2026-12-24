"""人が実際に話した録音で、呼びかけと取り違えた数を数える"""
import sys,os,glob; H=os.path.dirname(__file__); sys.path[:0]=[H,H+'/..']
from rig import rd; from hey_claude import *
asr=ASR(2); F=sorted(glob.glob(os.path.expanduser('~/dl/kok/x/wavs/*.flac'))+glob.glob(os.path.expanduser('~/m/*zipformer*/test_wavs/*.wav'))+glob.glob(os.path.expanduser('~/m/*parakeet*/test_wavs/*.wav')))+sorted(glob.glob('/tmp/v/n[1-6]_*.wav'))
p=int(sys.argv[1]); sec=0;bad=[];n=0;tr=[]
for f in F[p::2]:
    x=rd(f); sec+=len(x)/SR
    for k in range(0,max(1,len(x)-SR//2),int(2.5*SR)):      # 途中から聞いた場合も試す
        for y in (x[k:k+8*SR],x[k:k+int(1.2*SR)]):
            t=asr(y); n+=1
            if find_wake(t) is not None: bad.append((os.path.basename(f),k/SR,t))
print('音声',round(sec/60,1),'分 判定',n,'回 誤反応',len(bad),bad)
