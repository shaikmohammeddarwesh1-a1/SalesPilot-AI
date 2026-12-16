"""Check authentication, health, and HTTP lead ingestion against a real server."""
import base64, json, os, pathlib, socket, subprocess, sys, tempfile, time, urllib.request, urllib.error
root=pathlib.Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as temp:
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0)); port=sock.getsockname()[1]
    env=dict(os.environ, HOST='127.0.0.1', PORT=str(port), DB_PATH=str(pathlib.Path(temp)/'smoke.db'), DEMO_PASSWORD='test-only-password')
    env.pop('OPENAI_API_KEY',None)
    p=subprocess.Popen([sys.executable,'app.py'],cwd=root,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    base=f'http://127.0.0.1:{port}'
    auth='Basic '+base64.b64encode(b'demo:test-only-password').decode()
    try:
        for _ in range(60):
            try:
                with urllib.request.urlopen(base+'/health',timeout=1) as r: assert r.read()==b'ok'
                break
            except OSError: time.sleep(.1)
        else: raise RuntimeError('Server failed to start')
        try: urllib.request.urlopen(base+'/api/leads'); raise AssertionError('Unauthorized access accepted')
        except urllib.error.HTTPError as e: assert e.code==401
        req=urllib.request.Request(base+'/api/leads',data=b'{"name":"Synthetic smoke lead","consent":true}',headers={'Authorization':auth,'Content-Type':'application/json'})
        with urllib.request.urlopen(req) as r: assert json.load(r)['id']
        with urllib.request.urlopen(urllib.request.Request(base+'/',headers={'Authorization':auth})) as r: assert r.status==200
        print('PASS: health, unauthorized rejection, authenticated lead ingestion, dashboard HTML')
    finally: p.terminate(); p.wait(timeout=5)
