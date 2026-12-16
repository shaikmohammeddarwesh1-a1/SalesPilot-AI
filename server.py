"""Small dependency-free JSON HTTP router for the single-process demo."""
import json, re, threading, os, base64, hmac
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
local=threading.local()
class Request:
    def get_json(self): return local.body
request=Request()
# Support object or array responses.
def jsonify(*args,**kwargs): return args[0] if args else kwargs
def send_from_directory(path,name): return (Path(path)/name).read_text(encoding='utf-8'), 'text/html; charset=utf-8'
class App:
    def __init__(self,*args): self.routes=[]
    def route(self,method,path):
        def register(fn):
            self.routes.append((method,re.compile('^'+re.sub(r'<(\w+)>',r'(?P<\1>[^/]+)',path)+'$'),fn)); return fn
        return register
    def get(self,path): return self.route('GET',path)
    def post(self,path): return self.route('POST',path)
    def errorhandler(self,*args): return lambda fn:fn
    def dispatch(self,method,path,body=None):
        local.body=body or {}
        for verb,pattern,fn in self.routes:
            match=pattern.fullmatch(path)
            if verb==method and match:
                try: return fn(**match.groupdict()),200
                except (ValueError,KeyError,TypeError) as e: return {'error':str(e)},400
        return {'error':'Not found'},404
    def run(self,host,port,**kwargs):
        app=self
        password=os.getenv("DEMO_PASSWORD", "")
        if host not in ("127.0.0.1", "localhost", "::1") and not password:
            raise RuntimeError("DEMO_PASSWORD is required for non-local hosting")
        expected="Basic "+base64.b64encode(("demo:"+password).encode()).decode()
        class Handler(BaseHTTPRequestHandler):
            def handle_request(self):
                if urlsplit(self.path).path == "/health" and self.command == "GET":
                    self.send_response(200); self.end_headers(); self.wfile.write(b"ok"); return
                if password and not hmac.compare_digest(self.headers.get("Authorization", "").encode(),expected.encode()):
                    self.send_response(401); self.send_header("WWW-Authenticate", 'Basic realm="SalesPilot demo"'); self.end_headers(); return
                try:
                    size=int(self.headers.get('Content-Length',0))
                    if size>65536: raise ValueError('Request too large')
                    body=json.loads(self.rfile.read(size)) if size else {}
                    if not isinstance(body,dict): raise ValueError('Expected JSON object')
                    data,status=app.dispatch(self.command,urlsplit(self.path).path,body)
                except ValueError as e: data,status={'error':str(e)},400
                except Exception: data,status={'error':'Internal server error'},500
                if isinstance(data,tuple): content,kind=data; raw=content.encode()
                else: raw=json.dumps(data).encode(); kind='application/json'
                self.send_response(status); self.send_header('Content-Type',kind); self.send_header('Content-Length',str(len(raw))); self.send_header('Cache-Control','no-store'); self.end_headers(); self.wfile.write(raw)
            do_GET=do_POST=handle_request
        print(f'SalesPilot listening at http://{host}:{port}',flush=True)
        ThreadingHTTPServer((host,port),Handler).serve_forever()
