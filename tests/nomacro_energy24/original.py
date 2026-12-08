"""New bounded Rutter case with checked neutral preparation/reference extensions."""
import argparse,ast,hashlib,importlib.util,json,re,shutil,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));H=lambda b:hashlib.sha256(b).hexdigest()
from app.soil_energy24 import original_project as model
from app.soil_energy24.render_original import transform,BASE
from app.soil_energy08.protocol import frames
from tests.nomacro_energy22 import native as old_helpers

def preparation():
 original=subprocess.check_output(['git','cat-file','blob',BASE+':tests/nomacro_energy22/native.py'],cwd=ROOT).decode();node=next(n for n in ast.parse(original).body if isinstance(n,ast.FunctionDef) and n.name=='prepare');source=('\n'.join(original.splitlines()[node.lineno-1:node.end_lineno])+'\n').encode()
 pairs=[
 ("    p.write_text(s,encoding='cp1252');p=case/'283.met'","    s,n=re.subn(r'(?mi)^([ \\t]*SWINTER[ \\t]*=[ \\t]*)1(?=[ \\t!\\r\\n])',r'\\g<1>3',s);assert n==1\n    p.write_text(s,encoding='cp1252');p=case/'283.met'",1),
 ("row[4:12]=['18000.0'","row[4:12]=[('1000.0' if row[1]=='03' else '18000.0')",1),
 ("'03':'0.200'","'03':'5.000'",1),
 ("energy22.dat","energy24.dat",1),
 ('ENERGY22_INSTANTANEOUS_WET_SIMPLE_CROP_V1\\n0\\n15 12 10 8 7 9\\n15 8\\n0 80\\n','ENERGY24_FINITE_RUTTER_WATER_SIMPLE_CROP_V1\\n0\\n15 12 10 8 7 9\\n15 8\\n0 80\\n18\\n',1),
 ('May3 daily rainfall0.200mm; original Braden law and coefficient retained','May3 daily rainfall5mm and low radiation1MJ/m2/day; original Rutter law3 and existing SICCAPLAI coefficient retained',1)]
 body,identity=transform(source,pairs,'Frozen neutral May preparation extended to explicitly manufactured low-radiation rainy Rutter case; no inferred field parameters')
 ns=dict(old_helpers.__dict__);ns['model']=model;exec(body,ns);return ns['prepare'],identity

def run(output,opt,prepared=None):
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 if prepared:
  output.mkdir(exist_ok=False);case=output/'case';shutil.copytree(prepared/'case',case);forcing=output/'energy24.dat';shutil.copyfile(prepared/'energy24.dat',forcing)
  parent=prepared/'parent';reference=prepared/'provider';components=prepared/'energy'
  previous=json.loads((components/'BUILD.json').read_bytes())
  receipt=dict(role='Actual prior preparation/provider and unchanged seven compiled components reused; initial active Rutter trial refused2401 because an instantaneous-only aintc equality remained. One accepted dormant day and original failure are retained, not a Rutter pass.',actual_prior_build_source=previous['actual_source'],prior_BUILD_sha256=H((components/'BUILD.json').read_bytes()),prior_input_roles_sha256=H((prepared/'INPUT_ROLES.json').read_bytes()),original_provider_recompiles=0)
  (output/'REUSED_PREPARATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
 else:
  prepare,identity=preparation();reference,case,forcing=prepare(output,opt);parent=output/'parent';components=None
  (output/'PREPARATION_INVERSE.json').write_text(json.dumps(identity,indent=2)+'\n')
 model.build(parent,reference/'build',output/'energy',opt,case,forcing,components=components)
 model.run(output/'energy',case,forcing,output/'full',3)
 print(json.dumps(dict(status='ACTUAL_RUTTER_PRIMARY_EXECUTION_FINISHED_OBSERVER_PENDING',actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),original_Rutter_application_qualified=False,canonical_admitted=False)))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--prepared',type=Path);a=p.parse_args();run(a.output.resolve(),a.opt,a.prepared)
