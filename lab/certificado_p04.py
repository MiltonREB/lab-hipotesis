"""Read-only P04 certification overlay; never executes external code."""
import hashlib
import io
import json
import re
import zipfile
from pathlib import Path
from .proposiciones_matematicas import catalogar

ROOT=Path(__file__).resolve().parents[1]
RECORD=ROOT/"datos/formal/p04_certificado.json"
RECORD_BLOB="139e44e12feef887206ed394ade3672b40cbb514"
ARCHIVE_SHA="6bb2cf665fd6c7d6c80c3c260563a134e575361cbcf1f93324024bfc49d2f42e"
ARCHIVE_BYTES=4893


def _sha(b):
    return hashlib.sha256(b).hexdigest()


def _blob(b):
    return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()


def referencia():
    raw=RECORD.read_bytes()
    if _blob(raw)!=RECORD_BLOB:
        raise ValueError("historical certificate record changed")
    r=json.loads(raw)
    if r["artifact_sha256"]!=ARCHIVE_SHA or r["artifact_bytes"]!=ARCHIVE_BYTES:
        raise ValueError("archive reference mismatch")
    return r


def verificar_paquete(path):
    r=referencia()
    with Path(path).open("rb") as f:
        raw=f.read(ARCHIVE_BYTES+1)
    if len(raw)!=ARCHIVE_BYTES or _sha(raw)!=ARCHIVE_SHA:
        raise ValueError("archive size or hash mismatch")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names=z.namelist()
        if len(names)!=7 or set(names)!=set(r["files"])|{"SHA256SUMS"}:
            raise ValueError("unexpected archive entries")
        if any(i.file_size>65536 for i in z.infolist()) or z.testzip() is not None:
            raise ValueError("archive limits or CRC failed")
        rows={}
        for line in z.read("SHA256SUMS").decode("ascii").splitlines():
            h,n=line.split("  ",1)
            if n in rows: raise ValueError("duplicate checksum")
            rows[n]=h
        if rows!=r["files"]:
            raise ValueError("manifest mismatch")
        for n,h in rows.items():
            if _sha(z.read(n))!=h: raise ValueError("member hash mismatch")
        source=z.read("OSLMath.lean")
        if _blob(source)!=r["source_blob_sha1"] or _sha(source)!=r["source_sha256"]:
            raise ValueError("source identity mismatch")
        if len(re.findall(rb"^theorem ",source,re.M))!=r["theorems"]:
            raise ValueError("theorem inventory mismatch")
        log=z.read("replay.log").decode("utf-8")
        expected={f"'OSLMath.{t}' depends on axioms: [{', '.join(a)}]"
                  for t,a in r["targets"].items()}
        lines=log.splitlines()
        if len(lines)!=len(expected) or set(lines)!=expected:
            raise ValueError("axiom log mismatch")
    return {"estado":"PASS_INTEGRIDAD","sha256_zip":ARCHIVE_SHA,"archivos":7,
            "hashes":6,"objetivos_axiomas":7,"replay_nuevo":"NO_EJECUTADO"}


def consultar(db,paquete=None,expected_head=None):
    r=referencia()
    c=catalogar(db,expected_head)
    p=next((p for p in c["proposiciones"] if p["id"]==r["id"]),None)
    if p is None or p["evidencia"]["sha256_fuente"]!=r["original_sha256"]:
        return {"estado":"VINCULO_NO_DISPONIBLE","registry_head":c["registry_head"],
                "certificados":[]}
    integrity=(verificar_paquete(paquete) if paquete is not None else
               {"estado":"PASS_HISTORICO_DOCUMENTADO","replay_nuevo":"NO_EJECUTADO"})
    result={"id":p["id"],"sha256_proposicion":p["sha256_proposicion"],
            "digest_evidencia":p["evidencia"]["digest"],
            "estado_formal":"LEAN_CI_PASS_ALCANCE_DECLARADO",
            "integridad":integrity,"certificado":r,
            "vinculo":"REVISION_SEMANTICA_DOCUMENTADA_NO_EQUIVALENCIA_FORMAL_DE_TEXTO",
            "novedad":"NO_EVALUADA","nanoda":"NO_EJECUTADO"}
    return {"estado":"CERTIFICADO_VINCULADO","registry_head":c["registry_head"],
            "certificados":[result]}
