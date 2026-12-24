"""「声」の画面を明暗で撮る"""
from e2e import *; import re
r=Room(echo_gain=.2); a,m=app(['--no-window']); url=re.search(r'http://127\S+',open(LG).read()).group(); O='/tmp/shots'
J=os.path.dirname(os.path.abspath(__file__))+'/shots.py'
for t in ('light','dark'):
    p=subprocess.Popen([os.path.expanduser('~/qv/bin/python'),J,url,O,t,t],stdin=subprocess.PIPE,text=True)
    p.communicate('wait idle\njs [...document.querySelectorAll("button.chip")].find(b=>b.textContent.includes("声")).click()\nms 900\nshot 8voice\njs (s=>{s.selectedIndex=9;s.dispatchEvent(new Event("change",{bubbles:true}))})(document.querySelector("dialog select"))\nms 500\nshot 9voice2',timeout=80)
a.terminate(); m.terminate(); subprocess.run(['pulseaudio','-k'])
