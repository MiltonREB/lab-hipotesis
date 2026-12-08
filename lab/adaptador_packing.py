"""Independent unweighted set-packing v1 witness and upper-bound checker."""
import hashlib
import json
from pathlib import Path

MAX_CANDIDATES = 100000
MAX_BYTES = 16 * 1024 * 1024
MAX_MEMBERSHIPS = 1000000


def _identifier(v):
    if type(v) is int and -(1<<63) <= v < (1<<63):
        return v
    if type(v) is str and 0 < len(v) <= 256 and v.strip():
        return v
    raise ValueError("invalid identifier")


def _table(instance):
    if type(instance) is not dict or type(instance.get("version")) is not int or instance["version"] != 1 or instance.get("domain") != "packing":
        raise ValueError("unsupported packing model")
    p = instance.get("parameters")
    if type(p) is not dict or set(p) != {"candidates"}:
        raise ValueError("unsupported parameters")
    rows = p["candidates"]
    if type(rows) is not list or not 0 < len(rows) <= MAX_CANDIDATES:
        raise ValueError("invalid candidate count")
    table = {}
    count = 0
    for r in rows:
        if type(r) is not dict or set(r) != {"id", "resources"}:
            raise ValueError("invalid candidate")
        i = _identifier(r["id"])
        resources = r["resources"]
        if i in table or type(resources) is not list or not resources:
            raise ValueError("duplicate candidate or empty resources")
        count += len(resources)
        if count > MAX_MEMBERSHIPS:
            raise ValueError("membership budget exceeded")
        s = {_identifier(v) for v in resources}
        if len(s) != len(resources):
            raise ValueError("duplicate resource")
        table[i] = s
    return table


def verificar(instance, witness, objective, cover=None):
    """A hitting set of resources gives an upper bound on disjoint nonempty sets."""
    table = _table(instance)
    if type(witness) is not list or len(witness) > len(table) or type(objective) is not int or objective != len(witness):
        raise ValueError("invalid witness or objective")
    used, seen = set(), set()
    for i in witness:
        i = _identifier(i)
        if i not in table or i in seen or used & table[i]:
            raise ValueError("unknown candidate, duplicate or collision")
        seen.add(i)
        used.update(table[i])
    bound = len(table)
    method = "CANDIDATE_COUNT"
    if cover is not None:
        if type(cover) is not list or len(cover) > MAX_MEMBERSHIPS:
            raise ValueError("invalid cover")
        resources = {_identifier(v) for v in cover}
        universe = set().union(*table.values())
        if len(resources) != len(cover) or not resources <= universe or not all(s & resources for s in table.values()):
            raise ValueError("invalid or incomplete cover")
        if len(resources) <= bound:
            bound = len(resources)
            method = "RESOURCE_HITTING_SET"
    canonical = {"domain": "packing", "version": 1, "parameters": instance["parameters"]}
    sha = hashlib.sha256(json.dumps(canonical,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode()).hexdigest()
    return {"modelo":"unweighted-set-packing-v1", "estado":"OPTIMO_EXACTO" if bound == objective else "FACTIBLE_VERIFICADO",
            "objetivo":objective,"cota_inferior":objective,"cota_superior":bound,
            "brecha_absoluta":bound-objective,"metodo_cota":method,
            "candidatos":len(table),"sha256_modelo":sha,"novedad":"NO_EVALUADA"}


def leer_instancia(path):
    def unique(pairs):
        out = {}
        for k,v in pairs:
            if k in out: raise ValueError("duplicate JSON key")
            out[k] = v
        return out
    with Path(path).open("rb") as f:
        raw = f.read(MAX_BYTES+1)
    if len(raw)>MAX_BYTES:
        raise ValueError("file budget exceeded")
    def reject_constant(value):
        raise ValueError("nonfinite JSON constant")
    obj = json.loads(raw.decode("utf-8"),object_pairs_hook=unique,parse_constant=reject_constant)
    _table(obj)
    return obj, hashlib.sha256(raw).hexdigest()
