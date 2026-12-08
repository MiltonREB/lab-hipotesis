"""Inventory ThermoML source bytes and uncertainty metadata; no inference."""
import hashlib,json,sys
from pathlib import Path
import xml.etree.ElementTree as ET

SOURCES={
 "Benedetto":("10.1007/s10765-005-8587-2",90),
 "Baltasar":("10.1021/je200668a",447),
 "Yebra":("10.1016/j.jct.2016.09.022",84),
}
def local(tag): return tag.rsplit("}",1)[-1]
def nodes(e,k): return [n for n in e.iter() if local(n.tag)==k]
def leaf(e): return [{"tag":local(n.tag),"value":(n.text or "").strip()} for n in e.iter() if len(n)==0]
def inspect(path,name):
 raw=path.read_bytes()
 if len(raw)>20_000_000 or b"<!DOCTYPE" in raw.upper(): raise ValueError("unsafe XML")
 root=ET.fromstring(raw)
 rows=[]
 for ds in nodes(root,"PureOrMixtureData"):
  props=nodes(ds,"Property")
  if not any(any("speed of sound" in v["value"].lower() for v in leaf(p)) for p in props): continue
  compounds=[x["value"] for n in nodes(ds,"Component") for x in leaf(n) if x["tag"]=="nOrgNum"]
  if compounds!=["1"]: continue
  # ThermoML identifies the compound number; also retain compound metadata
  # for explicit review of the identity rather than assuming index 1.
  vals=nodes(ds,"NumValues")
  metadata=[x for p in props for x in leaf(p)]
  variables=[leaf(n) for n in nodes(ds,"Variable")]
  constraints=[leaf(n) for n in nodes(ds,"Constraint")]
  unc=[]
  for i,v in enumerate(vals):
   fields=[x for x in leaf(v) if "uncert" in x["tag"].lower() or "coverage" in x["tag"].lower() or "confid" in x["tag"].lower()]
   unc.append({"row":i,"uncertainty_fields":fields})
  rows.append({"compound_numbers":compounds,"properties":metadata,
      "variables":variables,"constraints":constraints,"n":len(vals),
      "rows": [leaf(v) for v in vals],"uncertainties":unc})
 if len(rows)!=1 or rows[0]["n"]!=SOURCES[name][1]: raise ValueError("unexpected water sound dataset count "+name+" "+str([r["n"] for r in rows]))
 return {"name":name,"doi":SOURCES[name][0],"sha256":hashlib.sha256(raw).hexdigest(),
         "compound_metadata":[leaf(c) for c in nodes(root,"Compound") if any(x["tag"]=="nOrgNum" and x["value"]=="1" for x in leaf(c))],
         "datasets":rows,"status":"METADATOS_EXTRAIDOS_NO_VALIDACION_METROLOGICA"}
def main():
 out=Path(sys.argv[1])
 reports=[inspect(out/(n+".xml"),n) for n in SOURCES]
 (out/"inventario.json").write_text(json.dumps(reports,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
 for r in reports:
  d=r["datasets"][0]
  print(json.dumps({k:r[k] for k in ("name","doi","sha256","compound_metadata")},ensure_ascii=False))
  print(json.dumps({k:d[k] for k in ("n","properties","variables","constraints")},ensure_ascii=False))
  print("FIRST_ROW",json.dumps(d["rows"][0],ensure_ascii=False))
  print("ROWS_WITH_UNCERTAINTY",sum(bool(x["uncertainty_fields"]) for x in d["uncertainties"]))
 print("THERMOML_METADATA_PASS")
if __name__=="__main__": main()
