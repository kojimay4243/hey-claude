"""試験用の声を作る: 読み上げ機の10人 + OpenJTalk。app が使う声(6)は人の声役には使わない"""
import sherpa_onnx as so, numpy as np, wave, os, sys
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hey_claude import TTS
S={'q1':'クロード、これ何に見える？','q2':'ねえクロード、この基板のコネクタの向き、合ってる？','name':'クロード','q3':'この抵抗は何オーム？','fu':'じゃあ、どっちに回せばいい？','stop':'ストップ','stop2':'クロード、止めて','long':'クロード、直し方を詳しく教えて','cut':'クロード、違う、右のやつ','sky':'クロード、フーリエ変換を一言で教えて','look':'クロード、ネジの頭は潰れてる？',
'n1':'クロードコードで書いたやつが動かないんだけど','n2':'昨日のデータはクラウドに上げといて','n3':'クロードが言ってたのと違うじゃん','n4':'明日の定例会は何時からだっけ','n5':'黒いドライバー取ってくれる？','n6':'もう少し右に動かしてから止めて'}
os.makedirs('/tmp/v',exist_ok=True)
def wr(p,a,sr):
    w=wave.open(p,'wb'); w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((np.clip(a,-1,1)*32767).astype(np.int16).tobytes());w.close()
for v in range(10):
    t=TTS(2,v,1.0)
    for k,x in S.items(): wr(f'/tmp/v/{k}_{v}.wav',t(x),t.rate)
import pyopenjtalk
for k,x in S.items():
    a,sr=pyopenjtalk.tts(x); wr(f'/tmp/v/{k}_oj.wav',a/32768,sr)
