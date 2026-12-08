"""Generate a local scientific dashboard. Review output before sharing."""
import argparse
import json
from pathlib import Path
from lab.panel_osl_math import construir,html_panel


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db",required=True)
    p.add_argument("--head")
    p.add_argument("--certificado")
    p.add_argument("--output",required=True,help="New output directory")
    a=p.parse_args()
    panel=construir(a.db,a.certificado,a.head)
    dest=Path(a.output)
    dest.mkdir(parents=True,exist_ok=False)
    (dest/"index.html").write_text(html_panel(panel),encoding="utf-8")
    (dest/"panel.json").write_text(json.dumps(panel,ensure_ascii=False,sort_keys=True,
         indent=2,allow_nan=False)+"\n",encoding="utf-8")
    print(json.dumps({"output":str(dest),"head":panel["registry_head"],
                      "sha256_panel":panel["sha256_panel"],"metricas":panel["metricas"]},
                      ensure_ascii=False,sort_keys=True))


if __name__=="__main__": main()
