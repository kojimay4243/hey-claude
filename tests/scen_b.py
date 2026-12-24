from e2e import *
r=Room(echo_gain=float(os.environ.get('ECHO','0.5'))); a,m=app(['--no-window','--follow','5']); res=[]
def ck(n,ok,info=''): print('OK ' if ok else 'NG ',n,info,flush=True); res.append(ok)
def idle(t): wait('close',t,25); time.sleep(.3)
def CAM():
    o=subprocess.run(['lsof','-t','/tmp/v/cam.mp4'],capture_output=True,text=True).stdout.split(); return bool(o)
# 2 長い返事: 自分の声に反応しない、関係ない声を無視、止めて
t=time.time(); r.say(V('long',3)); wait('speak_start',t,8); time.sleep(5); r.say(V('n4',7)); time.sleep(3)
b=[e for e in evs(t) if e['e']=='bargein']; n=len([e for e in evs(t) if e['e']=='send']); ck('読み上げ中、自分の声と雑談に反応しない',not b and n==1,(b,n))
t2=time.time(); te=r.say(V('stop2',3)); b=wait('bargein',t2,5); ck('クロード止めて で止まる',b,b and (round(b['t']-t2,2),round(b['t']-te,2),b['text'])); idle(t2)
# 3 割り込んで別の質問
t=time.time(); r.say(V('long',5)); wait('speak_start',t,8); time.sleep(3); t2=time.time(); te=r.say(V('cut',5)); s=wait('send',t2,6); ck('割り込んで聞き直せる',s,s and s['q']); p=wait('speak_start',s['t'] if s else t2,8); ck('割り込み後の返事が鳴る',p,p and round(p['t']-te,2)); wait('speak_end',t2,20)
last=api()[-1]; ck('割り込みで会話が続いている',last['turns']>3,last['turns']); idle(t2)
# 4 ストップだけ
t=time.time(); r.say(V('long',0)); wait('speak_start',t,8); time.sleep(2); t2=time.time(); te=r.say(V('stop',0)); b=wait('bargein',t2,5); ck('ストップだけで止まる',b,b and (round(b['t']-te,2),b['text'])); idle(t2)
wait('speak_end',time.time()-1,60) if not b else None; time.sleep(7)
# 6 最後まで話す: 自分の声を質問にしない
t=time.time(); r.say(V('long',8)); wait('speak_end',t,60); time.sleep(6); E=evs(t); ck('最後まで話して自分の声を拾わない',sum(e['e']=='send' for e in E)==1 and not any(e['e']=='bargein' for e in E),[e['text'] for e in E if e['e']=='final'])
subprocess.run(['pulseaudio','-k'])
print(sum(map(bool,res)),'/',len(res)); print(open(LG).read()[-600:]); a.terminate(); m.terminate()
