from e2e import *
r=Room(echo_gain=.2); m=subprocess.Popen([sys.executable,os.path.dirname(os.path.abspath(__file__))+'/mock_api.py',PORT,AP,'1'])
env=dict(os.environ,ANTHROPIC_BASE_URL='http://127.0.0.1:'+PORT,ANTHROPIC_API_KEY='dummy-local-test',NO_PROXY='127.0.0.1'); [env.pop(k) for k in list(env) if k.startswith('CLAUDE')]
p=subprocess.Popen([sys.executable,os.path.dirname(os.path.abspath(__file__))+'/../hey_claude.py','--check','--use-api-key','--camera','/tmp/v/cam.mp4'],env=env); time.sleep(1.2); r.say(V('q1',1)); p.wait(60); m.terminate(); subprocess.run(['pulseaudio','-k'])
