"""ビデオのボタン: 開いたまま、直近だけ覚える、止めると捨てる、呼ぶ前の映像が付く。モデルもマイクも使わない"""
import sys, os, time, tempfile, subprocess, argparse, json, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
import hey_claude as M
M.log = lambda *a: None
D = tempfile.mkdtemp(); F = D + '/cam.mp4'
subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'testsrc2=size=1280x720:rate=15:duration=40', '-pix_fmt', 'yuv420p', F], check=True)
bad = 0
def ck(n, ok, info=''):
    global bad; bad += not ok; print('OK ' if ok else 'NG ', n, info, flush=True)
def until(f, to=6):
    t = time.time()
    while time.time() - t < to:
        if f(): return True
        time.sleep(.05)
    return False
s = M.Screen(lambda: None); warns = []
c = M.Camera(lambda *a: warns.append(a), s, F)
sent = []
b = M.Brain.__new__(M.Brain)
b.cfg = argparse.Namespace(events=None); b.ui = s; b.cam = c; b.gen = 1
b.mic = argparse.Namespace(muted=False); b.claude = argparse.Namespace(ask=lambda t, i, on: sent.append((t, len(i))))
s.brain = b
o = urllib.request.build_opener(urllib.request.ProxyHandler({}))
post = lambda a: o.open(urllib.request.Request(s.url.replace('/?k', '/do?k'), data=json.dumps({'a': a}).encode())).read()
def ask(q):
    t = time.time(); b._send(1, q, t, t); return sent[-1]
r = ask('これ何'); ck('ビデオでなければ撮って閉じる', r[1] >= 1 and 'ビデオ中' not in r[0] and until(lambda: not c.live), r)
r = ask('明日の天気は'); ck('見なくてよい質問では開かない', r[1] == 0 and not c.live, r)
post('video'); ck('ボタンで開く', until(lambda: c.live) and s.s['movie']); time.sleep(9)
ck('開いたまま覚えている', c.live and len(c.ring) > 25, len(c.ring))
r = ask('さっき何が起きた'); ck('呼ぶ前の映像が付く', 4 < r[1] <= 8 and 'ビデオ中' in r[0] and '7秒前' in r[0], r)
r = ask('明日の天気は'); ck('ふつうの質問は4枚まで', 1 <= r[1] <= 4, r)
time.sleep(1); ck('質問のあとも開いている', c.live)
c.ring.extend(list(c.ring) * 5); ck('30秒より多くは持たない', len(c.ring) == c.KEEP * c.FPS, len(c.ring))
post('video'); ck('ボタンで閉じて捨てる', until(lambda: not c.live) and not s.s['movie'] and not c.ring, len(c.ring))
post('video'); until(lambda: c.live); post('cam'); ck('カメラ切でビデオも止まる', until(lambda: not c.live) and not c.video and not c.on)
post('video'); ck('カメラ切からでもビデオを押せば開く', until(lambda: c.live) and c.on); post('video'); until(lambda: not c.live)
c.source = D + '/none.mp4'; post('video'); ck('開けなければビデオを戻して知らせる', until(lambda: not c.video) and not s.s['movie'] and warns[-1][1] is False, warns[-1])
for q, w in {'さっき何が起きた': 1, '今の見てた？': 1, '今のところ大丈夫？': 0, '赤いの取って': 0, 'これ何': 0}.items():
    ck('前のことか ' + q, M.asks_past(q) == bool(w))
if len(sys.argv) > 1:                                     # 画面の写真
    s('state', 'idle'); s('movie', True); s('cam', True)
    try:
        subprocess.run(['google-chrome', '--headless', '--user-data-dir=' + D + '/ch', '--window-size=500,760', '--timeout=2500', '--screenshot=' + sys.argv[1], s.url], timeout=15, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
    except subprocess.TimeoutExpired: print('写真は時間切れ')
print('bad', bad, flush=True); os._exit(bool(bad))
