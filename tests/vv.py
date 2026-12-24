"""VOICEVOX: 端末から同意なしでは入らない、画面からの同意で入る、声が変わる、壊れたら控えに落ちる"""
from e2e import *; import re, shutil
import json as J
os.environ['XDG_CONFIG_HOME']=D+'/conf'; os.environ['XDG_DATA_HOME']=D+'/data'
APP=os.path.dirname(os.path.abspath(__file__))+'/../hey_claude.py'; res=[]
def ck(n,ok,info=''): print('OK ' if ok else 'NG ',n,info,flush=True); res.append(ok)
x=subprocess.run([sys.executable,APP,'--voicevox','ずんだもん'],input='n\n',capture_output=True,text=True); ck('同意しなければ入らない',x.returncode and not os.path.exists(D+'/data/hey-claude/voicevox'),x.stdout[-60:]+x.stderr)
r=Room(echo_gain=.2); a,m=app(['--no-window','--follow','3']); url=re.search(r'http://127\S+',open(LG).read()).group(); o=urllib.request.build_opener(urllib.request.ProxyHandler({}))
post=lambda a,v=None:o.open(urllib.request.Request(url.replace('/?k','/do?k'),data=J.dumps({'a':a,'v':v}).encode())).read()
def state():
    q=o.open(url.replace('/?k','/ev?k')); l=q.readline(); q.close(); return J.loads(l[6:])[1]['voice']
ck('最初は控えの声',state()['cur']=='控え'); post('voice',{'id':'四国めたん/ノーマル'}); time.sleep(1); ck('同意なしの要求は無視',not state()['busy'] and state()['cur']=='控え')
t=time.time(); post('voice',{'id':'四国めたん/ノーマル','agree':True}); 
while time.time()-t<90 and state()['cur']=='控え': time.sleep(.3)
s=state(); ck('画面の同意で入って切り替わる',s['cur']=='四国めたん/ノーマル',(round(time.time()-t,1),s['credit'],s['need']['ずんだもん/ノーマル'],s['need']['冥鳴ひまり/ノーマル'])); time.sleep(4)
t=time.time(); te=r.say(V('sky',5)); w=wait('send',t,8); p=wait('speak_start',t,12); f=wait('first_text',t,1); ck('VOICEVOXで答える',p,p and (round(p['t']-te,2),'最初の文字から',round(p['t']-f['t'],2))); wait('speak_end',t,20)
post('voice',{'id':'ずんだもん/ノーマル'}); time.sleep(3); ck('同じファイルの声はすぐ変わる',state()['cur']=='ずんだもん/ノーマル',state()['credit']); time.sleep(3)
a.terminate(); a.wait(); ck('選んだ声を覚えている',J.load(open(D+'/conf/hey-claude/settings.json'))['voice']=='ずんだもん/ノーマル')
open(D+'/data/hey-claude/voicevox/0.vvm','wb').write(b'broken'); m.terminate(); time.sleep(1); a,m=app(['--no-window','--follow','3']); url=re.search(r'http://127\S+',open(LG).read()).group(); t=time.time(); te=r.say(V('sky',5)); p=wait('speak_start',t,14); ck('壊れていても控えの声で答える',p and state()['cur']=='控え',[l for l in open(LG) if 'VOICEVOX' in l])
print(sum(map(bool,res)),'/',len(res)); a.terminate(); m.terminate(); subprocess.run(['pulseaudio','-k'])
