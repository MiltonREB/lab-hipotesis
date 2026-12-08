"""Generate a local scientific dashboard. Review output before sharing."""
import argparse
import json
from pathlib import Path
from lab.panel_osl_math import construir,html_panel
from lab.grafo_osl_math import construir_grafo,html_grafo
from lab.explorador_certificados import explorar,html_certificados
from lab.informe_osl_math import generar,texto_informe,html_informe


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db",required=True)
    p.add_argument("--head")
    p.add_argument("--certificado")
    p.add_argument("--output",required=True,help="New output directory")
    p.add_argument("--grafo",action="store_true",help="Include typed provenance graph")
    p.add_argument("--certificados",action="store_true",help="Include certificate explorer")
    p.add_argument("--informe",action="store_true",help="Include reproducible scientific report")
    a=p.parse_args()
    panel=construir(a.db,a.certificado,a.head)
    graph=construir_grafo(a.db,a.certificado,panel["registry_head"]) if a.grafo else None
    if graph is not None and graph["sha256_panel"]!=panel["sha256_panel"]:
        raise ValueError("panel/graph snapshot mismatch")
    certs=explorar(a.db,a.certificado,panel["registry_head"]) if a.certificados else None
    if certs is not None and certs["sha256_panel"]!=panel["sha256_panel"]:
        raise ValueError("panel/certificates snapshot mismatch")
    report=generar(a.db,a.certificado,panel["registry_head"]) if a.informe else None
    if report is not None:
        if report["sha256_panel"]!=panel["sha256_panel"]:
            raise ValueError("panel/report snapshot mismatch")
        if graph is not None and report["sha256_grafo"]!=graph["sha256_grafo"]:
            raise ValueError("graph/report snapshot mismatch")
        if certs is not None and report["sha256_explorador"]!=certs["sha256_explorador"]:
            raise ValueError("certificates/report snapshot mismatch")
    html=html_panel(panel)
    if graph is not None:
        html=html.replace("</header>",'<p><a href="grafo.html">Consultar grafo de relaciones</a></p></header>',1)
    if certs is not None:
        html=html.replace("</header>",'<p><a href="certificados.html">Explorar certificados</a></p></header>',1)
    if report is not None:
        html=html.replace("</header>",'<p><a href="informe.html">Consultar informe científico</a></p></header>',1)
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
    if report is not None:
        (dest/"informe.html").write_text(html_informe(report),encoding="utf-8")
        (dest/"informe.txt").write_text(texto_informe(report),encoding="utf-8")
        (dest/"informe.json").write_text(json.dumps(report,ensure_ascii=False,sort_keys=True,
            indent=2,allow_nan=False)+"\n",encoding="utf-8")
    print(json.dumps({"output":str(dest),"head":panel["registry_head"],
                      "sha256_panel":panel["sha256_panel"],"metricas":panel["metricas"]},
                      ensure_ascii=False,sort_keys=True))


if __name__=="__main__": main()
