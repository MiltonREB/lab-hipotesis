"""M04.8: append-only local evidence registry. No external engine execution."""
import hashlib
import json
import re
import sqlite3
from contextlib import closing
from pathlib import Path
from . import biblioteca_matematica as m02
from . import adaptador_erdos as erdos
from . import adaptador_packing as packing
from . import adaptador_ntt as ntt
from . import adaptador_q as q
from . import adaptador_lean as lean
from . import certificados_discretos as discreto
from . import certificados_historicos as historico

ZERO = "0"*64
MAX_RECORD = 2*1024*1024
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}")
SHA = re.compile(r"[0-9a-f]{64}")
KINDS = {"M02", "ERDOS", "PACKING", "NTT", "Q", "LEAN",
         "EXCLUSION", "OPTIMO_DISCRETO", "EXCLUSION_REGIONAL"}


def _json(v):
    return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False)


def _hash(v):
    return hashlib.sha256(_json(v).encode()).hexdigest()


def _keys(obj, keys):
    if type(obj) is not dict or set(obj)!=set(keys):
        raise ValueError("invalid evidence schema")


def _hex(v, limit):
    if type(v) is not str or len(v)>2*limit:
        raise ValueError("invalid hex artifact")
    b=bytes.fromhex(v)
    if b.hex()!=v:
        raise ValueError("noncanonical hex artifact")
    return b


def _evaluate(kind, e):
    if kind=="M02":
        return m02.evaluar(e)
    if kind=="ERDOS":
        return erdos.verificar_testigo(e)
    if kind=="PACKING":
        _keys(e,{"instance","witness","objective","cover"})
        return packing.verificar(e["instance"],e["witness"],e["objective"],e["cover"])
    if kind=="NTT":
        _keys(e,{"input_hex","output_hex"})
        return ntt.verificar(_hex(e["input_hex"],ntt.MAX_LENGTH),
                             _hex(e["output_hex"],4*(2*ntt.MAX_LENGTH-1)))
    if kind=="Q":
        _keys(e,{"qubits","gates","amplitudes"})
        return q.verificar(e["qubits"],e["gates"],e["amplitudes"])
    if kind=="LEAN":
        return lean.verificar(e)
    if kind=="EXCLUSION":
        return discreto.verificar_exclusion(e)
    if kind=="OPTIMO_DISCRETO":
        _keys(e,{"cert","mask"})
        return discreto.verificar_optimo(e["cert"],e["mask"])
    if kind=="EXCLUSION_REGIONAL":
        _keys(e,{"n","h","x","z","cert"})
        return historico.verificar_raiz(e["n"],e["h"],e["x"],e["z"],e["cert"])
    raise ValueError("unsupported kind")


def _connect(path):
    c=sqlite3.connect(path,timeout=10)
    c.execute("CREATE TABLE IF NOT EXISTS events(seq INTEGER PRIMARY KEY, body TEXT NOT NULL, digest TEXT NOT NULL UNIQUE)")
    return c


def _request(record_id,kind,evidence,source,links):
    if type(record_id) is not str or not ID.fullmatch(record_id) or type(kind) is not str or kind not in KINDS:
        raise ValueError("invalid record id or kind")
    _keys(source,{"reference","sha256"})
    if type(source["reference"]) is not str or not source["reference"].strip() or len(source["reference"])>1024:
        raise ValueError("invalid source reference")
    if source["sha256"] is not None and (type(source["sha256"]) is not str or not SHA.fullmatch(source["sha256"])):
        raise ValueError("invalid source digest")
    if type(links) is not list or len(links)>128:
        raise ValueError("invalid links")
    seen=set()
    for link in links:
        _keys(link,{"relation","digest"})
        if link["relation"] not in ("DEPENDE_DE","CONTRASTA_CON","RELACIONADO_CON") or type(link["digest"]) is not str or not SHA.fullmatch(link["digest"]):
            raise ValueError("invalid link")
        k=(link["relation"],link["digest"])
        if k in seen: raise ValueError("duplicate link")
        seen.add(k)
    request={"id":record_id,"kind":kind,"evidence":evidence,"source":source,"links":links}
    if len(_json(request).encode())>MAX_RECORD:
        raise ValueError("record exceeds budget")
    # Canonical JSON snapshot avoids mutable caller objects and normalizes keys.
    return json.loads(_json(request))


def _body(req,seq,previous,prior):
    result=_evaluate(req["kind"],req["evidence"])
    return {"schema":1,"seq":seq,"previous":previous,
            "version":1 if prior is None else prior["version"]+1,
            "supersedes":None if prior is None else prior["digest"],
            **req,"result":json.loads(_json(result)),
            "source_authentication":"NO_VERIFICADA","novelty":"NO_EVALUADA"}


def _audit(c,expected_head=None):
    previous=ZERO
    latest={}
    known=set()
    rows=[]
    for expected_seq,(seq,raw,digest) in enumerate(c.execute("SELECT seq,body,digest FROM events ORDER BY seq"),1):
        if seq!=expected_seq or len(raw.encode())>MAX_RECORD*4:
            raise ValueError("sequence or size invalid")
        event=json.loads(raw)
        if raw!=_json(event) or _hash(event)!=digest:
            raise ValueError("event digest mismatch")
        req=_request(event["id"],event["kind"],event["evidence"],event["source"],event["links"])
        prior=latest.get(req["id"])
        if prior is not None and prior["kind"]!=req["kind"]:
            raise ValueError("record kind changed")
        if any(link["digest"] not in known for link in req["links"]):
            raise ValueError("missing or future dependency")
        if _json(_body(req,seq,previous,prior))!=raw:
            raise ValueError("derived result or chain mismatch")
        event["digest"]=digest
        latest[req["id"]]=event
        known.add(digest)
        previous=digest
        rows.append(event)
    if expected_head is not None and previous!=expected_head:
        raise ValueError("external head mismatch")
    return {"events":rows,"latest":latest,"head":previous}


def registrar(path,record_id,kind,evidence,source,links=None):
    req=_request(record_id,kind,evidence,source,[] if links is None else links)
    with closing(_connect(path)) as c:
        with c:
            c.execute("BEGIN IMMEDIATE")
            state=_audit(c)
            prior=state["latest"].get(record_id)
            if prior is not None and prior["kind"]!=kind:
                raise ValueError("record kind cannot change")
            known={e["digest"] for e in state["events"]}
            if any(link["digest"] not in known for link in req["links"]):
                raise ValueError("unknown dependency")
            if prior is not None and all(prior[k]==v for k,v in req.items()):
                return prior
            seq=len(state["events"])+1
            body=_body(req,seq,state["head"],prior)
            raw=_json(body)
            if len(raw.encode())>MAX_RECORD*4:
                raise ValueError("event exceeds budget")
            digest=_hash(body)
            c.execute("INSERT INTO events(seq,body,digest) VALUES(?,?,?)",(seq,raw,digest))
            return {**body,"digest":digest}


def auditar(path,expected_head=None):
    if expected_head is not None and (type(expected_head) is not str or not SHA.fullmatch(expected_head)):
        raise ValueError("invalid external head")
    with closing(sqlite3.connect(Path(path).resolve().as_uri()+"?mode=ro",uri=True,timeout=10)) as c:
        c.execute("BEGIN")
        return _audit(c,expected_head)


def importar_m02(path):
    out=[]
    for r in m02.registros():
        out.append(registrar(path,r["id"],"M02",r,
                             {"reference":r["fuente"],"sha256":r["sha256_fuente"]}))
    return out
