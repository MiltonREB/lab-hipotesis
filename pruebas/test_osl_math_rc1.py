import io
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path, PurePosixPath
from herramientas.auditar_osl_math_rc1 import ROOT, verificar_arbol,reproducir,FILES,QUERIES


class TestRC1(unittest.TestCase):
    def test_inventario(self):
        # CI executes the suite a second time after the legacy demo updates
        # generated reports, including tracked resultados/INFORME_CONSOLIDADO.md.
        # Check the committed source in an isolated fixture. The dedicated
        # acceptance workflow still audits the actual clean working tree.
        # Historical identity is audited against the approved RC1 commit,
        # not the successor checkout. Functional replay still uses current code.
        raw=subprocess.check_output(["git","archive","--format=zip",
             "03970c2c8128bb5f6a9c17610b8b4fdaff86a877"],cwd=ROOT)
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                for info in z.infolist():
                    name=PurePosixPath(info.filename)
                    if name.is_absolute() or ".." in name.parts:
                        raise ValueError("invalid committed archive path")
                    if info.is_dir(): continue
                    dest=root.joinpath(*name.parts)
                    dest.parent.mkdir(parents=True,exist_ok=True)
                    dest.write_bytes(z.read(info))
            r=verificar_arbol(root,check_tracked=False)
            self.assertEqual(r["archivos_base"],153)
            self.assertEqual(r["perfil_v1"]["files"],12)
            self.assertEqual(r["perfil_v1"]["status"],"PASS")
            self.assertEqual(len(r["sha256"]),158)
            p=root/"lab/registro_matematico.py"
            p.write_bytes(p.read_bytes()+b"\n# mutation\n")
            with self.assertRaisesRegex(ValueError,"candidate source mismatch"):
                verificar_arbol(root,check_tracked=False)

    def test_reproduccion(self):
        r=reproducir()
        self.assertEqual(r["estado"],"PASS")
        self.assertEqual(r["comparaciones"],len(FILES)+len(QUERIES))
        self.assertEqual(r["paquete"],"NO_SUMINISTRADO")
        self.assertEqual(r["replay_nuevo"],"NO_EJECUTADO")


if __name__=="__main__": unittest.main()
