"""New bounded Rutter case with checked neutral preparation/reference extensions."""
import argparse,ast,hashlib,importlib.util,json,re,shutil,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));H=lambda b:hashlib.sha256(b).hexdigest()
from app.soil_energy24 import original_project as model
from app.soil_energy24.render_original import transform,BASE
from app.soil_energy08.protocol import frames
from tests.nomacro_energy22 import native as old_helpers

def preparation(wet_native=False):
 original=subprocess.check_output(['git','cat-file','blob',BASE+':tests/nomacro_energy22/native.py'],cwd=ROOT).decode();node=next(n for n in ast.parse(original).body if isinstance(n,ast.FunctionDef) and n.name=='prepare');source=('\n'.join(original.splitlines()[node.lineno-1:node.end_lineno])+'\n').encode()
 pairs=[
 ("    p.write_text(s,encoding='cp1252');p=case/'283.met'","    s,n=re.subn(r'(?mi)^([ \\t]*SWINTER[ \\t]*=[ \\t]*)1(?=[ \\t!\\r\\n])',r'\\g<1>3',s);assert n==1\n    p.write_text(s,encoding='cp1252');p=case/'283.met'",1),
 ("row[4:12]=['18000.0'","row[4:12]=[('1000.0' if row[1]=='"+('02' if wet_native else '03')+"' else '18000.0')",1),
 ("'02':'0.000001','03':'0.200'","'02':'5.000','03':'0.000'" if wet_native else "'02':'0.000001','03':'5.000'",1),
 ("energy22.dat","energy24.dat",1),
 ('ENERGY22_INSTANTANEOUS_WET_SIMPLE_CROP_V1\\n0\\n15 12 10 8 7 9\\n15 8\\n0 80\\n','ENERGY24_FINITE_RUTTER_WATER_SIMPLE_CROP_V1\\n0\\n15 12 10 8 7 9\\n15 8\\n0 80\\n18\\n',1),
 ('May2 daily rainfall0.000001mm, May3 daily rainfall0.200mm; original Braden law and coefficient retained',('May2 rainfall5mm/radiation1MJ then May3 dry/radiation18MJ' if wet_native else 'May2 daily rainfall0.000001mm, May3 rainfall5mm/radiation1MJ')+'; original Rutter law3 and existing SICCAPLAI coefficient retained',1)]
 body,identity=transform(source,pairs,'Frozen neutral May preparation extended to explicitly manufactured low-radiation rainy Rutter case; no inferred field parameters')
 ns=dict(old_helpers.__dict__);ns['model']=model;exec(body,ns);return ns['prepare'],identity

def run(output,opt,prepared=None,wet_native=False,fresh_provider=False):
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 if prepared:
  output.mkdir(exist_ok=False);case=output/'case';shutil.copytree(prepared/'case',case);forcing=output/'energy24.dat';shutil.copyfile(prepared/'energy24.dat',forcing)
  parent=prepared/'parent';reference=prepared/'provider';components=prepared/'energy'
  previous=json.loads((components/'BUILD.json').read_bytes())
  receipt=dict(role='Actual prior preparation/provider and unchanged seven compiled components reused; initial active Rutter trial refused2401 because an instantaneous-only aintc equality remained. One accepted dormant day and original failure are retained, not a Rutter pass.',actual_prior_build_source=previous['actual_source'],prior_BUILD_sha256=H((components/'BUILD.json').read_bytes()),prior_input_roles_sha256=H((prepared/'INPUT_ROLES.json').read_bytes()),original_provider_recompiles=0)
  (output/'REUSED_PREPARATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
 else:
  prepare,identity=preparation(wet_native);reference,case,forcing=prepare(output,opt,fresh_provider=fresh_provider);parent=output/'parent';components=None
  (output/'PREPARATION_INVERSE.json').write_text(json.dumps(identity,indent=2)+'\n')
 if wet_native and prepared:
  p=case/'283.met';before=H(p.read_bytes());lines=p.read_text(encoding='cp1252').splitlines();changed=0
  for i,line in enumerate(lines):
   row=line.split(',')
   if len(row)==12 and row[3]=='2002' and row[2]=='05' and row[1] in ('02','03'):
    row[4]='1000.0' if row[1]=='02' else '18000.0';row[9]='5.000' if row[1]=='02' else '0.000';lines[i]=','.join(row);changed+=1
  assert changed==2;p.write_text('\n'.join(lines)+'\n',encoding='cp1252')
  (output/'NATIVE_CASE_ROLE.json').write_text(json.dumps(dict(role='New independently bound fill-day2 then drain-day3 carrier, so native cold fork owns positive intercepted-water heat. Existing steady wet Rutter control is retained without relabelling or replay.',original_met_sha256=before,new_met_sha256=H(p.read_bytes()),changes='Only May2 rain5mm/radiation1MJ and May3 rain0/radiation18MJ; no new crop/soil coefficients.'),indent=2)+'\n')
  parent=output/'parent'
  cmd=[sys.executable,'-B',str(ROOT/'tools/solute/run_original_project.py'),'--project',str(case),'--reference-work',str(reference),'--build-only','--kernel-opt',opt,'--donor-opt',opt,'--output',str(parent)]
  q=subprocess.run(cmd,cwd=ROOT,capture_output=True,timeout=240);(output/'parent-build.stdout').write_bytes(q.stdout);(output/'parent-build.stderr').write_bytes(q.stderr);(output/'PARENT_COMMAND.json').write_text(json.dumps(cmd,indent=2)+'\n');assert q.returncode==0,(q.stdout[-2000:],q.stderr[-2000:])
 model.build(parent,reference/'build',output/'energy',opt,case,forcing,components=components)
 model.run(output/'energy',case,forcing,output/'full',3)
 print(json.dumps(dict(status='ACTUAL_RUTTER_PRIMARY_EXECUTION_FINISHED_OBSERVER_PENDING',actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),original_Rutter_application_qualified=False,canonical_admitted=False)))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--prepared',type=Path);p.add_argument('--wet-native',action='store_true');p.add_argument('--fresh-provider',action='store_true');a=p.parse_args();run(a.output.resolve(),a.opt,a.prepared,a.wet_native,a.fresh_provider)
