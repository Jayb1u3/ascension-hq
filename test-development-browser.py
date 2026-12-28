from pathlib import Path
import os, re, runpy, subprocess, tempfile, threading
from http.server import ThreadingHTTPServer
root=Path(__file__).parent
f=runpy.run_path(str(root/'limitless-browser-check.py'))
probe='''<script>setTimeout(()=>{try{
const q=x=>document.querySelector(x), check=(ok,message)=>{if(!ok)throw Error(message)};go('Stats');
const map=q('#development-map');map.open=true;check(map.querySelectorAll('[aria-pressed]').length===10,'ten branches');
q('[data-development-id="professional"]').click();check(q('#development-map h3').textContent==='Clear handoffs','branch selection');
const form=q('#development-form'), x=form.elements; x.layer.value='knowledge';x.layer.dispatchEvent(new Event('change'));x.result.value='clear';x.schedule.checked=true;x.note.value='Explained <one> handoff';form.requestSubmit();
check(q('#development-status').textContent.includes('No XP') && xp()===0,'no xp');
check(q('#development-map').textContent.includes('Next optional recall:') && q('#development-map').textContent.includes('Explained <one>') && !q('#development-map one'),'date and escaped record');
check(document.documentElement.scrollWidth<=innerWidth,'overflow');document.body.dataset.development='pass';
}catch(e){document.body.dataset.development=String(e)}},900)</script>'''
def run_browser(args,profile):
 options={'capture_output':True,'timeout':45,'check':True}
 if os.name=='posix' and os.geteuid()==0:
  import pwd
  account=pwd.getpwnam('nobody')
  os.chown(profile,account.pw_uid,account.pw_gid)
  options.update(user=account.pw_uid,group=account.pw_gid)
 return subprocess.run(args,**options)
class H(f['H']):
 def do_GET(self):
  if self.path in ('/api/state','/academy.js'):return super().do_GET()
  if self.path in f['assets']:
   name,mime=f['assets'][self.path];return self.reply((root/name).read_text(encoding='utf8'),mime)
  self.reply((root/os.environ.get('HQ_TEST_HTML','test-ui-fixture.html')).read_text(encoding='utf8').replace('</body>',probe+'</body>'),'text/html;charset=utf-8')
if __name__=='__main__':
 server=ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=server.serve_forever,daemon=True).start()
 try:
  for w in (390,1280):
   f['H'].last=None
   with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
    args=[os.getenv('HQ_TEST_BROWSER',r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'),'--headless','--disable-gpu','--no-first-run','--user-data-dir='+d,f'--window-size={w},900','--virtual-time-budget=4500','--dump-dom',f'http://127.0.0.1:{server.server_port}/']
    out=run_browser(args,d).stdout
    verdict=re.findall(rb'data-development="[^"]+"',out);print(w,verdict)
    if verdict!=[b'data-development="pass"']:
     raise AssertionError(f'Development browser check failed at {w}px: {verdict}')
    if f['H'].last['development']['records'][0]['note']!='Explained <one> handoff':
     raise AssertionError('Expected development note was not persisted')
 finally:server.shutdown()
