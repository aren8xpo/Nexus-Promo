#!/usr/bin/env python3
import json,os,sqlite3,uuid
from datetime import datetime,timezone
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
ROOT=Path(__file__).resolve().parent
DATA=ROOT/"data";DATA.mkdir(exist_ok=True);DB=DATA/"nexus_promo.sqlite3"
HOST=os.environ.get("NEXUS_PROMO_HOST","127.0.0.1");PORT=int(os.environ.get("NEXUS_PROMO_PORT","8766"))
def dbopen():
 d=sqlite3.connect(DB);d.row_factory=sqlite3.Row
 d.execute("""CREATE TABLE IF NOT EXISTS drafts(id TEXT PRIMARY KEY,title TEXT NOT NULL,video_url TEXT DEFAULT '',description TEXT DEFAULT '',tags TEXT DEFAULT '',hashtags TEXT DEFAULT '',pinned_comment TEXT DEFAULT '',status TEXT DEFAULT 'draft',created_at TEXT NOT NULL,updated_at TEXT NOT NULL)""");d.commit();return d
PAGE="""<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#090d18"><title>NEXUS PROMO</title><style>
:root{color-scheme:dark;--bg:#090d18;--line:#263750;--cyan:#42e8ff;--muted:#91a2bb}*{box-sizing:border-box}body{margin:0;background:radial-gradient(ellipse at 80% -10%,#172d4c,transparent 45%),var(--bg);color:#edf5ff;font:15px system-ui}header{padding:20px 5%;border-bottom:1px solid var(--line);display:flex;justify-content:space-between}.logo{font-weight:900;letter-spacing:3px;color:var(--cyan);font-size:20px}.sub,small{color:var(--muted);font-size:12px}main{max-width:1050px;margin:auto;padding:22px 16px}.status,.panel{background:#111a2b;border:1px solid var(--line);border-radius:14px;padding:16px;margin-bottom:16px}.status{display:flex;justify-content:space-between;flex-wrap:wrap}.layout{display:grid;grid-template-columns:1.5fr 1fr;gap:16px}.panel{min-width:0}h1{font-size:22px;margin:0}h2{font-size:16px;color:var(--cyan)}p{color:var(--muted);line-height:1.5}label{display:block;margin:13px 0 6px;color:#b8c8dd;font-size:13px}input,textarea{width:100%;background:#09111e;color:white;border:1px solid #30445f;border-radius:9px;padding:12px;font:inherit}textarea{min-height:90px}button{border:0;border-radius:9px;padding:12px 16px;background:linear-gradient(90deg,#14b8d4,#7c5ce7);color:white;font-weight:bold;margin:12px 6px 0 0}.secondary{background:#1a2b43;border:1px solid #38506e}.draft{padding:12px 0;border-bottom:1px solid var(--line)}.tag{font-size:11px;color:#6ee7f9;border:1px solid #256779;padding:4px 8px;border-radius:20px}.notice{font-size:12px;border-left:2px solid #a78bfa;padding-left:10px;color:var(--muted)}#message{color:var(--cyan);min-height:20px}@media(max-width:720px){.layout{grid-template-columns:1fr}}
</style></head><body><header><div><div class="logo">NEXUS PROMO</div><div class="sub">LOCAL CREATOR WORKSPACE</div></div><span class="tag">APPROVAL MODE</span></header><main><div class="status"><b id="health">Checking local service…</b><span class="sub">Private local dashboard · Port 8766</span></div><div class="layout"><section class="panel"><h1>Promotion draft studio</h1><p>Prepare metadata and campaign copy for your own YouTube releases. Nothing is published here.</p><form id="f"><label>Video / campaign title *</label><input id="title" required maxlength="180" placeholder="Song or video title"><label>YouTube URL (optional)</label><input id="url" type="url" placeholder="https://www.youtube.com/watch?v=…"><label>Description</label><textarea id="description"></textarea><label>Hashtags</label><input id="hashtags" placeholder="#OriginalMusic #NewMusic"><label>YouTube tags (comma-separated)</label><input id="tags" placeholder="original song, independent music"><label>Suggested pinned comment</label><textarea id="comment"></textarea><button type="submit">Save draft</button><button class="secondary" type="reset">Clear</button></form><div id="message"></div><p class="notice">Approval-first: this version stores drafts locally. It does not post, buy views, automate comments, or create artificial engagement.</p></section><aside class="panel"><h2>Saved campaigns</h2><div id="drafts">Loading…</div><button class="secondary" id="refresh">Refresh</button><h2>Build status</h2><p>Dashboard online<br>Storage: local SQLite<br>External accounts: disconnected<br>Publishing: disabled</p></aside></div></main><script>
const el=id=>document.getElementById(id);
async function api(path,opt){let r=await fetch(path,Object.assign({headers:{'Content-Type':'application/json'}},opt||{}));let j=await r.json();if(!r.ok)throw Error(j.error||r.statusText);return j}
function esc(s){return String(s||'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
async function load(){try{let s=await api('/api/status');el('health').textContent='● Local service online · '+s.version;let d=await api('/api/drafts');el('drafts').innerHTML=d.drafts.length?d.drafts.map(x=>'<div class="draft"><b>'+esc(x.title)+'</b><br><small>'+esc(x.updated_at)+' · '+esc(x.status)+'</small><br><button class="secondary" onclick="copyDraft(\\''+x.id+'\\')">Copy metadata</button><button class="secondary" onclick="removeDraft(\\''+x.id+'\\')">Delete</button></div>').join(''):'<p>No drafts saved yet.</p>'}catch(e){el('health').textContent='Service error';el('drafts').textContent=e.message}}
el('f').onsubmit=async e=>{e.preventDefault();let p={title:el('title').value,video_url:el('url').value,description:el('description').value,hashtags:el('hashtags').value,tags:el('tags').value,pinned_comment:el('comment').value};try{await api('/api/drafts',{method:'POST',body:JSON.stringify(p)});el('message').textContent='Draft saved on this device.';el('f').reset();load()}catch(x){el('message').textContent=x.message}};
el('refresh').onclick=load;
window.removeDraft=async id=>{if(confirm('Delete this local draft?')){await api('/api/drafts/'+id,{method:'DELETE'});load()}};
window.copyDraft=async id=>{let x=(await api('/api/drafts/'+id)).draft;let t=[x.title,x.video_url,x.description,x.hashtags,x.tags,x.pinned_comment].join('\\n\\n');await navigator.clipboard.writeText(t);alert('Metadata copied.')};
load();
</script></body></html>"""
class H(BaseHTTPRequestHandler):
 def log_message(self,*a):print("%s - %s"%(self.address_string(),a[0]%a[1:]))
 def out(self,x,status=200):
  b=json.dumps(x,ensure_ascii=False).encode();self.send_response(status);self.send_header("Content-Type","application/json; charset=utf-8");self.send_header("Content-Length",str(len(b)));self.send_header("Cache-Control","no-store");self.end_headers();self.wfile.write(b)
 def body(self):
  n=int(self.headers.get("Content-Length","0"))
  if n>1000000:raise ValueError("Request too large")
  return json.loads(self.rfile.read(n) or b"{}")
 def do_GET(self):
  p=urlparse(self.path).path
  if p=="/" or p=="/index.html":
   b=PAGE.encode();self.send_response(200);self.send_header("Content-Type","text/html; charset=utf-8");self.send_header("Content-Length",str(len(b)));self.end_headers();self.wfile.write(b);return
  if p=="/api/status":return self.out({"ok":True,"version":"0.1.0","publishing_enabled":False,"storage":"sqlite"})
  if p=="/api/drafts":
   with dbopen() as d:rows=d.execute("SELECT * FROM drafts ORDER BY updated_at DESC").fetchall()
   return self.out({"drafts":[dict(x) for x in rows]})
  if p.startswith("/api/drafts/"):
   with dbopen() as d:row=d.execute("SELECT * FROM drafts WHERE id=?",(p.rsplit("/",1)[-1],)).fetchone()
   return self.out({"draft":dict(row)} if row else {"error":"Draft not found"},200 if row else 404)
  return self.out({"error":"Not found"},404)
 def do_POST(self):
  if urlparse(self.path).path!="/api/drafts":return self.out({"error":"Not found"},404)
  try:
   x=self.body();title=str(x.get("title","")).strip()
   if not title:return self.out({"error":"Title is required"},400)
   now=datetime.now(timezone.utc).isoformat(timespec="seconds");did=uuid.uuid4().hex
   vals=[title,str(x.get("video_url",""))[:500],str(x.get("description",""))[:10000],str(x.get("tags",""))[:2000],str(x.get("hashtags",""))[:1000],str(x.get("pinned_comment",""))[:3000]]
   with dbopen() as d:d.execute("INSERT INTO drafts(id,title,video_url,description,tags,hashtags,pinned_comment,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?)",(did,*vals,now,now))
   return self.out({"ok":True,"id":did},201)
  except Exception as e:return self.out({"error":str(e)},400)
 def do_DELETE(self):
  p=urlparse(self.path).path
  if not p.startswith("/api/drafts/"):return self.out({"error":"Not found"},404)
  with dbopen() as d:c=d.execute("DELETE FROM drafts WHERE id=?",(p.rsplit("/",1)[-1],))
  return self.out({"ok":True,"deleted":c.rowcount>0})
if __name__=="__main__":
 dbopen();print("NEXUS PROMO at http://%s:%s"%(HOST,PORT),flush=True);ThreadingHTTPServer((HOST,PORT),H).serve_forever()
