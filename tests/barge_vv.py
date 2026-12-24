"""返事の途中の割り込みを、人を替えて数える。python barge.py 響きの強さ"""
from e2e import *; import argparse, tempfile
G=float(sys.argv[1]); d=tempfile.mkdtemp(); os.environ['XDG_RUNTIME_DIR']=d; os.environ['PULSE_RUNTIME_PATH']=d+'/pulse'; os.environ['HOME_P']=d
sys.path.insert(0,os.path.dirname(__file__)+'/..'); import hey_claude as M
M.log=lambda *a:None
class C:
    def __init__(s,*a,**k): pass
    def start(s):pass
    def interrupt(s):pass
    def ask(s,t,i,on): L.append(('ask',time.time(),t.split('\n')[0]))
    def close(s):pass
M.Claude=C; L=[]
r=Room(echo_gain=G); cfg=argparse.Namespace(threads=2,voice='四国めたん',speed=1.1,mic=None,no_echo_cancel=False,camera=None,camera_mode='off',model='',effort='',use_api_key=False,claude='',follow=3,end_silence=.7,events=lambda n,t,k:L.append((n,t,k.get('text'))))
b=M.Brain(cfg,lambda *a:None); threading.Thread(target=b.run,daemon=True).start(); time.sleep(1.5)
b.spk.say('用意できました。'); b.spk.end(); time.sleep(3)
T='まず電源の線を確かめます。次に、信号の線が基板の印と合っているかを見ます。そのあとで、はんだの付き具合を一つずつ確かめていきます。'
def speak():
    b.set('think')
    for s in T.split('。')[:-1]*2: b.spk.say(s+'。')
    b.spk.end()
for k in sys.argv[2].split(','):
    ok=0; lat=[]; miss=[]
    for v in [0,1,2,3,4,5,7,8,9,'oj']:
        if not b.spk.busy: speak(); time.sleep(1.2)
        n=len(L); u=V(k,v); u=u[np.argmax(abs(u)>.02):]; t=time.time(); r.say(u); time.sleep(1.9)
        h=[x for x in L[n:] if x[0]=='bargein']
        if h: ok+=1; lat.append(round(h[0][1]-t,2)); b.spk.cancel(); b.set('idle'); time.sleep(.5)
        else: miss.append([x[2] for x in L[n:] if x[0]=='final'])
    print('響き',G,k,f'{ok}/10','話し始めから',sorted(lat),'届かず',miss,flush=True)
b.spk.cancel()
n=len(L); speak(); time.sleep(26); print('響き',G,'自分の声だけ15秒: 発話とみなした数',len([x for x in L[n:] if x[0]=='final']))
os._exit(0)
