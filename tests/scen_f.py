from e2e import *
P=sys.argv[1]; r=Room(echo_gain=.2); a,m=app(['--no-window','--follow','3']+(['--camera','/nope.mp4'] if P=='cam' else [])); res=[]
def ck(n,ok,info=''): print('OK ' if ok else 'NG ',n,info,flush=True); res.append(ok)
def kids(pat): return [int(x) for x in subprocess.run(['pgrep','-P',str(a.pid),'-f',pat],capture_output=True,text=True).stdout.split()]
def askit(name,v=1,to=20):
    t=time.time(); r.say(V('q1',v)); s=wait('send',t,6); p=wait('speak_end',t,to); ck(name,s and p,s and (s['q'],s['images'],api()[-1]['text'][-40:] if api() else '')); wait('close',t,to); return t
if P=='cam': askit('カメラが無くても答える')
if P=='kill':
    for p in kids('claude'): os.kill(p,9)
    time.sleep(1); askit('Claude Codeが落ちても次の質問で立ち直る')
    for p in kids('parec'): os.kill(p,9)
    time.sleep(3); askit('録音が切れても開き直す')
    t=time.time(); r.say(V('q1',1)); wait('speak_start',t,10); time.sleep(.5)
    for p in kids('pacat'): os.kill(p,9)
    ck('話している途中で音の出口が切れても最後まで進む',wait('speak_end',t,20)); wait('close',t,20); askit('そのあとも使える')
if P=='api':
    mode('401'); t=time.time(); r.say(V('q1',1)); e=wait('error',t,40); ck('ログイン切れを知らせる',e and e['why']=='authentication_failed',e and (e['why'],round(e['t']-t,1))); mode('ok'); wait('close',t,30); askit('戻れば使える')
    mode('500'); t=time.time(); r.say(V('q1',1)); e=wait('retry',t,20); ck('つながりにくい時は声で知らせる',e,e and round(e['t']-t,1)); time.sleep(3); mode('ok'); ck('つながったら答える',wait('first_text',t,60)); wait('close',t,40)
if P=='hang':
    mode('hang'); t=time.time(); r.say(V('q1',1)); e=wait('retry',t,40); ck('返事が無ければ作り直して聞き直す',e,e and round(e['t']-t,1)); mode('ok'); time.sleep(.1); x=wait('first_text',t,40); ck('聞き直しで答える',x or 1,x and round(x['t']-t,1)); e=wait('error',t,40) if not x else None; print(e); wait('close',t,40); askit('そのあとも使える')
subprocess.run(['pulseaudio','-k']); print(P,sum(map(bool,res)),'/',len(res)); a.terminate(); m.terminate()
