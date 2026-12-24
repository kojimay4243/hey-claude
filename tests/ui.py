from e2e import *; import re
r=Room(echo_gain=.2); a,m=app(['--no-window']); url=re.search(r'http://127\S+',open(LG).read()).group(); O='/tmp/shots'; os.makedirs(O,exist_ok=True)
N=os.path.expanduser('~/qv/bin/python'); J=os.path.dirname(os.path.abspath(__file__))+'/shots.py'
def sh(name,theme,steps): return subprocess.Popen([N,J,url,O,name,theme],stdin=subprocess.PIPE,text=True)
L=sh('light','light',0); L.stdin.write('wait idle\nms 900\nshot 1idle\nwait hear\nms 500\nshot 2hear\nrec\nms 200\nshot 3cam\nwait think\nms 500\nshot 4think\nwait speak\nms 2500\nshot 5speak\nwait follow\nms 300\nshot 6follow\n'); L.stdin.close()
D=sh('dark','dark',0); D.stdin.write('wait idle\nms 900\nshot 1idle\nwait hear\nms 700\nshot 2hear\nwait think\nms 400\nshot 4think\nwait speak\nms 2500\nshot 5speak\nwait follow\nwait idle\njs document.getElementById("q").value="フーリエ変換を一言で";send()\nwait speak\nms 1500\njs document.getElementById("go").click()\nms 400\nshot 7typed\n'); D.stdin.close()
time.sleep(8); r.say(V('q2',1)); L.wait(85); D.wait(85)
print([(e['e'],e.get('q'),e.get('images')) for e in evs() if e['e'] in('send','bargein')])
o=urllib.request.build_opener(urllib.request.ProxyHandler({}))
for u,h in ((url.split('?')[0],{}),(url,{'Host':'evil.example'}),(url[:-3],{})):
    try: o.open(urllib.request.Request(u,headers=h)); print('NG open')
    except Exception as e: print('拒否',e)
a.terminate(); m.terminate(); subprocess.run(['pulseaudio','-k'])
