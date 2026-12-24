"""待機中のCPUと、眠って起きた後 (全部を30秒止めて再開) の立ち直り"""
from e2e import *; import signal
r=Room(echo_gain=.2); a,m=app(['--no-window','--follow','3'])
def tree(): 
    o=[a.pid]; i=0
    while i<len(o): o+= [int(x) for x in subprocess.run(['pgrep','-P',str(o[i])],capture_output=True,text=True).stdout.split()]; i+=1
    return o
def cpu(): return {p:(open(f'/proc/{p}/comm').read().strip(),sum(map(int,open(f'/proc/{p}/stat').read().rsplit(')',1)[1].split()[11:13]))/100) for p in tree()}
def meas(n,f=None,T=15):
    c=cpu(); t=time.time(); f and f(); time.sleep(max(0,T-(time.time()-t))); d=cpu(); el=time.time()-t; tot=0; det={}
    for p in d:
        if p in c: v=(d[p][1]-c[p][1])/el*100; tot+=v; det[d[p][0]]=round(det.get(d[p][0],0)+v,1)
    print(n,'CPU 1コアの',round(tot,1),'%',det,flush=True)
time.sleep(4); meas('待機・静か')
def talk():
    for k in ('n4','n5','n2','n6'): r.say(V(k,7)); time.sleep(.8)
meas('待機・まわりで会話',talk)
rss=sum(int(l.split()[1]) for p in tree() for l in open(f'/proc/{p}/status') if l.startswith('VmRSS'))/1024; print('メモリ',round(rss),'MB')
P=tree(); [os.kill(p,signal.SIGSTOP) for p in P]; time.sleep(20); [os.kill(p,signal.SIGCONT) for p in P]; t0=time.time(); time.sleep(5)
t=time.time(); te=r.say(V('q1',1)); s=wait('send',t,8); p=wait('speak_start',t,12); print('OK' if s and p else 'NG','眠って起きた5秒後の質問',s and s['q'],p and round(p['t']-te,2)); wait('speak_end',t,20)
print(open(LG).read()[-500:]); a.terminate(); m.terminate(); subprocess.run(['pulseaudio','-k'])
