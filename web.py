from flask import Flask, jsonify, render_template_string
import engine_v2 as kv

app = Flask(__name__)

PAGE = """<!DOCTYPE html><html lang=en><head><meta charset=UTF-8><meta name=viewport content="width=device-width,initial-scale=1.0"><title>KeyPool Dashboard</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}body{background:#0d1117;color:#c9d1d9;font-family:-apple-system,sans-serif;padding:20px}
h1{font-size:24px}.stats{display:flex;gap:16px;margin:16px 0}
.stat{padding:12px 20px;background:#161b22;border-radius:8px;border:1px solid #30363d}
.val{font-size:28px;font-weight:700}.lbl{font-size:12px;color:#8b949e}
.card{background:#161b22;border:1px solid #30363d;border-radius:8px;padding:16px;margin-bottom:12px}
.badge{padding:2px 8px;border-radius:12px;font-size:12px}
.a{background:#238636}.d{background:#da3633}.e{background:#9e6a03}
button{padding:6px 12px;border-radius:6px;border:none;cursor:pointer;font-size:12px;margin-right:4px}
.bt{background:#238636;color:#fff}.br{background:#da3633;color:#fff}
select,input{padding:8px 12px;background:#0d1117;border:1px solid #30363d;border-radius:6px;color:#c9d1d9;font-size:14px}
</style></head><body>
<h1>🔑 KeyPool</h1>
<div class=stats>
<div class=stat><div class=val id=a>-</div><div class=lbl>Active</div></div>
<div class=stat><div class=val id=d>-</div><div class=lbl>Dead</div></div>
<div class=stat><div class=val id=c>-</div><div class=lbl>Checks</div></div>
</div>
<div style="display:flex;gap:8px;margin-bottom:20px">
<select id=prov>{% for p in providers %}<option value="{{p}}">{{p}}</option>{% endfor %}</select>
<input id=key placeholder=sk-... style=flex:1>
<button class=bt onclick=addKey()>Add</button>
</div>
<div id=keys></div>
<script>
async function load(){let r=await fetch('/api');let d=await r.json()
document.getElementById('a').textContent=d.summary.active
document.getElementById('d').textContent=d.summary.dead
document.getElementById('c').textContent=d.summary.stats.checks
let h='';Object.entries(d.keys).forEach(([kid,info])=>{
let b=info.status==='active'?'a':info.status==='exhausted'?'e':'d'
h+=`<div class=card><b>${info.provider}</b> <span class="badge ${b}">${info.status}</span><br>
${kid} ${info.label||''}<br><small>${info.error||'ok'}</small><br>
<button class=bt onclick="test('${kid}')">Test</button>
<button class=br onclick="rotate('${kid}')">Rotate</button></div>`})
document.getElementById('keys').innerHTML=h}
async function addKey(){let p=document.getElementById('prov').value;let k=document.getElementById('key').value
await fetch('/add?provider='+p+'&key='+k);load()}
async function test(kid){await fetch('/test/'+kid);load()}
async function rotate(kid){await fetch('/rotate/'+kid);load()}
load()
</script></body></html>"""

@app.route('/')
def index():
    providers = sorted(kv.PROVIDERS.keys())
    return render_template_string(PAGE, providers=providers)

@app.route('/api')
def api():
    data = kv.load()
    return jsonify({"summary": kv.summary(), "keys": data["keys"]})

@app.route('/add')
def add():
    provider = __import__('flask').request.args.get('provider','')
    key = __import__('flask').request.args.get('key','')
    label = __import__('flask').request.args.get('label','')
    if provider in kv.PROVIDERS:
        kid = kv.add(provider, key, label)
        kv.test(kid)
    return jsonify({"ok": True})

@app.route('/test/<kid>')
def test(kid):
    s = kv.test(kid)
    return jsonify({"ok": True, "status": s})

@app.route('/rotate/<kid>')
def rotate(kid):
    new = kv.rotate(kid)
    return jsonify({"ok": True, "rotated": new[0] if new else None})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=9999, debug=False)
