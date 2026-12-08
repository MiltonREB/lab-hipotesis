"""M04.3: contrato normalizado de solapamiento lineal firmado.
No presupone el formato nativo de PRDU Erdos.
"""
import hashlib
import json
from pathlib import Path

MODELO = 'balanced-linear-signed-overlap-v1'
MAX_N = 4096
MAX_BYTES = 65536


def verificar_testigo(r):
    if type(r) is not dict or set(r) != {'modelo', 'N', 'bits', 'E', 'procedencia'}:
        raise ValueError('esquema invalido')
    n, bits, e = r['N'], r['bits'], r['E']
    if r['modelo'] != MODELO or type(n) is not int or not 2 <= n <= MAX_N or n % 2:
        raise ValueError('modelo o N invalido')
    if type(bits) is not str or len(bits) != n or set(bits) - {'0', '1'} or bits.count('1') != n//2:
        raise ValueError('testigo no balanceado')
    if type(e) is not int or not 1 <= e <= n//2:
        raise ValueError('energia invalida')
    source = r['procedencia']
    if type(source) is not dict or set(source) != {'motor', 'referencia', 'sha256'}:
        raise ValueError('procedencia invalida')
    for key in ('motor', 'referencia'):
        if type(source[key]) is not str or not source[key].strip() or len(source[key]) > 512:
            raise ValueError('referencia invalida')
    sha = source['sha256']
    if type(sha) is not str or len(sha) != 64 or set(sha) - set('0123456789abcdef'):
        raise ValueError('sha256 invalido')
    # Posicion cero a la izquierda; dos desplazamientos para cada magnitud.
    x = int(bits[::-1], 2)
    z = ((1 << n)-1) ^ x
    corr = {}
    for d in range(1, n):
        corr[d] = (x & (z << d)).bit_count()
        corr[-d] = (z & (x << d)).bit_count()
    if sum(corr.values()) != (n//2)**2 or max(corr.values()) != e:
        raise ValueError('energia declarada inconsistente')
    raw = json.dumps(r, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()
    return {'estado': 'COTA_SUPERIOR_VERIFICADA', 'modelo': MODELO,
            'N': n, 'n_por_conjunto': n//2, 'energia': e,
            'correlaciones': corr, 'sha256_registro': hashlib.sha256(raw).hexdigest(),
            'procedencia': dict(source), 'origen': 'DECLARADO_NO_AUTENTICADO',
            'optimalidad': 'NO_EVALUADA', 'novedad': 'NO_EVALUADA'}


def verificar_archivo_origen(r, path):
    verificar_testigo(r)
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda: f.read(65536), b''):
            h.update(block)
    return h.hexdigest() == r['procedencia']['sha256']


def importar(path):
    def unique(pairs):
        result = {}
        for k,v in pairs:
            if k in result:
                raise ValueError('clave duplicada')
            result[k] = v
        return result
    with Path(path).open('rb') as f:
        raw = f.read(MAX_BYTES+1)
    if len(raw) > MAX_BYTES:
        raise ValueError('archivo demasiado grande')
    return verificar_testigo(json.loads(raw.decode('utf-8'), object_pairs_hook=unique))
