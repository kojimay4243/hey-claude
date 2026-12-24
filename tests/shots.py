import sys,os; os.environ.setdefault('QT_QPA_PLATFORM','offscreen'); os.environ['QTWEBENGINE_CHROMIUM_FLAGS']='--no-sandbox --disable-gpu --no-proxy-server'+(' --blink-settings=preferredColorScheme=0' if sys.argv[4]=='dark' else ''); os.environ['QT_SCALE_FACTOR']='2'
from PySide6.QtWidgets import QApplication; from PySide6.QtWebEngineWidgets import QWebEngineView; from PySide6.QtCore import QTimer,QUrl,Qt
import time
url,out,name,theme=sys.argv[1:5]; steps=[l.split(' ',1) for l in sys.stdin.read().strip().split('\n')]
A=QApplication(['x']); A.styleHints().setColorScheme(Qt.ColorScheme.Dark if theme=='dark' else Qt.ColorScheme.Light)
v=QWebEngineView(); v.resize(480,760); v.page().javaScriptConsoleMessage=lambda *a:print('console',a[1:]); v.load(QUrl(url)); v.show()
st={'s':None,'rec':False,'ov':0,'until':0,'t':time.time()}
def got(r):
    if r: a=r.split(); st['s'],st['rec'],st['ov']=a[0],a[1]=='1',int(a[2])
def tick():
    v.page().runJavaScript("document.body?(document.body.dataset.s+' '+(document.querySelector('.chip.rec')?1:0)+' '+(document.documentElement.scrollWidth-innerWidth)):''",0,got)
    while steps:
        w,n=(steps[0]+[''])[:2]
        if w=='wait' and st['s']!=n: break
        if w=='rec' and not st['rec']: break
        if w=='ms':
            if not st['until']: st['until']=time.time()+int(n)/1000
            if time.time()<st['until']: break
            st['until']=0
        if w=='shot': v.grab().save(f'{out}/{name}_{n}.png')
        if w=='js': v.page().runJavaScript(n)
        steps.pop(0)
        if w!='wait': break
    if not steps or time.time()-st['t']>float(os.environ.get("TO","75")): print(name,st['s'],'残り',steps,'横はみ出し',st['ov'],flush=True); os._exit(0)
T=QTimer(); T.timeout.connect(tick); T.start(60); A.exec()
