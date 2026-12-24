from e2e import *
r=Room(echo_gain=float(os.environ.get('ECHO','0.5'))); a,m=app(['--no-window','--follow','5']); res=[]
def ck(n,ok,info=''): print('OK ' if ok else 'NG ',n,info,flush=True); res.append(ok)
def idle(t): wait('close',t,25); time.sleep(.3)
def CAM():
    o=subprocess.run(['lsof','-t','/tmp/v/cam.mp4'],capture_output=True,text=True).stdout.split(); return bool(o)
# 1 名前だけ→質問、続けて聞く
t=time.time(); te=r.say(V('name',1)); w=wait('wake',t,4); ck('名前だけで待つ',w, w and round(w['t']-te,2)); time.sleep(.6)
te=r.say(V('q3',1)); s=wait('send',t,5); ck('続きの質問が届く',s,s and (s['q'],s['images'],round(s['t']-te,2)))
e=wait('speak_end',t,20); t=time.time(); time.sleep(.8); te=r.say(V('fu',1)); s=wait('send',t,5); ck('呼ばずに続けて聞ける',s,s and (s['q'],round(s['t']-te,2)))
wait('speak_end',t,20); idle(t)
# 5 カメラ: 見なくてよい質問では開かない。LOOK で後から開く
t=time.time(); te=r.say(V('sky',5)); s=wait('send',t,6); ck('見なくてよい質問は文字だけ',s and s['images']==0,s and s['q']); time.sleep(1); ck('その間カメラは閉じている',not CAM(),CAM()); p=wait('speak_start',t,8); ck('文字だけの返事が鳴るまで',p,p and round(p['t']-te,2)); wait('speak_end',t,20); idle(t)
t=time.time(); te=r.say(V('look',5)); l=wait('look',t,8); s=wait('send',t,8,again=True); ck('Claudeが見たいと言えば開く',l and s and s['images']>0,s and (s['q'],s['images'])); p=wait('speak_start',t,8); ck('後から開いた返事が鳴るまで',p,p and round(p['t']-te,2)); time.sleep(.5); ck('撮れたら閉じる',not CAM()); wait('speak_end',t,20); idle(t)
subprocess.run(['pulseaudio','-k'])
print(sum(map(bool,res)),'/',len(res)); print(open(LG).read()[-600:]); a.terminate(); m.terminate()
