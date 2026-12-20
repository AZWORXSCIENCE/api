"""In-process HTTP semantics pilot; intentionally no socket listener."""
from urllib.parse import parse_qsl
import re
from producer import Rejected, canonical, LIMIT

ROUTES=("/v0.1/health","/v0.1/graph/snapshot","/v0.1/graph/query","/v0.1/agents/run-records/{run_id}")
FIELDS={"snapshot_sha256","operation","concept_id","max_depth","max_results","include_target"}
REQUIRED=FIELDS-{"include_target","concept_id"}
def mapping(query):
    if re.search(r"%(?![0-9a-fA-F]{2})",query): raise Rejected("INVALID_INPUT")
    try: pairs=parse_qsl(query,keep_blank_values=True,strict_parsing=True,encoding="utf-8",errors="strict",max_num_fields=6)
    except (ValueError,UnicodeError): raise Rejected("INVALID_INPUT") from None
    values=dict(pairs)
    if len(values)!=len(pairs) or not REQUIRED<=values.keys() or not values.keys()<=FIELDS: raise Rejected("INVALID_INPUT")
    for k in ("max_depth","max_results"):
        if not re.fullmatch(r"0|[1-9][0-9]{0,3}",values[k]): raise Rejected("INVALID_INPUT")
        values[k]=int(values[k])
    if "include_target" in values:
        if values["include_target"] not in ("true","false") or values["operation"]!="learning_order": raise Rejected("INVALID_INPUT")
        values["include_target"]=values["include_target"]=="true"
    values.setdefault("concept_id",None)
    return dict(values,contract_id="knowledge-graph.query-spec.v0.1",schema_version="0.1.0")

def request(producer,method,target,*,headers=None,body=b"",deadline=None,cancelled=lambda:False):
    def response(status,value):
        b=canonical(value)
        if len(b)>LIMIT: raise Rejected("SIZE_LIMIT")
        return status,{"content-type":"application/json","cache-control":"no-store","x-content-type-options":"nosniff"},b
    def error(status,code): return response(status,{"error":code})
    try:
        if not isinstance(target,str) or len(target.encode())>8192: return error(414,"SIZE_LIMIT")
        if any(ord(c)<33 or ord(c)>126 for c in target) or "#" in target or not target.startswith("/"): return error(400,"INVALID_INPUT")
        if headers and any(k.lower() in ("origin","access-control-request-method") for k in headers): return error(403,"CROSS_ORIGIN_DISABLED")
        path,sep,query=target.partition("?")
        is_record=path.startswith("/v0.1/agents/run-records/")
        if path not in ROUTES[:3] and not is_record: return error(404,"NOT_FOUND")
        if method!="GET":
            status,h,b=error(405,"METHOD_NOT_ALLOWED"); h["allow"]="GET"; return status,h,b
        if body: return error(400,"BODY_NOT_ALLOWED")
        if sep and path!=ROUTES[2]: return error(400,"INVALID_INPUT")
        if cancelled(): return error(408,"CANCELLED")
        if path==ROUTES[0]: return response(200,{"ready":True,"version":"0.1.0"})
        if path==ROUTES[1]: return response(200,producer.metadata())
        if is_record: return response(200,producer.record(path.split("/")[-1] if re.fullmatch(r"/v0.1/agents/run-records/[a-z0-9.]+",path) else None))
        result=producer.query(mapping(query),deadline=deadline,cancelled=cancelled)
        status={"OK":200,"OK_EMPTY":200,"OK_TRUNCATED":200,"UNKNOWN_CONCEPT":404,"INVALID_INPUT":400,"UNSUPPORTED_SCHEMA":400,"INVALID_SNAPSHOT":409}.get(result["status"],500)
        return response(status,result)
    except Rejected as e:
        return error({"NOT_FOUND":404,"SNAPSHOT_MISMATCH":409,"DEADLINE":408,"CANCELLED":408,"SIZE_LIMIT":413,"INVALID_INPUT":400}.get(e.code,500),e.code)
    except Exception: return error(500,"INTERNAL_ERROR")

def app(producer):
    """ASGI adapter for in-process clients only; no listener entrypoint."""
    async def application(scope,receive,send):
        if scope.get("type")!="http": raise RuntimeError("HTTP only")
        raw_path=scope.get("raw_path",b"")
        query=scope.get("query_string",b"")
        try:
            target=raw_path.decode("ascii")+("?" + query.decode("ascii") if query else "")
            headers={}
            for k,v in scope.get("headers",[]):
                key=k.decode("ascii").lower()
                if key in ("origin","access-control-request-method"):headers[key]="present"
            body=b""
            more=True
            while more:
                event=await receive()
                if event["type"]=="http.disconnect":return
                body+=event.get("body",b"")
                if len(body)>8192:break
                more=event.get("more_body",False)
            status,h,b=request(producer,scope["method"],target,headers=headers,body=body)
        except (UnicodeError,KeyError,ValueError):
            status,h,b=400,{"content-type":"application/json","cache-control":"no-store"},b'{"error":"INVALID_INPUT"}'
        await send({"type":"http.response.start","status":status,"headers":[(k.encode(),v.encode()) for k,v in h.items()]})
        await send({"type":"http.response.body","body":b})
    return application
