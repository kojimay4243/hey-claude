"""ローカルの代役API。本物の claude コマンドの接続先をここに向けて、画像の渡り方・流れ・中断・失敗を確かめる"""
import json, sys, time, threading, base64, hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
LOG=open(sys.argv[2],'a',buffering=1); TTFT=float(sys.argv[3]) if len(sys.argv)>3 else 1.2
MODE={'m':'ok'}
class H(BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def log_message(s,*a): pass
    def do_GET(s):
        if s.path.startswith('/mode/'): MODE['m']=s.path[6:]
        s.send_response(200); s.send_header('content-length','2'); s.end_headers(); s.wfile.write(b'{}')
    do_HEAD=do_GET
    def do_POST(s):
        b=json.loads(s.rfile.read(int(s.headers.get('content-length',0))) or b'{}')
        if 'messages' not in s.path or 'count_tokens' in s.path or not b.get('stream'):
            r=b'{"input_tokens":10}'; s.send_response(200); s.send_header('content-type','application/json'); s.send_header('content-length',str(len(r))); s.end_headers(); s.wfile.write(r); return
        last=[m for m in b['messages'] if m['role']=='user'][-1]['content']
        if isinstance(last,str): last=[{'type':'text','text':last}]
        txt=' '.join(c['text'] for c in last if c['type']=='text'); im=[c for c in last if c['type']=='image']
        allim=sum(1 for m in b['messages'] if isinstance(m['content'],list) for c in m['content'] if c['type']=='image')
        LOG.write(json.dumps({'t':time.time(),'text':txt[-400:],'images':len(im),'bytes':[len(base64.b64decode(c['source']['data'])) for c in im],'turns':len(b['messages']),'all_images':allim,'model':b['model'],'tools':[t.get('name') for t in b.get('tools',[])],'sys':len(json.dumps(b.get('system','')))},ensure_ascii=False)+'\n')
        if MODE['m']=='500':
            r=b'{"type":"error","error":{"type":"api_error","message":"x"}}'; s.send_response(500); s.send_header('content-length',str(len(r))); s.end_headers(); s.wfile.write(r); return
        if MODE['m']=='401':
            r=b'{"type":"error","error":{"type":"authentication_error","message":"invalid x-api-key"}}'; s.send_response(401); s.send_header('content-length',str(len(r))); s.end_headers(); s.wfile.write(r); return
        if MODE['m']=='hang': time.sleep(300)
        rep='赤いコネクタです。向きは逆に見えます。線の色をもう一度確かめてください。'
        if '長く' in txt or '詳しく' in txt: rep='まず電源の線を確かめます。'+'次に、信号の線が基板の印と合っているかを見ます。そのあとで、はんだの付き具合を一つずつ確かめていきます。'*6
        if '静止画なし' in txt and 'ネジ' in txt: rep='LOOK'
        s.send_response(200); s.send_header('content-type','text/event-stream'); s.send_header('transfer-encoding','chunked'); s.end_headers()
        def ev(n,d):
            x=f'event: {n}\ndata: {json.dumps({"type":n,**d})}\n\n'.encode(); s.wfile.write(hex(len(x))[2:].encode()+b'\r\n'+x+b'\r\n'); s.wfile.flush()
        try:
            time.sleep(TTFT)
            ev('message_start',{'message':{'id':'msg_1','type':'message','role':'assistant','model':b['model'],'content':[],'stop_reason':None,'stop_sequence':None,'usage':{'input_tokens':10,'output_tokens':1}}})
            ev('content_block_start',{'index':0,'content_block':{'type':'text','text':''}})
            for i in range(0,len(rep),4): ev('content_block_delta',{'index':0,'delta':{'type':'text_delta','text':rep[i:i+4]}}); time.sleep(.05)
            ev('content_block_stop',{'index':0}); ev('message_delta',{'delta':{'stop_reason':'end_turn','stop_sequence':None},'usage':{'output_tokens':50}}); ev('message_stop',{})
            s.wfile.write(b'0\r\n\r\n')
        except OSError: LOG.write(json.dumps({'t':time.time(),'aborted':True})+'\n')
ThreadingHTTPServer(('127.0.0.1',int(sys.argv[1])),H).serve_forever()
