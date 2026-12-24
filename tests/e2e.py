import sys, os, json, time, subprocess, urllib.request
sys.path.insert(0,os.path.dirname(__file__)); from rig import *
import tempfile
PORT=os.environ.get('PORT','8123'); D=tempfile.mkdtemp(); EV=D+'/ev.jsonl'; AP=D+'/api.jsonl'; LG=D+'/app.log'
if 'PORT' in os.environ: os.environ['XDG_RUNTIME_DIR']=D; os.environ['HOME_P']=D; os.environ['PULSE_RUNTIME_PATH']=D+'/pulse'
if 'PORT' in os.environ:
    dd=D+'/data/hey-claude'; os.makedirs(dd)
    for f in os.listdir(os.path.expanduser('~/m')): os.symlink(os.path.expanduser('~/m/')+f,dd+'/'+f)
    os.environ['XDG_DATA_HOME']=D+'/data'
    if os.environ.get('VV'): os.environ['XDG_DATA_HOME']=os.path.expanduser('~/vvdata'); os.environ['XDG_CONFIG_HOME']=os.path.expanduser('~/vvconf')   # VOICEVOX入りの置き場
def app(extra=(),ttft='1.2'):
    for f in (EV,AP):
        if os.path.exists(f): os.remove(f)
    m=subprocess.Popen([sys.executable,os.path.dirname(__file__)+'/mock_api.py',PORT,AP,ttft])
    env=dict(os.environ,ANTHROPIC_BASE_URL='http://127.0.0.1:'+PORT,ANTHROPIC_API_KEY='dummy-local-test',HEYCLAUDE_EVENTS=EV,NO_PROXY='127.0.0.1',no_proxy='127.0.0.1')
    for k in list(env):
        if k.startswith('CLAUDE') : env.pop(k)
    a=subprocess.Popen([sys.executable,os.path.dirname(__file__)+'/../hey_claude.py','--use-api-key','--camera','/tmp/v/cam.mp4','--threads','2',*extra],env=env,stdout=open(LG,'w'),stderr=subprocess.STDOUT)
    for _ in range(200):
        if '用意できた' in open(LG).read(): break
        time.sleep(.1)
    time.sleep(4.5); return a,m
def evs(since=0):
    return [e for e in map(json.loads,open(EV)) if e['t']>=since] if os.path.exists(EV) else []
def wait(name,since,to=20,**kv):
    t=time.time()
    while time.time()-t<to:
        for e in evs(since):
            if e['e']==name and all(e.get(k)==v for k,v in kv.items()): return e
        time.sleep(.03)
def V(k,v): return rd(f'/tmp/v/{k}_{v}.wav')
def api(): return [json.loads(l) for l in open(AP)] if os.path.exists(AP) else []
def mode(m): urllib.request.build_opener(urllib.request.ProxyHandler({})).open('http://127.0.0.1:'+PORT+'/mode/'+m).read()
