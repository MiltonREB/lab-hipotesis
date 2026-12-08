import hashlib,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from lab.orquestador_manifiesto import preparar,ejecutar_desde_manifiesto

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

class TestM071Manifiesto(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name);self.csv=self.root/"d.csv";self.man=self.root/"manifiesto.json"
        self.csv.write_text("x,y\n0,2\n1,5\n2,8\n3,11\n4,999\n5,-999\n",encoding="utf-8")
        self.entry={"id":"d","ruta":"d.csv","sha256":sha(self.csv),"filas":6,
            "variables":["x"],"observables":["y"],"unidades":{"x":"u","y":"v"},
            "calibracion":[0,1,2,3],"reservado":[4,5]}
        self.model={"familia":"lineal","variables":["x"],"observable":"y","intercepto":True}
        self.budget={"max_ajustes":1,"segundos":30}
        self.write()
    def write(self):self.man.write_text(json.dumps({"version":1,"datasets":[self.entry]}),encoding="utf-8")
    def prepare(self):return preparar(self.root,"d",sha(self.man),self.model,self.budget)
    def test_calibration_only(self):
        p=self.prepare()
        self.assertEqual(p["solicitud"]["entrada"]["observado_calibracion"],[2,5,8,11])
        self.assertEqual(p["plan"]["filas_reservadas"],2)
        r=ejecutar_desde_manifiesto(self.root,"d",sha(self.man),self.model,self.budget,p["sha256_plan"])
        self.assertEqual(r["resultado_motor"]["estado"],"PENDIENTE_CONTRASTE")
        self.assertEqual(r["veredicto_cientifico"],"NO_EMITIDO")
        self.assertEqual(r["preregistro_temporal"],"NO_ACREDITADO")
    def test_manifest_anchor(self):
        with self.assertRaisesRegex(ValueError,"manifest hash"):preparar(self.root,"d","0"*64,self.model,self.budget)
    def test_csv_mutation(self):
        self.csv.write_text(self.csv.read_text()+"6,9\n")
        with self.assertRaisesRegex(ValueError,"CSV hash"):self.prepare()
    def test_partition_mutation(self):
        p=self.prepare();self.entry["calibracion"]=[0,1,2,4];self.entry["reservado"]=[3,5];self.write()
        with patch("lab.orquestador_manifiesto.ejecutar") as motor:
            with self.assertRaisesRegex(ValueError,"plan hash"):ejecutar_desde_manifiesto(self.root,"d",sha(self.man),self.model,self.budget,p["sha256_plan"])
            motor.assert_not_called()
    def test_overlap(self):
        self.entry["reservado"]=[3,5];self.write()
        with self.assertRaisesRegex(ValueError,"partition"):self.prepare()
    def test_external_dataset(self):
        self.entry["uso"]="validacion_externa";self.write()
        with self.assertRaisesRegex(ValueError,"not a calibration"):self.prepare()
    def test_path_escape(self):
        self.entry["ruta"]="../d.csv";self.write()
        with self.assertRaisesRegex(ValueError,"CSV path"):self.prepare()
    def test_duplicate_json(self):
        self.man.write_text('{"datasets":[],"datasets":[]}')
        with self.assertRaisesRegex(ValueError,"duplicate JSON"):self.prepare()
    def test_units(self):
        self.entry["unidades"]={};self.write()
        with self.assertRaisesRegex(ValueError,"units"):self.prepare()
    def test_chebyshev(self):
        self.model={"familia":"chebyshev","variable":"x","observable":"y","grado":2,"dominio":[0,3]}
        p=self.prepare()
        self.assertEqual(p["solicitud"]["entrada"]["matriz_calibracion"][0],[1,-1,1])
        self.assertEqual(p["plan"]["terminos"],["T0","T1","T2"])
    def test_model_mutation(self):
        p=self.prepare();self.model["intercepto"]=False
        with self.assertRaisesRegex(ValueError,"plan hash"):ejecutar_desde_manifiesto(self.root,"d",sha(self.man),self.model,self.budget,p["sha256_plan"])
    def test_bad_index_type(self):
        self.entry["calibracion"][0]=False;self.write()
        with self.assertRaisesRegex(ValueError,"partition"):self.prepare()
    def test_reserved_not_parsed_as_calibration(self):
        self.csv.write_text(self.csv.read_text().replace("4,999","4,not-a-number"))
        self.entry["sha256"]=sha(self.csv);self.write()
        p=self.prepare()
        self.assertEqual(p["solicitud"]["entrada"]["observado_calibracion"],[2,5,8,11])
        # This is calibration-only integrity, not whole-dataset scientific validation.
    def test_budget_mutation(self):
        p=self.prepare();self.budget["max_ajustes"]=2
        with self.assertRaisesRegex(ValueError,"plan hash"):ejecutar_desde_manifiesto(self.root,"d",sha(self.man),self.model,self.budget,p["sha256_plan"])

if __name__=="__main__":unittest.main()
