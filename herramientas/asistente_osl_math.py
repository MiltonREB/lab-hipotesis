"""Read-only research query interface, suitable for a future LLM adapter."""
import argparse
import json
from lab.asistente_osl_math import consultar,MODES


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db",required=True)
    p.add_argument("--head")
    p.add_argument("--certificado")
    p.add_argument("--limite",type=int,default=10)
    p.add_argument("modo",choices=MODES)
    p.add_argument("consulta",nargs="?",default="")
    a=p.parse_args()
    r=consultar(a.db,a.modo,a.consulta,a.limite,a.certificado,a.head)
    print(json.dumps(r,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False))


if __name__=="__main__": main()
