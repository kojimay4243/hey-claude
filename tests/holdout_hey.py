"""調整に使っていない文・速さで数え直す"""
import sys,os,numpy as np; H=os.path.dirname(__file__); sys.path[:0]=[H,H+'/..']
from hey_claude import *
p=int(sys.argv[1]); asr=ASR(2)
Y=['ヘイ、クロード、今日の予定を立てて','ヘイクロード、この部品の名前わかる？','ヘイ、クロード、モーターが回らない','ヘイクロード、英語でなんて言うの？','ヘイ、クロード、三分たったら教えて']
N=['平均的な苦労の話','ヘイ、タクシー','ハイクオリティなカメラだね','ペイロードは何キロまで','テイクアウトで二つ','フェイクニュースらしいよ','ねえ、黒い方を取って','へい、お待ち']
rng=np.random.default_rng(p); ok=n=fp=m=0; miss=[];fa=[]
for v in range(p,10,2):
    t=TTS(2,v,[.85,1.0,1.2][v%3])
    for k,x in enumerate(Y+N):
        a,_=t(x); a=np.interp(np.arange(0,len(a),t.rate/SR),np.arange(len(a)),a).astype(np.float32); a=a/abs(a).max()*.25; a=np.concatenate([np.zeros(SR//2),a,np.zeros(SR//3)]).astype(np.float32)+rng.normal(size=len(a)+SR//2+SR//3).astype(np.float32)*.006
        h=asr(a); w=find_wake(h)
        if k<len(Y): n+=1; ok+=w is not None; w is None and miss.append(h)
        else: m+=1; fp+=w is not None; w is not None and fa.append(h)
print(f'呼びかけ {ok}/{n} 取り逃し{miss} | 呼びかけでない {fp}/{m} 誤反応{fa}')
