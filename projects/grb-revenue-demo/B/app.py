"""Loopback-only synthetic application; not a production deployment."""
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import sqlite3

STATUSES = ("new", "in_progress", "done")
HTML = """<!doctype html><meta charset="utf-8"><title>Intake pilot</title>
<style>body{font:16px system-ui;max-width:760px;margin:36px auto;padding:16px;background:#fafafa}input,button,select{font:inherit;padding:8px}article{background:white;border:1px solid #ddd;padding:14px;margin:12px 0}#note{color:#8b2222}</style>
<h1>Intake pilot — synthetic</h1><p>Local requests</p>
<form id="create"><label>Title <input id="title" required maxlength="120"></label> <button>Add</button></form>
<p id="note" role="status"></p><section id="items"></section>
<script>
const statusValues=['new','in_progress','done'];
async function req(path,method='GET',body){let r=await fetch(path,{method,headers:{'Content-Type':'application/json'},body:body?JSON.stringify(body):undefined});let j=await r.json();if(!r.ok)throw Error(j.error);return j}
async function load(){let data=await req('/api/tickets');items.replaceChildren();for(let x of data){let a=document.createElement('article'), t=document.createElement('strong'), s=document.createElement('select');t.textContent=x.title+' #'+x.id; for(let v of statusValues){let o=document.createElement('option');o.value=v;o.textContent=v;s.append(o)}s.value=x.status;s.onchange=async()=>{try{await req('/api/tickets/'+x.id,'PATCH',{status:s.value});note.textContent='Saved'}catch(e){note.textContent=e.message;await load()}};a.append(t,document.createElement('br'),s);items.append(a)}}
let pending=null;create.onsubmit=async e=>{e.preventDefault();let value=title.value.trim();if(!pending||pending.title!==value)pending={title:value,key:crypto.randomUUID()};try{await req('/api/tickets','POST',pending);pending=null;title.value='';note.textContent='Saved';await load()}catch(e){note.textContent=e.message}};load().catch(e=>note.textContent=e.message)
</script>"""

def connect(db):
    con=sqlite3.connect(db,timeout=10)
    con.row_factory=sqlite3.Row
    return con

def init(db):
    with connect(db) as con:
        con.execute("CREATE TABLE IF NOT EXISTS tickets(id INTEGER PRIMARY KEY, key TEXT UNIQUE NOT NULL, title TEXT NOT NULL, status TEXT NOT NULL CHECK(status IN ('new','in_progress','done')))")
        
def row(r):
    return {"id":r["id"],"title":r["title"],"status":r["status"]}

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def send(self,status,val):
        b=json.dumps(val,ensure_ascii=False).encode()
        self.send_response(status);self.send_header("Content-Type","application/json; charset=utf-8");self.send_header("Content-Length",str(len(b)));self.end_headers();self.wfile.write(b)
    def data(self):
        try:
            if self.headers.get_content_type()!="application/json":raise ValueError()
            n=int(self.headers.get("Content-Length","0"))
            if not 0<n<=4096:raise ValueError()
            x=json.loads(self.rfile.read(n))
            if not isinstance(x,dict):raise ValueError()
            return x
        except (ValueError,TypeError):
            self.send(400,{"error":"Invalid JSON"});return None
    def do_GET(self):
        if self.path=="/":
            b=HTML.encode();self.send_response(200);self.send_header("Content-Type","text/html; charset=utf-8");self.send_header("Content-Length",str(len(b)));self.end_headers();self.wfile.write(b)
        elif self.path=="/api/tickets":
            with connect(self.server.db) as con:self.send(200,[row(r) for r in con.execute("SELECT * FROM tickets ORDER BY id")])
        else:self.send(404,{"error":"Not found"})
    def do_POST(self):
        if self.path!="/api/tickets":return self.send(404,{"error":"Not found"})
        data=self.data()
        if data is None:return
        title,key=data.get("title"),data.get("key")
        if type(title)!=str or not 1<=len(title.strip())<=120 or type(key)!=str or not 1<=len(key)<=128:return self.send(400,{"error":"Invalid title or key"})
        title=title.strip()
        with connect(self.server.db) as con:
            con.execute("BEGIN IMMEDIATE")
            existing=con.execute("SELECT * FROM tickets WHERE key=?", (key,)).fetchone()
            if existing:
                # Existing key denotes the original submission, never a new intent.
                if existing['title']!=title:return self.send(409,{"error":"Idempotency key already used for a different title"})
                return self.send(200,row(existing))
            cur=con.execute("INSERT INTO tickets(key,title,status) VALUES (?,?,'new')",(key,title))
            result=row(con.execute("SELECT * FROM tickets WHERE id=?",(cur.lastrowid,)).fetchone())
            con.commit()
        self.send(201,result)
    def do_PATCH(self):
        parts=self.path.split("/")
        if len(parts)!=4 or parts[:3]!=["","api","tickets"] or not parts[3].isdigit() or len(parts[3])>18:return self.send(404,{"error":"Not found"})
        data=self.data()
        if data is None:return
        status=data.get("status")
        if status not in STATUSES:return self.send(400,{"error":"Invalid status"})
        with connect(self.server.db) as con:
            cur=con.execute("UPDATE tickets SET status=? WHERE id=?",(status,int(parts[3])))
            if not cur.rowcount:return self.send(404,{"error":"Not found"})
            result=row(con.execute("SELECT * FROM tickets WHERE id=?",(int(parts[3]),)).fetchone())
            con.commit()
        self.send(200,result)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--db",required=True);p.add_argument("--port",type=int,default=0);args=p.parse_args()
    db=str(Path(args.db).resolve());init(db)
    server=ThreadingHTTPServer(("127.0.0.1",args.port),Handler);server.db=db
    print(server.server_address[1],flush=True);server.serve_forever()
