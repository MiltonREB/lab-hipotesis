"""M06.1: local, read-only scientific dashboard projection."""
from collections import Counter
from html import escape
import hashlib
import json
from .proposiciones_matematicas import catalogar
from .revision_bibliografica import revisar
from .certificado_p04 import consultar
from .registro_matematico import auditar

PROFILE="osl-math-panel-v1"

def construir(db,paquete=None,expected_head=None):
    c=catalogar(db,expected_head)
    head=c["registry_head"]
    b=revisar(db,head)
    f=consultar(db,paquete,head)
    s=auditar(db,head)
    reviews={r["id"]:r for r in b["revisiones"]}
    certs={r["id"]:r for r in f["certificados"]}
    claims=[]
    for p in c["proposiciones"]:
        review=reviews.get(p["id"])
        cert=certs.get(p["id"])
        for overlay in (review,cert):
            if overlay is not None and (overlay["sha256_proposicion"]!=p["sha256_proposicion"]
                  or overlay["digest_evidencia"]!=p["evidencia"]["digest"]):
                raise ValueError("overlay identity mismatch")
        claims.append({**p,"revision_bibliografica":review,"certificado_formal":cert})
    derived=b["proposiciones_derivadas"]
    latest=list(s["latest"].values())
    result={"profile":PROFILE,"registry_head":head,
      "metricas":{"registros":len(latest),"eventos":len(s["events"]),
        "proposiciones":len(claims)+len(derived),
        "verificadas_computacionalmente":sum(p["validez"]=="VERIFICADO_COMPUTACIONAL" for p in claims)
          +sum(p["estado"]=="VERIFICADO_COMPUTACIONAL" for p in derived),
        "certificados_lean_vinculados":len(certs),"originalidad_confirmada":0,
        "por_contrato":dict(sorted(Counter(p["kind"] for p in latest).items()))},
      "proposiciones":claims,"derivadas":derived,"excluidas":c["excluidas"],
      "otros_registros":c["otros_registros"],
      "bibliografia":{"fecha":b["fecha"],"scope":b["scope"],"limitaciones":b["limitaciones"],
                      "sha256_revision":b["sha256_revision"]},
      "pendientes":["Integraciones nativas M04: Erdős, Packing especializado, NTT, Q/Cubit.",
                    "Revisión bibliográfica exhaustiva y prioridad científica.",
                    "Replay independiente Nanoda; eliminación de ciclos y derivación del mínimo desde finitud.",
                    "Interfaz multiusuario y autenticación no implementadas."],
      "privacidad":"Exportación local con datos científicos y referencias; revisar antes de compartir."}
    result["sha256_panel"]=hashlib.sha256(json.dumps(result,sort_keys=True,
      separators=(",",":"),ensure_ascii=True,allow_nan=False).encode()).hexdigest()
    return result

def html_panel(panel):
    def e(value): return escape(str(value),quote=True)
    def bullets(items):
        return "<ul>"+ "".join("<li>"+e(x)+"</li>" for x in items)+"</ul>"
    m=panel["metricas"]
    out=['<!doctype html><html lang="es"><head><meta charset="utf-8">',
         '<meta name="viewport" content="width=device-width,initial-scale=1">',
         '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; base-uri \'none\'; form-action \'none\'">',
         '<title>OSL-MATH | Biblioteca científica</title><style>',
         'body{font:16px/1.55 system-ui,sans-serif;background:#f6f8fa;color:#152536;margin:0}main{max-width:1100px;margin:auto;padding:28px}h1{font-size:2rem;line-height:1.2}h2{margin-top:2rem}h3{margin:.2rem 0}.metrics{display:grid;grid-template-columns:repeat(auto-fit,minmax(155px,1fr));gap:12px}article,.metric,details{background:white;border:1px solid #d5dce4;border-radius:12px;padding:18px;margin:12px 0}.metric strong{display:block;font-size:1.8rem}small,code{overflow-wrap:anywhere}summary{cursor:pointer;font-weight:600}.status{font-weight:600;color:#14566b}.muted{color:#526273}footer{border-top:1px solid #d5dce4;margin-top:28px;padding:16px 0}a{color:#14566b}',
         '</style></head><body><main><header><p class="muted">OSL / OPEN SCIENCE LAB</p><h1>Biblioteca científica matemática</h1><p>Panel local de solo lectura · Evidencia, alcance y trazabilidad</p></header>',
         '<section aria-label="Indicadores" class="metrics">']
    for key,label in [("proposiciones","Proposiciones"),("verificadas_computacionalmente","Verificadas computacionalmente"),
                      ("certificados_lean_vinculados","Certificados Lean vinculados"),("originalidad_confirmada","Originalidad confirmada"),
                      ("registros","Registros"),("eventos","Eventos")]:
        out.append('<div class="metric"><strong>'+e(m[key])+'</strong>'+e(label)+'</div>')
    out.append('</section><h2>Proposiciones</h2>')
    for p in panel["proposiciones"]:
        out.extend(['<article><h3>'+e(p["id"])+'</h3><p>'+e(p["enunciado"])+'</p>',
          '<p class="status">'+e(p["validez"])+' · '+e(p["alcance"])+'</p>',
          '<p>Originalidad: '+e(p["novedad"])+'</p><details><summary>Hipótesis y límites históricos</summary>',
          bullets(p["hipotesis"]),bullets(p["limites"]),'</details>'])
        r=p["revision_bibliografica"]
        if r:
            out.extend(['<details><summary>Revisión bibliográfica preliminar</summary><p>'+e(r["nota"])+'</p>',
                bullets([x["title"]+" — "+x["url"]+" — "+x["locator"] for x in r["fuentes"]]),'</details>'])
        f=p["certificado_formal"]
        if f:
            z=f["certificado"]
            out.extend(['<details open><summary>Certificación formal Lean (alcance declarado)</summary>',
                '<p class="status">'+e(f["estado_formal"])+'</p><p>'+e(z["scope"])+'</p>',
                '<p>Teoremas: '+e(z["theorems"])+' · Objetivos auditados: '+e(len(z["targets"]))+'</p>',
                '<p>Integridad: '+e(f["integridad"]["estado"])+' · Nanoda: '+e(f["nanoda"])+'</p>',
                '<p>Vínculo: '+e(f["vinculo"])+'</p>',bullets(z["limitations"]),
                '<p>Run: '+e(z["run_id"])+' · Artefacto: '+e(z["artifact_id"])+'</p></details>'])
        out.extend(['<details><summary>Trazabilidad</summary><p>Fuente: '+e(p["evidencia"]["referencia"])+'</p>',
          '<p>Digest: <code>'+e(p["evidencia"]["digest"])+'</code></p></details></article>'])
    out.append('<h2>Proposiciones derivadas</h2>')
    for p in panel["derivadas"]:
        out.append('<article><h3>'+e(p["id"])+'</h3><p>'+e(p["enunciado"])+'</p><p class="status">'+e(p["estado"])+'</p><p>Energía local: '+e(p["energia_local"])+' · Alternativa: '+e(p["energia_alternativa"])+'</p><p>Fuente alternativa externa: '+e(p["fuente_alternativa"])+'</p><p>Originalidad: '+e(p["novedad"])+'</p></article>')
    out.extend(['<h2>Exclusiones y otros registros</h2>',
        bullets([p["id"]+" — "+p["motivo"] for p in panel["excluidas"]]),
        bullets(panel["otros_registros"]),'<h2>Obligaciones pendientes</h2>',bullets(panel["pendientes"]),
        '<h2>Límites bibliográficos</h2>',bullets(panel["bibliografia"]["limitaciones"]),
        '<footer><p>'+e(panel["privacidad"])+'</p><small>Head: <code>'+e(panel["registry_head"])+'</code></small><br>',
        '<small>SHA-256 de proyección JSON: <code>'+e(panel["sha256_panel"])+'</code></small></footer></main></body></html>'])
    return "\n".join(out)+"\n"
