"""Registro inicial de descubrimientos; validez no equivale a novedad."""
import hashlib
import json
from pathlib import Path
from .descubrimientos import verificar_cota, perfil_local, verificar_camino, capas_geodesicas

VERSION = 1
SOURCE = "PRDU_D_V2_Continuidad_tecnologica_F40/REVALIDACION_TESTIGOS.json"
SOURCE_SHA = "a145e86457dc26ff25094b0de047ebd9c9534cbb22c0db7d28e774693c0ac6e4"
PROOF = "PRDU_D_V2_Continuidad_tecnologica_F40/notas_consulta/fase05/fase5/THEOREM.md"
PROOF_SHA = "f32c57741ed7cfa08fb7e9dd2774fd5dce511c867b7f33cd24d1798a71f07343"


def registros():
    """Datos de origen normalizados, sin atribuir novedad ni optimalidad global."""
    common = {"fuente": SOURCE, "sha256_fuente": SOURCE_SHA,
              "dominio": "Grafo de configuraciones binarias balanceadas; energia de correlaciones lineales con signo"}
    return [
        dict(common, id="F40-N68", tipo="COTA_SUPERIOR",
             enunciado="Existe una configuracion balanceada N=68 con E<=14.",
             alcance="INSTANCIA", evidencia={"n": 68, "mask": 388975876700544000, "h": 14}),
        dict(common, id="F40-CD01", tipo="MINIMO_LOCAL_ESTRICTO",
             enunciado="En N=28 existe un minimo local estricto de energia 7.",
             alcance="INSTANCIA", evidencia={"n": 28, "mask": 155666684,
                 "energia": 7, "histograma": {"8": 139, "9": 57}}),
        dict(common, id="F40-CD05", tipo="DISTANCIA_RESTRINGIDA",
             enunciado="En N=30, el par indicado tiene distancia 7 bajo cap8 y distancia libre 6.",
             alcance="INSTANCIA", evidencia={"n": 30, "h": 8,
                 "camino": [93190760, 92666474, 92633710, 84245103, 218446447,
                            486873711, 495258223, 1032127087],
                 "capas": [1, 8, 4, 0, 0, 0, 0], "distancia": 7}),
        {"id": "F05-EQUIVALENCIA", "tipo": "PROPOSICION",
         "enunciado": "Equivalencia de CD02+CD03, cota minimax por pares y conectividad entre niveles consecutivos.",
         "dominio": "Todo grafo finito conexo con energia entera",
         "alcance": "GENERAL_CONDICIONAL", "fuente": PROOF, "sha256_fuente": PROOF_SHA,
         "evidencia": {"tipo": "DEMOSTRACION_ESCRITA", "revision_formal": False}},
    ]


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=True, allow_nan=False).encode("utf-8")).hexdigest()


def evaluar(r):
    """Evalua solamente registros canonicos del piloto; rechaza modificaciones."""
    canonical = {x["id"]: x for x in registros()}
    if not isinstance(r, dict) or r.get("id") not in canonical or digest(r) != digest(canonical[r["id"]]):
        raise ValueError("registro no reconocido o alterado")
    e = r["evidencia"]
    t = r["tipo"]
    if t == "COTA_SUPERIOR":
        detalle = verificar_cota(e["n"], e["mask"], e["h"])
        ok = detalle["verificado"]
    elif t == "MINIMO_LOCAL_ESTRICTO":
        detalle = perfil_local(e["n"], e["mask"])
        ok = (detalle["minimo_local_estricto"] and detalle["energia"] == e["energia"]
              and {str(k): v for k, v in detalle["histograma"].items()} == e["histograma"])
    elif t == "DISTANCIA_RESTRINGIDA":
        p = e["camino"]
        c = verificar_camino(e["n"], p, e["h"])
        g = capas_geodesicas(e["n"], p[0], p[-1], e["h"])
        detalle = {"camino": c, "geodesicas": g}
        ok = (c["verificado"] and c["pasos"] == e["distancia"]
              and g["distancia_libre"] + 1 == e["distancia"]
              and g["capas"] == e["capas"] and not g["geodesica_factible"])
    else:
        detalle = {"revision_formal": "PENDIENTE", "tipo": "DEMOSTRACION_ESCRITA"}
        ok = None
    return {**r, "sha256_registro": digest(r), "validez":
            "VERIFICADO_COMPUTACIONAL" if ok is True else "FALLIDO" if ok is False
            else "PENDIENTE_REVISION", "novedad": "NO_EVALUADA",
            "detalle_verificacion": detalle}


def verificar_fuente(r, archivo):
    """Comprueba bytes del artefacto original, no solo el nombre o metadatos."""
    evaluar(r)
    return hashlib.sha256(Path(archivo).read_bytes()).hexdigest() == r["sha256_fuente"]


def catalogo():
    items = [evaluar(r) for r in registros()]
    return {"version": VERSION, "registros": items}


def main():
    print(json.dumps(catalogo(), ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
