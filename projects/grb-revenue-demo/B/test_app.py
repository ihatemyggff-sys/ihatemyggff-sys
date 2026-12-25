import concurrent.futures
import json, os, pathlib, subprocess, sys, tempfile, time, unittest, urllib.request, urllib.error

ROOT=pathlib.Path(__file__).parent
class Integration(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db=str(pathlib.Path(self.tmp.name)/"test.db");self.proc=None
        self.addCleanup(self.stop)
        self.start()
    def start(self):
        self.proc=subprocess.Popen([sys.executable,"-B",str(ROOT/"app.py"),"--db",self.db,"--port","0"],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
        self.port=int(self.proc.stdout.readline().strip())
    def stop(self):
        if self.proc is not None:
            self.proc.kill();self.proc.communicate(timeout=5);self.proc=None
    def request(self,path,method="GET",body=None):
        data=json.dumps(body).encode() if body is not None else None
        req=urllib.request.Request("http://127.0.0.1:"+str(self.port)+path,data,{"Content-Type":"application/json"},method=method)
        try:
            with urllib.request.urlopen(req,timeout=5) as r:return r.status,json.loads(r.read())
        except urllib.error.HTTPError as e:return e.code,json.loads(e.read())
    def test_conflicting_retry(self):
        status,one=self.request("/api/tickets","POST",{"title":"Alpha","key":"k"})
        self.assertEqual(status,201)
        status,two=self.request("/api/tickets","POST",{"title":"Beta","key":"k"})
        self.assertEqual(status,409)
        self.assertEqual(self.request("/api/tickets")[1],[one])
    def test_parallel_retries(self):
        body={"title":"Synthetic ticket","key":"unique"}
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            result=list(pool.map(lambda _:self.request("/api/tickets","POST",body),range(8)))
        self.assertEqual(sum(r[0]==201 for r in result),1)
        self.assertEqual(len({r[1]["id"] for r in result}),1)
        self.assertEqual(len(self.request("/api/tickets")[1]),1)
    def test_validation(self):
        for body in [{"title":"","key":"k"},{"title":123,"key":"k"},{"title":"A","key":""}]:
            self.assertEqual(self.request("/api/tickets","POST",body)[0],400)
        self.assertEqual(self.request("/api/tickets/999","PATCH",{"status":"done"})[0],404)
        self.assertEqual(self.request("/api/tickets/1","PATCH",{"status":"garbage"})[0],400)
    def test_real_kill_restart(self):
        b={"title":"Survives kill","key":"replay"}
        _,ticket=self.request("/api/tickets","POST",b);p="/api/tickets/"+str(ticket["id"])
        self.assertEqual(self.request(p,"PATCH",{"status":"done"})[1]["status"],"done")
        self.stop();self.start()
        self.assertEqual(self.request("/api/tickets")[1],[dict(ticket,status="done")])
        self.assertEqual(self.request("/api/tickets","POST",b),(200,dict(ticket,status="done")))
        self.assertEqual(len(self.request("/api/tickets")[1]),1)
        self.assertEqual(self.request(p,"PATCH",{"status":"done"})[1]["status"],"done")
    def test_ui(self):
        with urllib.request.urlopen("http://127.0.0.1:"+str(self.port)+"/",timeout=5) as r:
            self.assertEqual(r.status,200);self.assertIn(b"Intake pilot",r.read())
if __name__=="__main__":unittest.main(verbosity=2)
