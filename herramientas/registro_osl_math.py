"""Local registry CLI. Do not commit private SQLite evidence files."""
import argparse
import json
from pathlib import Path
from lab.registro_matematico import importar_m02, registrar, auditar, MAX_RECORD


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db",required=True)
    sub=p.add_subparsers(dest="action",required=True)
    sub.add_parser("iniciar")
    a=sub.add_parser("auditar")
    a.add_argument("--head")
    s=sub.add_parser("registrar")
    s.add_argument("archivo")
    args=p.parse_args()
    if args.action=="iniciar":
        importar_m02(args.db)
        state=auditar(args.db)
        result={"head":state["head"],"eventos":len(state["events"]),
                "registros":len(state["latest"])}
    elif args.action=="auditar":
        state=auditar(args.db,args.head)
        result={"head":state["head"],"eventos":len(state["events"]),
                "registros":len(state["latest"]),"ultimas_versiones":state["latest"]}
    else:
        def unique(pairs):
            out={}
            for k,v in pairs:
                if k in out: raise ValueError("duplicate JSON key")
                out[k]=v
            return out
        def bad(v): raise ValueError("nonfinite JSON constant")
        with Path(args.archivo).open("rb") as f:
            raw=f.read(MAX_RECORD+1)
        if len(raw)>MAX_RECORD: raise ValueError("request exceeds budget")
        req=json.loads(raw.decode("utf-8"),object_pairs_hook=unique,parse_constant=bad)
        if type(req) is not dict or set(req)!={"id","kind","evidence","source","links"}:
            raise ValueError("invalid request")
        result=registrar(args.db,req["id"],req["kind"],req["evidence"],req["source"],req["links"])
    print(json.dumps(result,sort_keys=True,ensure_ascii=False,indent=2,allow_nan=False))


if __name__=="__main__": main()
