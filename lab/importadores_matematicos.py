"""Importa evidencia JSON de F40 sin ejecutar ni distribuir el motor."""
import argparse
import hashlib
import json
from math import comb
from pathlib import Path
from .descubrimientos import correlaciones, perfil_local, verificar_camino, capas_geodesicas

MAX_BYTES = 256 * 1024
F40_SHA256 = "a145e86457dc26ff25094b0de047ebd9c9534cbb22c0db7d28e774693c0ac6e4"


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("clave duplicada")
        result[key] = value
    return result


def _reject_constant(value):
    raise ValueError("constante JSON no permitida")


def importar_f40(path):
    """Importa exclusivamente el artefacto historico identificado por SHA-256."""
    with Path(path).open("rb") as f:
        raw = f.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("artefacto demasiado grande")
    sha = hashlib.sha256(raw).hexdigest()
    if sha != F40_SHA256:
        raise ValueError("hash de origen no coincide")
    obj = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique,
                     parse_constant=_reject_constant)
    return _evaluar_f40(obj, sha)


def _evaluar_f40(obj, sha):
    if set(obj) != {"N68", "CD01", "CD05"}:
        raise ValueError("esquema F40 incompatible")
    a = obj["N68"]
    mask = int(a["mask"])
    corr = correlaciones(68, mask)
    if ({str(k): v for k, v in corr.items()} != a["correlations"]
            or a["energy"] != 14 or max(corr.values()) != 14
            or a["ones"] != mask.bit_count() or a["ones"] != 34
            or a["bits_LSB_first"] != format(mask, "068b")[::-1]
            or int(a["total_balanced"]) != comb(68, 34)
            or int(a["complement_reps"]) != comb(68, 34)//2):
        raise ValueError("evidencia N68 inconsistente")
    b = obj["CD01"]
    p = perfil_local(b["n"], int(b["mask"]))
    if (b["n"] != 28 or p["energia"] != b["energy"] or b["energy"] != 7
            or not p["minimo_local_estricto"] or p["vecinos"] != 196
            or {str(k): v for k,v in p["histograma"].items()} != b["neighbors"]):
        raise ValueError("evidencia CD01 inconsistente")
    c = obj["CD05"]
    path = c["path"]
    if c["n"] != 30 or not path or path[0] != c["A"] or path[-1] != c["B"]:
        raise ValueError("extremos CD05 inconsistentes")
    w = verificar_camino(c["n"], path, 8)
    g = capas_geodesicas(c["n"], c["A"], c["B"], 8)
    if (not w["verificado"] or w["energias"] != c["energies"]
            or w["pasos"] != 7 or g["distancia_libre"] != 6
            or g["capas"] != c["geodesic_reachable_counts_cap8"]
            or g["geodesica_factible"]):
        raise ValueError("evidencia CD05 inconsistente")
    def entry(id, tipo, detalle):
        return {"id": id, "tipo": tipo, "alcance": "INSTANCIA",
                "validez": "VERIFICADO_COMPUTACIONAL", "novedad": "NO_EVALUADA",
                "detalle": detalle}
    return {"version": 1, "adaptador": "prdu-d-v2/f40-testigos-v1",
            "sha256_fuente": sha, "motor": "PRDU-D V2",
            "registros": [
                entry("F40-N68", "COTA_SUPERIOR",
                      {"n": 68, "mask": str(mask), "energia": 14,
                       "correlaciones": len(corr), "optimalidad_global": "NO_EVALUADA"}),
                entry("F40-CD01", "MINIMO_LOCAL_ESTRICTO", p),
                entry("F40-CD05", "DISTANCIA_RESTRINGIDA",
                      {"camino": w, "geodesicas": g,
                       "distancia_restringida": 7,
                       "alcance_externo": "NO_EVALUADO"})]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archivo", help="REVALIDACION_TESTIGOS.json original de F40")
    args = parser.parse_args()
    print(json.dumps(importar_f40(args.archivo), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
