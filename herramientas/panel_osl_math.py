"""Generate a local scientific dashboard. Review output before sharing."""
import argparse
import json
from pathlib import Path
from lab.panel_osl_math import construir,html_panel
from lab.grafo_osl_math import construir_grafo,html_grafo
from lab.explorador_certificados import explorar,html_certificados


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db",required=True)
    p.add_argument("--head")
    p.add_argument("--certificado")
    p.add_argument("--output",required=True,help="New output directory")
    p.add_argument("--grafo",action="store_true",help="Include typed provenance graph")
    p.add_argument("--certificados",action="store_true",help="Include certificate explorer")
    a=p.parse_args()
    panel=construir(a.db,a.certificado,a.head)
    graph=construir_grafo(a.db,a.certificado,panel["registry_head"]) if a.grafo else None
    if graph is not None and graph["sha256_panel"]!=panel["sha256_panel"]:
        raise ValueError("panel/graph snapshot mismatch")
    certs=explorar(a.db,a.certificado,panel["registry_head"]) if a.certificados else None
    if certs is not None and certs["sha256_panel"]!=panel["sha256_panel"]:
        raise ValueError("panel/certificates snapshot mismatch")
    html=html_panel(panel)
    if graph is not None:
        html=html.replace("</header>",'<p><a href="grafo.html">Consultar grafo de relaciones</a></p></header>',1)
    if certs is not None:
        html=html.replace("</header>",'<p><a href="certificados.html">Explorar certificados</a></p></header>',1)
    dest=Path(a.output)
    dest.mkdir(parents=True,exist_ok=False)
    (dest/"index.html").write_text(html,encoding="utf-8")
    (dest/"panel.json").write_text(json.dumps(panel,ensure_ascii=False,sort_keys=True,
         indent=2,allow_nan=False)+"\n",encoding="utf-8")
    if graph is not None:
        (dest/"grafo.html").write_text(html_grafo(graph),encoding="utf-8")
        (dest/"grafo.json").write_text(json.dumps(graph,ensure_ascii=False,sort_keys=True,
            indent=2,allow_nan=False)+"\n",encoding="utf-8")
    if certs is not None:
        (dest/"certificados.html").write_text(html_certificados(certs),encoding="utf-8")
        (dest/"certificados.json").write_text(json.dumps(certs,ensure_ascii=False,sort_keys=True,
            indent=2,allow_nan=False)+"\n",encoding="utf-8")
    print(json.dumps({"output":str(dest),"head":panel["registry_head"],
                      "sha256_panel":panel["sha256_panel"],"metricas":panel["metricas"]},
                      ensure_ascii=False,sort_keys=True))


if __name__=="__main__": main()
