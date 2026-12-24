"""「会話」のボタン: 名前なしの言葉を渡し、PASS なら黙り、答える時だけ画面と声に出す。モデルは本物、マイクと Claude は代役"""
import sys, os, time, tempfile, argparse, json
os.environ['XDG_CONFIG_HOME'] = tempfile.mkdtemp()
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
import numpy as np, hey_claude as M
logs = []; M.log = lambda *a: logs.append(' '.join(map(str, a)))
bad = 0; asked = []; said = []; cuts = []; ui = []; hold = []
def ck(n, ok, info=''):
    global bad; bad += not ok; print('OK ' if ok else 'NG ', n, info, flush=True)
def until(f, to=5):
    t = time.time()
    while time.time() - t < to:
        if f(): return True
        time.sleep(.02)
    return False
class Mic:
    muted = False; monitor_ok = True
    def __init__(s, *a): pass
class Spk:
    speaking = busy = False; hold = 0
    def __init__(s, tts, mic, on): s.on = on
    def say(s, t): said.append(t)
    def end(s): s.on('speak_start'); s.on('speak_end')
    def cancel(s): pass
    def chime(s): pass
    def spoken(s): return ''
class Voice:
    cur = '控え'
    def __init__(s, *a): pass
    def credit(s): return ''
class Claude:
    def __init__(s, *a): pass
    def start(s): pass
    def interrupt(s): cuts.append(1)
    def ask(s, t, i, on, w=1.0):
        asked.append((t, len(i), w)); f = lambda: s.reply(t, on)
        hold.append(f) if s.wait else f()
    wait = False
    def reply(s, t, on):
        r = s.say(t)
        for k in range(0, len(r), 2): on('text', r[k:k + 2])
        on('done', {})
    say = staticmethod(lambda t: 'PASS' if '定例会' in t else 'LOOK' if 'ネジ' in t and '静止画なし' in t else 'はい、答えです。')
M.Mic, M.Speaker, M.Voice, M.Claude = Mic, Spk, Voice, Claude
F = tempfile.mkdtemp() + '/c.mp4'; os.system(f'ffmpeg -v error -f lavfi -i testsrc2=size=640x360:rate=15:duration=10 -pix_fmt yuv420p {F}')
cfg = argparse.Namespace(threads=4, voice=None, speed=1.1, mic=None, no_echo_cancel=True, camera=F, camera_mode='auto', model='', effort='', use_api_key=False, claude='', follow=8, end_silence=.7, events=None)
b = M.Brain(cfg, lambda k, v=None: ui.append((k, v)))
sent = lambda: [v[0] for k, v in ui if k == 'sent']
def clear():
    b.set('idle'); [x.clear() for x in (asked, said, cuts, ui, hold)]
def final(q): t = time.time(); b.on_final(q, '', t, t, False, False)

final('明日の天気は？'); time.sleep(.2); ck('オフなら名前なしは捨てる', not asked)
b.mic.muted = True; b.set_free(True); ck('押すとオンになりマイクも入る', b.free and not b.mic.muted and M.settings()['talk'] is True)
clear(); final('明日の天気は？'); ck('名前なしで答える', until(lambda: said) and sent() == ['明日の天気は？'] and '名前なし' in asked[0][0], (asked, said))
clear(); b.set('follow', 8); final('明日の定例会は何時からだっけ'); until(lambda: asked and not b.judging)
ck('PASS なら画面にも声にも出さない', asked and not said and not sent() and not b.judging, ui)
clear(); final('うんうん'); final('ストップ'); time.sleep(.2); ck('相づちと止めては送らない', not asked)
clear(); final('このネジの頭は潰れてる？'); until(lambda: said)
ck('見ないと分からなければ、決まってからカメラを開く', len(asked) == 2 and asked[0][1] == 0 and asked[1][1] > 0 and said and len(sent()) == 1, asked)
until(lambda: not b.cam.live); clear(); Claude.wait = True; final('明日の定例会は何時からだっけ'); until(lambda: hold); final('定例会の部屋は'); final('定例会の資料は')
Claude.wait = False; hold.pop()(); until(lambda: len(asked) == 2 and not b.judging); ck('待つ間の言葉はまとめて次に送る', len(asked) == 2 and '部屋は、定例会の資料は' in asked[1][0], asked)
clear(); Claude.wait = True; final('明日の定例会は何時からだっけ'); until(lambda: hold); Claude.wait = False
final('クロード、今何時？'); until(lambda: said); hold.pop()(); time.sleep(.2); ck('名前を呼べば、待たずに答える', cuts and len(said) == 1 and sent() == ['今何時'], (cuts, said, sent()))
clear(); Claude.say = staticmethod(lambda t: 'PASS'); final('クロード、ねえってば'); ck('名前を呼ばれたら PASS でも黙らない', until(lambda: said), said)
Claude.say = staticmethod(lambda t: 'はい。')
# 音から通す。20秒近い長い話も、頭から読めているか
tts = M.TTS(4, 3, 1.0)
def feed(text):
    a, r = tts(text); x = np.interp(np.arange(0, len(a), r / M.SR), np.arange(len(a)), a).astype(np.float32) * .5
    x = np.concatenate([np.zeros(M.SR // 2), x, np.zeros(int(M.SR * 2.0))]).astype(np.float32)
    for i in range(0, len(x) - M.WIN, M.WIN):
        b.feed((x[i:i + M.WIN], x[i:i + M.WIN], False)); time.sleep(.004)
    return len(a) / r
clear(); n = feed('東京から大阪まで新幹線で何時間かかるか教えて'); until(lambda: said); ck('音から名前なしで答える', len(asked) == 1 and '大阪' in asked[0][0], (round(n, 1), asked))
clear(); n = feed('東京の天気を知りたいんだけど、そのあと大阪に行って、それから電車で京都に寄って、夜には名古屋でご飯を食べて帰る予定で、荷物も多いから、傘を持っていくかどうか教えてほしい'); until(lambda: said)
ck('長い話も頭から届く', '東京' in asked[0][0] and '傘' in asked[-1][0], (round(n, 1), asked))
b.set_free(False); clear(); feed('明日の天気を教えて'); time.sleep(.3); ck('オフに戻せば捨てる', not asked and M.settings()['talk'] is False, asked)
ck('答えなかった言葉は記録に残さない', not any('定例会' in l for l in logs) and any('明日の天気' in l for l in logs))
print('bad', bad, flush=True); os._exit(bool(bad))
