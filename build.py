from pathlib import Path
import argparse
import os
import tempfile
p=Path(__file__).parent
parser=argparse.ArgumentParser()
parser.add_argument('--output',default='index.html')
parser.add_argument('--modules',default='academy,vault,skills,jarvis')
parser.add_argument('--pwa',action='store_true')
args=parser.parse_args()
modules=args.modules.split(',') if args.modules else []
allowed_modules={'academy','vault','skills','jarvis'}
if len(set(modules))!=len(modules) or not set(modules)<=allowed_modules:
    parser.error('--modules must contain unique names from: '+', '.join(sorted(allowed_modules)))
t=(p/'private-base.html').read_text(encoding='utf-8')
t=t.replace('<html><head>','<html lang="en"><head><meta charset="utf-8">').replace('</style>',(p/'hq.css').read_text(encoding='utf-8')+'</style>').replace('</head>','<script src="/academy.js"></script></head>')
t=t.replace('onchange="s.notes','oninput="s.notes').replace('s.events=s.events.slice(0,300)','').replace('||catalog[1]).art','||catalog[0]).art')
t=t.replace("if(!Array.isArray(v.tasks)||!Array.isArray(v.wardrobe)||!v.stats||!v.notes)throw 0", "if(!Array.isArray(v.tasks)||!v.tasks.every(t=>Number.isSafeInteger(t.id)&&Number.isFinite(t.xp)&&areas.includes(t.area))||!Array.isArray(v.wardrobe)||!v.wardrobe.every(w=>['https:','http:'].includes(new URL(w.url).protocol))||!v.stats||!v.notes||!(v.customRewards||[]).every(r=>/^custom-[0-9]+$/.test(r.id)&&r.art==='custom'&&r.kind==='Custom'&&!r.url&&Number.isFinite(r.xp))||!(v.activityLog||[]).every(r=>Number.isFinite(r.xp))||!Object.values(v.days||{}).every(d=>d.plan&&Object.keys(d.plan).every(k=>/^[0-9]+$/.test(k))))throw 0")
a='}render();</script>'
if t.count(a)!=1:
    raise RuntimeError('Expected exactly one render script insertion point')
read=lambda name: (p/name).read_text(encoding='utf-8')
simulator=('action-first','galaxy','simulator-rank','simulator-fitting','development-engine')
t=t.replace('</style>',read('limitless.css')+'\n'+'\n'.join(read(f'{m}-upgrade.css') for m in modules if m!='jarvis')+'\n'+read('hq-polish.css')+'\n'+'\n'.join(read(f'{m}.css') for m in simulator)+'</style>',1)
for old,new in (
    ('<button onclick="clearInterval(timer)">Pause</button>', '<button id="focus-pause" onclick="pauseFocus()" disabled>Pause</button>'),
    ('<div class="big accent" id="clock"></div>', '<div class="big accent" id="clock" aria-label="Focus time remaining"></div><p id="focus-status" class="muted" role="status"></p>'),
    ("xp:Number($('points').value),done:false,pin:false});update()", "xp:Number($('points').value),done:false,pin:false});clearFormDraft('name','step','area','points');update()"),
    ("push({name,value,date:new Date().toLocaleDateString()});update()", "push({name,value,date:new Date().toLocaleDateString()});clearFormDraft('metric','value');update()"),
    ("price:$('price').value,url:url.href});update()", "price:$('price').value,url:url.href});clearFormDraft('item','price','url');update()"),
):
    if t.count(old)!=1:
        raise RuntimeError(f'Expected exactly one source marker: {old}')
    t=t.replace(old,new,1)
if args.pwa:
    t=t.replace('</head>','<link rel="manifest" href="/manifest.webmanifest"><meta name="theme-color" content="#10231c"></head>',1)
    t=t.replace('</body>',"<script>if('serviceWorker' in navigator) navigator.serviceWorker.register('/sw.js').catch(()=>{});</script></body>",1)
ui=read('hq-ui.js')
if ui.count('}boot();let lastDay')!=1:
    raise RuntimeError('Expected exactly one boot insertion point')
ui=ui.replace('}boot();let lastDay','}\n'+read('limitless-ui.js')+'\n'+'\n'.join(read(f'{m}-upgrade.js') for m in modules)+'\n'+'\n'.join(read(f'{m}.js') for m in simulator)+'\nboot();let lastDay')
t=t.replace(a,'}\n'+read('limitless-engine.js')+'\n'+ui+'\n</script>')
out=p/args.output
tmp=None
try:
    with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=out.parent,
                                     prefix=f'.{out.name}.',suffix='.tmp',delete=False) as f:
        tmp=Path(f.name)
        f.write(t)
    os.replace(tmp,out)
finally:
    if tmp is not None:
        tmp.unlink(missing_ok=True)
