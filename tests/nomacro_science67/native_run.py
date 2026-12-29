"""Current67 exact source and actual local custody; no old sealed owners executed."""
import argparse,hashlib,io,json,shutil,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science66.build_run import main as build
from tests.nomacro_science67.read_joint import main as read
from tests.nomacro_science67.build_ports67 import main as ports
from tests.nomacro_science67.read_ports67 import main as read_ports
from tests.nomacro_science67.source_inverse import inverse,BASE,PATH
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
def preflight(output):
 actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain') and not git('for-each-ref','--format=%(refname)','refs/replace')
 git('merge-base','--is-ancestor',BASE,actual);old=tree(BASE);now=tree(actual)
 assert inverse(git('show',actual+':'+PATH))==git('show',BASE+':'+PATH)
 for path,entry in old.items():
  if path!=PATH:assert now.get(path)==entry,('Changed admitted source',path)
  else:assert now[path].rsplit(' ',1)[0]==entry.rsplit(' ',1)[0]
 added=sorted(set(now)-set(old))
 for path in added:assert path.startswith(('tests/nomacro_science67/','integration/nomacro-science67/')) or path=='.github/workflows/nomacro-science67.yml',path
 c=json.loads(git('show',actual+':integration/nomacro-science67/LOCAL_CUSTODY.json'));raw=git('show',c['data']+':'+c['path']);assert len(raw)==c['bytes'] and H(raw)==c['sha256']
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
  assert mf['final_local_N1_N2_O0_O2_qualified'] and mf['ports_poison_O0_qualified'] and not mf['native_four_qualified'] and not mf['whole_SWAP_energy_qualified']
  for row in mf['files'].values():b=z.read(row['member']);assert len(b)==row['bytes'] and H(b)==row['sha256']
  models=list(mf['qualified_model_source_sha256'].values());assert len(models)==2 and models[0]==models[1]
  for path,pin in models[0].items():assert H(git('show',actual+':'+path))==pin,('Changed locally qualified model',path)
  for path in ['tests/nomacro_science67/read_joint.py','tests/nomacro_science67/read_ports67.py','tests/nomacro_science67/water_ports67.f90']:
   row=mf['files']['actual-source/'+path];assert H(git('show',actual+':'+path))==row['sha256']
  assert mf['preservation']['status']=='CURRENT_N2_RETAINED66_AND_N1_N2_OPTIMIZATION_PRESERVATION_PASS'
 output.mkdir(exist_ok=False);pins={}
 for path in sorted(set(added)|set(models[0])):
  b=git('show',actual+':'+path);target=output/'SOURCE_SNAPSHOT'/path;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b);pins[path]=H(b)
 r=dict(actual_source=actual,baseline=BASE,exact_source_inverse=True,all_old_entries_literal_except_selected_N1_water_row=True,preserved_entries=len(old)-1,qualified_local_model_exact=True,source_snapshot_sha256=pins,local_custody=c,old_closed_owners_executed=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 (output/'SOURCE67.json').write_text(json.dumps(r,indent=2)+'\n');return r
def main(output,opt,preflight_only=False):
 source=preflight(output)
 if preflight_only:print(json.dumps(dict(status='CURRENT67_SOURCE_AND_LOCAL_CUSTODY_PREFLIGHT_ONLY',actual_source=source['actual_source'],compiler_executions=0,model_executions=0)));return
 fc=Path(shutil.which('gfortran'));assert fc.is_file()
 build(output/'compiled',opt,None,None,[1,2])
 for n in [1,2]:read(output/'compiled',output/f'PRODUCER_READ_N{n}.json',n)
 ports(ROOT,source['actual_source'],None,output/'ports',opt)
 read_ports(ROOT,output/'ports',source['actual_source'],output/'PRODUCER_PORTS_READ.json')
 r=dict(status='CURRENT_NATIVE_N1_N2_AND_SIGNED_PORT_POISON_OBSERVED_ORIGINAL_HTTP_READ_PENDING',actual_source=source['actual_source'],optimization=opt,counts=dict(accepted=18,water_refusal=18,late_heat_refusal=18,native_refusal_attempt_pairs=28,native_distinct_malformed_inputs=27),actual_component_processes=11,actual_additional_workspace_warmup_solves=1,full_own_native_bytes=[728,816],all_own_cold_exact=True,native_four_qualified=False,whole_SWAP_energy_qualified=False,original_B1_heat_defect_established=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 (output/'RESULT67.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();main(a.output.resolve(),a.optimization,a.preflight_only)
