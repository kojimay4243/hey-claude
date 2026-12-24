"""「Hey Claude」の呼びかけ。合成の声10人 (日本語読み・英語読み) と VOICEVOX 5人"""
import sys,os,collections; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/..']
from hey_claude import *; import numpy as np, re; _hey=re.compile('^[ヘへ][イい]$')
p=int(sys.argv[1]); asr=ASR(2); rng=np.random.default_rng(p); res=collections.defaultdict(lambda:[0,0]); miss=[]
def one(kind,a,rate,txt):
    a=np.interp(np.arange(0,len(a),rate/SR),np.arange(len(a)),a); a=a/abs(a).max()*.25; a=np.concatenate([np.zeros(SR//2),a,np.zeros(SR//3)]); a=(a+rng.normal(size=len(a))*.004).astype(np.float32)
    h=asr(a); w=find_wake(h)
    if _hey.match(norm(h)): print('短い',kind,txt,len(a)/SR,[asr(a[int(len(a)*q):]) for q in (.3,.4,.5,.6)])
    res[kind][1]+=1; res[kind][0]+=w is not None
    if (w is None)==(not kind.startswith('×')): miss.append((kind,h))
J=['ヘイ、クロード','ヘイ、クロード、これ何？','ヘイクロード、明日の天気は？']; E=['Hey Claude.']; M='Hey Claude, これ何に見える？'
N=['クロードはすごいよね','へいへい、わかったよ','ヘイトスピーチの話','塀の上の猫','クラウドに保存して','平均で何度くらい？','ねえ、苦労したんだけど','平日は空いてる？']
if p<2:
    for v in range(p,10,2):
        t=TTS(2,v,[.9,1.0,1.15][v%3])
        for x in J+[M]: one('日本語読み',*t(x),x)
        for x in N: one('×呼んでいない',*t(x),x)
        t.g.extra={'lang':'en'}
        for x in E: one('英語読み',*t(x),x)
else:
    y=VoiceVox(2,1.0)
    for v in ('四国めたん/ノーマル','ずんだもん/ノーマル','春日部つむぎ/ノーマル','冥鳴ひまり/ノーマル','四国めたん/セクシー'):
        y.use(v)
        for x in J+['クロード、これ何？','クロード、モーターが回らない']: one('VOICEVOX',*y(x),x)
        for x in N: one('×VOICEVOX',*y(x),x)
    y.close()
print({k:f'{a}/{b}' for k,(a,b) in res.items()}); [print('  ',m) for m in miss]
