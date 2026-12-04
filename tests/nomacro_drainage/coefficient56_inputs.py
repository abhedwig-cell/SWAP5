"""Labelled original-derived chemical software fixtures; no field provenance."""
from pathlib import Path
import argparse,hashlib,json,re,subprocess
R=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()


def main():
 p=argparse.ArgumentParser();p.add_argument('--base',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 assert not a.output.exists();a.output.mkdir()
 original=R/'reference/swap-4.3.1/projects/4.salinitystress-04dS/swap.swp';salt=original.read_text(encoding='cp1252')
 def scalar(text,key):
  found=re.findall(r'(?mi)^\s*'+key+r'\s*=\s*([^!\r\n]+)',text);assert len(found)==1,key;return found[0].strip()
 transferred={key:scalar(salt,key) for key in ['CPRE','CDRAIN','SWBOTBC','CSEEP','DDIF','TSCF','SWSP','SWDC','SWBR']}
 assert scalar(salt,'LDIS').split()==['10.0','10.0']
 transferred['LDIS']='10.0 10.0 10.0 10.0 10.0'
 base=json.loads((a.base/'SOURCE.json').read_bytes());rows=[]
 for parent in ['closed-constant-implicit-mean4','closed-analytical-implicit-mean6','closed-numerical-explicit-mean3']:
  source=next(v for v in base['rows'] if v['name']==parent);directory=a.base/parent
  for reactive in [False,True]:
   name=parent+('-reactive-cde' if reactive else '-conservative-cde');target=a.output/name;target.mkdir()
   originals={}
   for filename,digest in source['inventory'].items():
    raw=(directory/filename).read_bytes();assert H(raw)==digest
    dest=target/filename;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw);originals[filename]=digest
   path=target/'swap.swp';text=path.read_text(encoding='cp1252')
   text,n=re.subn(r'(?mi)^(\s*SWSOLU\s*=\s*)0(?=\s|!)',r'\g<1>1',text);assert n==1
   values=dict(transferred)
   if reactive:values.update(SWSP='1',SWDC='1',FREXP='1.25',CREF='0.01',KF='0.1',DECPOT='0.001',GAMPAR='0.07',RTHETA='0.2',BEXP='0.7',FDEPTH='1.0')
   for key,value in values.items():
    assert not re.search(r'(?mi)^\s*'+key+r'\s*=',text),key
    text+='\n'+key+' = '+value+'\n'
   text+='\n* Explicit controlled chemical software fixture; no historical calibration\nCMLTB =\n 0.0 0.001\n -300.0 0.001\n* End of table\n'
   path.write_bytes(text.encode('cp1252'))
   rows.append(dict(name=name,parent=parent,base_inventory=originals,inventory={p.relative_to(target).as_posix():H(p.read_bytes()) for p in target.rglob('*') if p.is_file()},transferred_original_chemical_scalars=transferred,controlled_reactive_scalars={k:v for k,v in values.items() if k not in transferred or v!=transferred[k]},controlled_initial_concentration_mg_cm3='0.001',layer_dispersion_note='Original equal two-layer10cm expanded explicitly to five controlled layers; no field attribution',historical_field_case=False))
 q=dict(status='ORIGINAL_DERIVED_AND_CONTROLLED_CDE56_SOFTWARE_INPUTS_ONLY_NOT_RUNTIME_QUALIFIED',actual_factory=head,source_manifest_sha256=H((a.base/'SOURCE.json').read_bytes()),original_chemical_input=str(original.relative_to(R)),original_chemical_working_sha256=H(original.read_bytes()),rows=rows,excluded_tillage9_model_periods_selected=0,model_executions=0,canonical_admission=False)
 (a.output/'SOURCE.json').write_bytes(json.dumps(q,indent=2).encode()+b'\n');print(q['status'],len(rows),flush=True)


if __name__=='__main__':main()
