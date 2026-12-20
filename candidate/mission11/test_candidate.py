import asyncio,json,os,time,unittest
from pathlib import Path
from urllib.parse import urlencode
from unittest.mock import patch
from producer import Producer,SNAPSHOT
from api import request,app,ROUTES
class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p=Producer(os.environ["KG_ROOT"],os.environ["AGENTS_ROOT"])
        cls.cid=cls.p.snapshot["topological_order"][0]
    def req(self,path,method="GET",**kw):
        s,h,b=request(self.p,method,path,**kw);return s,h,json.loads(b)
    def q(self,op="get_node",**kw):
        q=dict(snapshot_sha256=SNAPSHOT,operation=op,concept_id=self.cid,max_depth=0 if op=="get_node" else 4,max_results=1 if op=="get_node" else 32);q.update(kw)
        return "/v0.1/graph/query?"+urlencode(q)
    def test_API_01(self):
        d=json.loads(Path(__file__).with_name("openapi.json").read_text())
        self.assertEqual(set(d["paths"]),set(ROUTES));self.assertEqual(d["openapi"],"3.1.2")
        for v in d["paths"].values():self.assertEqual(set(v),{"get"})
    def test_API_02(self):self.assertEqual(self.req(ROUTES[0])[2],{"ready":True,"version":"0.1.0"})
    def test_API_03(self):
        d=self.req(ROUTES[1])[2];self.assertEqual(d["snapshot_sha256"],SNAPSHOT);self.assertEqual((d["node_count"],d["edge_count"]),(96,188));self.assertEqual(d["governance"]["license"],"NOASSERTION")
    def test_API_04(self):self.assertEqual(self.req(self.q())[2]["ordered_concept_ids"],[self.cid])
    def test_API_05(self):
        for op in ("prerequisites","dependents","learning_order"):
            s,h,b=self.req(self.q(op));self.assertEqual(b,self.p.graph.query(self.p.snapshot,dict(contract_id="knowledge-graph.query-spec.v0.1",schema_version="0.1.0",snapshot_sha256=SNAPSHOT,operation=op,concept_id=self.cid,max_depth=4,max_results=32)))
    def test_API_06(self):
        self.assertEqual(self.req(self.q("prerequisites"))[2]["status"],"OK_EMPTY")
        s,h,b=self.req(self.q(concept_id="math.unknown.concept"));self.assertEqual((s,b["status"]),(404,"UNKNOWN_CONCEPT"))
    def test_API_07(self):
        s,h,b=self.req(self.q("dependents",max_results=1));self.assertTrue(b["truncated"]);self.assertEqual(self.req(self.q("dependents",max_depth=65))[0],400)
    def test_API_08(self):
        self.assertEqual(self.req(self.q(snapshot_sha256="0"*64))[0],409);self.assertEqual(self.req(self.q()+"&schema_version=9")[0],400)
    def test_API_09(self):
        for suffix in ("&max_depth=1","&bad=1","&include_target=true","&x=%GG","&x="+"z"*9000):self.assertIn(self.req(self.q()+suffix)[0],(400,414))
    def test_API_10(self):
        self.assertEqual(self.req("/unknown")[0],404);self.assertEqual(self.req(ROUTES[0],"POST")[0],405);self.assertEqual(self.req(ROUTES[1],"GET",body=b"{}")[0],400)
    def test_API_11(self):
        for k in self.p.records:self.assertEqual(self.req("/v0.1/agents/run-records/"+k)[2],self.p.record(k))
    def test_API_12(self):
        for k in ("missing","../x","%2e%2e","https://x"):self.assertEqual(self.req("/v0.1/agents/run-records/"+k)[0],404)
    def test_API_13(self):
        self.assertEqual(self.req(self.q())[1]["content-type"],"application/json")
        with patch.object(self.p,"query",side_effect=RuntimeError("private trace")):self.assertEqual(self.req(self.q())[2],{"error":"INTERNAL_ERROR"})
    def test_API_14(self):
        self.assertEqual(self.req(self.q(),deadline=time.monotonic()-1)[0],408)
        self.assertEqual(self.req(self.q(),cancelled=lambda:True)[0],408)
        with patch("producer.LIMIT",10): self.assertEqual(self.req(self.q())[0],413)
        events=iter((False,False,True))
        self.assertEqual(self.req(self.q(),cancelled=lambda:next(events,True))[0],408)
    def test_API_15(self):
        self.assertEqual(self.req(ROUTES[0],headers={"origin":"https://example.invalid"})[0],403)
        self.assertNotIn("access-control-allow-origin",self.req(ROUTES[0])[1])
    def test_API_16(self):
        async def smoke():
            sent=[]
            async def receive():return {"type":"http.request","body":b"","more_body":False}
            async def send(event):sent.append(event)
            await app(self.p)({"type":"http","method":"GET","raw_path":b"/v0.1/health","query_string":b"","headers":[]},receive,send)
            self.assertEqual(sent[0]["status"],200)
            self.assertEqual(json.loads(sent[1]["body"]),{"ready":True,"version":"0.1.0"})
        asyncio.run(smoke());self.assertEqual(self.req(self.q()),self.req(self.q()))
    def test_deadline_after_producer_completes(self):
        original=self.p.graph.query
        def late(*args):
            result=original(*args);time.sleep(.04);return result
        with patch.object(self.p.graph,"query",side_effect=late):
            s,h,b=self.req(self.q(),deadline=time.monotonic()+.02)
        self.assertEqual((s,b),(408,{"error":"DEADLINE"}))
    def test_inprocess_disconnect_and_no_socket(self):
        async def disconnect():
            sent=[]
            async def receive():return {"type":"http.disconnect"}
            async def send(event):sent.append(event)
            await app(self.p)({"type":"http","method":"GET","raw_path":b"/v0.1/health","query_string":b"","headers":[]},receive,send)
            self.assertEqual(sent,[])
        asyncio.run(disconnect())
        with patch("socket.socket",side_effect=AssertionError("network not allowed")):
            self.assertEqual(self.req(self.q())[0],200)
            self.assertEqual(self.req("/v0.1/agents/run-records/https://unknown")[0],404)
if __name__=="__main__":unittest.main()
