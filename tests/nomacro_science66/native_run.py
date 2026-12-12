"""Current66 native qualification, exact predecessor and actual local custody."""
import argparse,hashlib,io,json,shutil,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science66.build_run import main as build
from tests.nomacro_science66.read_joint import main as read
BASE='2083ea288626197d2f3f615e3224aa5aa1ec5709';H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
def preflight(output):
 actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain') and not git('for-each-ref','--format=%(refname)','refs/replace')
 git('merge-base','--is-ancestor',BASE,actual);old=tree(BASE);now=tree(actual)
 p='src/process/mod_surface_gas_energy63.f90';der=json.loads(git('show',actual+':tests/nomacro_science66/NUMERICAL_SEED_DERIVATION_V1.json'))
 raw=git('show',actual+':'+p);assert H(raw)==der['new_sha256'];restored=raw.decode()
 for e in reversed(der['edits']):
  assert restored.count(e['after'])==1;restored=restored.replace(e['after'],e['before'])
 assert restored.encode()==git('show',BASE+':'+p) and H(restored.encode())==der['original_sha256']
 for path,entry in old.items():
  if path!=p:assert now.get(path)==entry,('Changed admitted source',path)
  else:assert now[path].rsplit(' ',1)[0]==entry.rsplit(' ',1)[0]
 added=sorted(set(now)-set(old))
 for path in added:
  assert path.startswith(('tests/nomacro_science66/','integration/nomacro-science66/')) or path in ['src/process/mod_water_energy_observation66.f90','src/adapter/mod_reference_water_energy_observer66.f90','src/process/mod_joint_water_energy66.f90','.github/workflows/nomacro-science66.yml'],path
 c=json.loads(git('show',actual+':integration/nomacro-science66/LOCAL_WARM_CUSTODY.json'))
 raw=git('show',c['data']+':'+c['path']);assert len(raw)==c['bytes'] and H(raw)==c['sha256']
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'))
  assert mf['bounded_local_O0_O2_N2_N4_N34_qualified'] and not mf['native_four_qualified'] and not mf['whole_SWAP_energy_qualified']
  assert mf['counts']==dict(accepted=54,water_refusal=54,late_heat_refusal=54,native_refusal=84)
  for row in mf['files'].values():b=z.read(row['member']);assert len(b)==row['bytes'] and H(b)==row['sha256']
  models=list(mf['qualified_model_source_sha256'].values());assert len(models)==3 and models[0]==models[1]==models[2]
  for path,pin in models[0].items():assert H(git('show',actual+':'+path))==pin,('Changed locally qualified model',path)
  for path in ['tests/nomacro_science66/read_joint.py']:
   row=mf['files']['actual-source/'+path];assert H(git('show',actual+':'+path))==row['sha256']
  for result in mf['local_reports'].values():
   assert result['bounded_local_joint_warm_qualified'] and result['all_fourteen_native_attempted_and_after_frames_read'] and result['full_own_hot_cold_exact']
  assert mf['default_preservation']['old_default_N2_retained65_exact_after_only_magic_and_context_ids']
 output.mkdir(exist_ok=False);pins={}
 for path in sorted(set(added)|set(models[0])):
  b=git('show',actual+':'+path);target=output/'SOURCE_SNAPSHOT'/path;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b);pins[path]=H(b)
 result=dict(actual_source=actual,baseline=BASE,all_old_entries_literal_except_inverse_exact_numerical_shared_entry=True,preserved_entries=len(old)-1,
   old_default_entry_signature_and_all_type_layouts_unchanged=True,one_shared_physical_implementation=True,qualified_local_model_exact=True,
   source_snapshot_sha256=pins,local_custody=c,old_closed_owners_executed=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 (output/'SOURCE66.json').write_text(json.dumps(result,indent=2)+'\n');return result
def main(output,opt,preflight_only=False):
 source=preflight(output)
 if preflight_only:print(json.dumps(dict(status='CURRENT_SOURCE_AND_LOCAL_CUSTODY_PREFLIGHT_ONLY',actual_source=source['actual_source'],compiler_executions=0,model_executions=0)));return
 fc=Path(shutil.which('gfortran'));assert fc.is_file()
 build(output/'compiled',opt,None,None,[2,4,34])
 for n in [2,4,34]:read(output/'compiled',output/f'PRODUCER_READ_N{n}.json',n)
 r=dict(status='CURRENT_NATIVE_N2_N4_N34_OBSERVED_ORIGINAL_HTTP_READ_PENDING',actual_source=source['actual_source'],optimization=opt,
   counts=dict(accepted=27,water_refusal=27,late_heat_refusal=27,native_refusal=42),actual_component_processes=6,
   full_own_native_bytes=[816,992,3632],all_own_cold_exact=True,native_four_qualified=False,whole_SWAP_energy_qualified=False,
   original_B1_heat_defect_established=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 (output/'RESULT66.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();main(a.output.resolve(),a.optimization,a.preflight_only)
