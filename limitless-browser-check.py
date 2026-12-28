from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import json, os, subprocess, tempfile, threading
folder=Path(__file__).parent
fixture=dict(tasks=[dict(id=1,name='Write the outline',step='Draft three bullets',area='Academy',xp=40,pin=True,done=False)],stats={},notes={},wardrobe=[],reward='A book',target=100,photoHidden=True)
assets={'/hq.css':('hq.css','text/css'),'/hq-polish.css':('hq-polish.css','text/css'),
 '/limitless.css':('limitless.css','text/css'),'/development-engine.css':('development-engine.css','text/css'),
 '/limitless-engine.js':('limitless-engine.js','application/javascript'),
 '/limitless-ui.js':('limitless-ui.js','application/javascript'),
 '/development-engine.js':('development-engine.js','application/javascript')}
probe='''<script>setTimeout(()=>{try{const q=s=>document.querySelector(s);q('#play-today').click();q('[data-play-start="1"]').click();q('#play-evidence').value='Three bullets';q('#play-finish').click();if(xp()!==40||tally()[0]!==1||!q('#play-result').textContent.includes('+40 XP')||!q('#play-result').textContent.includes('Three bullets')||!s.limitless.evidence[1])throw Error('completion feedback');go('HQ');if(document.documentElement.scrollWidth>innerWidth)throw Error('overflow');document.body.dataset.limitless='pass'}catch(e){document.body.dataset.limitless=String(e)}},750)</script>'''
def run_browser(args,profile):
 options={'capture_output':True,'timeout':45}
 if os.name=='posix' and os.geteuid()==0:
  import pwd
  account=pwd.getpwnam('nobody')
  os.chown(profile,account.pw_uid,account.pw_gid)
  options.update(user=account.pw_uid,group=account.pw_gid)
 return subprocess.run(args,**options)
class H(BaseHTTPRequestHandler):
 def log_message(self,*args):pass
 def reply(self,b,t):
  self.send_response(200);self.send_header('Content-Type',t);self.end_headers();self.wfile.write(b.encode())
 def do_GET(self):
  if self.path=='/api/state':return self.reply(json.dumps(dict(state=fixture,rev=1)),'application/json')
  if self.path=='/academy.js':return self.reply('','application/javascript')
  if self.path in assets:
   name,mime=assets[self.path];return self.reply((folder/name).read_text(encoding='utf8'),mime)
  checks=probe
  if os.environ.get('HQ_TEST_JARVIS'):
   checks+= '''<script>setTimeout(()=>{try{go('JARVIS');const q=id=>document.getElementById(id);q('jarvis-question').value='Next move';jarvisMakeBrief();if(q('jarvis-export').value.includes('HQ context:'))throw Error('default overshare');q('jarvis-include').checked=true;jarvisMakeBrief();if(!q('jarvis-export').value.includes('earnedXP'))throw Error('missing opt-in context');document.body.dataset.jarvis='pass'}catch(e){document.body.dataset.jarvis=String(e)}},1250)</script>'''
  return self.reply((folder/os.environ.get('HQ_TEST_HTML','test-ui-fixture.html')).read_text(encoding='utf8').replace('</body>',checks+'</body>'),'text/html;charset=utf-8')
 def do_POST(self):
  H.last=json.loads(self.rfile.read(int(self.headers['Content-Length'])))['state'];self.reply('{"rev":2}','application/json')
if __name__=='__main__':
 server=ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=server.serve_forever,daemon=True).start()
 try:
  for width in (390,1280):
   H.last=None
   with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
    browser=os.environ.get('HQ_TEST_BROWSER',r'C:\Program Files\Google\Chrome\Application\chrome.exe')
    args=[browser,'--headless','--disable-gpu','--no-first-run','--user-data-dir='+d,'--window-size='+str(width)+',850','--virtual-time-budget=4500','--dump-dom',f'http://127.0.0.1:{server.server_port}/']
    result=run_browser(args,d)
    import re
    if result.returncode:
     raise RuntimeError(f'Browser exited {result.returncode}: {result.stderr.decode(errors="replace")[-2000:]}')
    report=re.findall(b'<body data-limitless="[^"]+"',result.stdout)
    print(width,report)
    if b'<body data-limitless="pass"' not in result.stdout:
     raise AssertionError(f'Limitless browser check failed at {width}px: {report}')
    if os.environ.get('HQ_TEST_JARVIS') and b'data-jarvis="pass"' not in result.stdout:
     raise AssertionError(f'JARVIS browser check failed at {width}px')
    if H.last is None or H.last['limitless']['evidence']['1']['note']!='Three bullets':
     raise AssertionError('Expected evidence was not persisted')
 finally:server.shutdown()
