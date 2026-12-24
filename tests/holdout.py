"""調整に使っていない文・速さで数え直す"""
import sys,os,numpy as np; H=os.path.dirname(__file__); sys.path[:0]=[H,H+'/..']
from hey_claude import *
p=int(sys.argv[1]); asr=ASR(2)
Y=['クロード、今日の天気を調べて','クロード、この部品の名前わかる？','ねえクロード、英語でなんて言うの？','クロード、モーターが回らない','クロード、三分たったら教えて','クロード、ありがとうって書いて']
N=['クロードのほうが賢いらしいよ','クラウドストレージがいっぱいになった','さっきクロードに頼んどいた','黒板に書いといて','ロードバイクで行こうよ','フロントのカメラが映らない','クローラーのベルトが切れた','プログラムを書き直して']
rng=np.random.default_rng(p); ok=n=fp=m=0; miss=[];fa=[]
for v in range(p,10,2):
    t=TTS(2,v,[.85,1.0,1.2][v%3])
    for k,x in enumerate(Y+N):
        a,_=t(x); a=np.interp(np.arange(0,len(a),t.rate/SR),np.arange(len(a)),a).astype(np.float32); a=a/abs(a).max()*.25; a=np.concatenate([np.zeros(SR//2),a,np.zeros(SR//3)]).astype(np.float32)+rng.normal(size=len(a)+SR//2+SR//3).astype(np.float32)*.006
        h=asr(a); w=find_wake(h)
        if k<len(Y): n+=1; ok+=w is not None; w is None and miss.append(h)
        else: m+=1; fp+=w is not None; w is not None and fa.append(h)
print(f'呼びかけ {ok}/{n} 取り逃し{miss} | 呼びかけでない {fp}/{m} 誤反応{fa}')
