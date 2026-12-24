from e2e import *
r=Room(echo_gain=.2); a,m=app(['--no-window','--follow','2']); A=[];B=[]
for v in (5,1,2,4,5,1):
    t=time.time(); te=r.say(V('q1' if v!=5 else 'sky',v)); f=wait('first_text',t,10); p=wait('speak_start',t,10)
    if p: A.append(round(p['t']-te,2)); B.append(round(p['t']-f['t'],2))
    wait('speak_end',t,20); wait('close',t,10); time.sleep(.3)
print('言い終わり→声',A,'最初の文字→声',B); a.terminate(); m.terminate(); subprocess.run(['pulseaudio','-k'])
