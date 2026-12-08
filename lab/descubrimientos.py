"""OSL-MATH: verificadores exactos de evidencia discreta (prototipo).
No certifica novedad bibliografica ni optimalidad global por un testigo.
"""
from collections import Counter


def validar(n, mask):
    if type(n) is not int or n < 2 or n % 2:
        raise ValueError("n debe ser entero positivo par")
    if type(mask) is not int or mask < 0 or mask.bit_length() > n:
        raise ValueError("mascara fuera de dominio")
    if mask.bit_count() != n // 2:
        raise ValueError("configuracion no balanceada")


def correlaciones(n, mask):
    """Convencion F40: diferencia i-j, i en unos, j en ceros."""
    validar(n, mask)
    unos = [i for i in range(n) if mask >> i & 1]
    ceros = [i for i in range(n) if not (mask >> i & 1)]
    c = Counter(i - j for i in unos for j in ceros)
    return {d: c[d] for d in range(1 - n, n) if d}


def energia(n, mask):
    return max(correlaciones(n, mask).values())


def vecinos(n, mask):
    validar(n, mask)
    for i in range(n):
        if mask >> i & 1:
            for j in range(n):
                if not (mask >> j & 1):
                    yield mask ^ (1 << i) ^ (1 << j)


def verificar_cota(n, mask, h):
    if type(h) is not int or h < 0:
        raise ValueError("cota invalida")
    e = energia(n, mask)
    return {"tipo": "COTA_SUPERIOR", "verificado": e <= h,
            "energia": e, "cota": h, "optimalidad": "NO_EVALUADA",
            "novedad": "NO_EVALUADA"}


def perfil_local(n, mask):
    e = energia(n, mask)
    hist = Counter(energia(n, y) for y in vecinos(n, mask))
    return {"energia": e, "vecinos": sum(hist.values()),
            "histograma": dict(sorted(hist.items())),
            "minimo_local_estricto": all(k > e for k in hist)}


def verificar_camino(n, camino, h):
    if not camino or type(h) is not int or h < 0:
        raise ValueError("camino o cota invalida")
    energias = [energia(n, x) for x in camino]
    return {"verificado": max(energias) <= h and
            all((x ^ y).bit_count() == 2 for x, y in zip(camino, camino[1:])),
            "pasos": len(camino) - 1, "energias": energias}


def capas_geodesicas(n, a, b, h):
    """Cuenta solo estados alcanzables por caminos de longitud Hamming/2."""
    validar(n, a)
    validar(n, b)
    if type(h) is not int or h < 0:
        raise ValueError("cota invalida")
    d = (a ^ b).bit_count() // 2
    capa = {a} if energia(n, a) <= h else set()
    conteos = [len(capa)]
    for _ in range(d):
        siguiente = set()
        for x in capa:
            for y in vecinos(n, x):
                if (y ^ b).bit_count() == (x ^ b).bit_count() - 2:
                    if energia(n, y) <= h:
                        siguiente.add(y)
        capa = siguiente
        conteos.append(len(capa))
    return {"capas": conteos, "distancia_libre": d,
            "geodesica_factible": b in capa}
