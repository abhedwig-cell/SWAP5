"""Whole genuine65 inverses and actual existing native/crop parent source proofs."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
PARENT='7a993d8b47bf85c3d9f865a53fed079d68c660ea'
REVIEWED='28ddb04b92bd4ac5aa59fbeaf461d5e286b411b6'
P='integration/f-ci/nomacro-complete01/'
H=lambda b:hashlib.sha256(b).hexdigest()
def g(*a):return subprocess.check_output(['git',*a],cwd=R)
def production():
 head=g('rev-parse','HEAD').decode().strip();proof=json.loads(g('cat-file','blob',REVIEWED+':'+P+'SWKMEAN66_REVIEWED_LITERAL_PRODUCTION_INVERSES_V1.json'))
 assert proof['actual_parent_canonical']==PARENT
 assert set(g('diff','--name-only',PARENT,'HEAD','--','app','src','tools','reference').decode().splitlines())==set(proof['existing_modules'])|set(proof['new_modules'])
 rows={}
 for path,pin in proof['existing_modules'].items():
  current=g('cat-file','blob','HEAD:'+path);assert current==g('cat-file','blob',REVIEWED+':'+path) and H(current)==pin['current_indexed_sha256'];inverse=current.decode()
  for x in reversed(pin['literal_splices']):assert inverse.count(x['replacement'])==1;inverse=inverse.replace(x['replacement'],x['original'])
  original=g('cat-file','blob',PARENT+':'+path);assert inverse.encode()==original and H(original)==pin['parent_indexed_sha256'];rows[path]=dict(current_sha256=H(current),parent_sha256=H(original),whole_genuine65_inverse_exact=True,literal_edits=len(pin['literal_splices']))
 for path,pin in proof['new_modules'].items():
  current=g('cat-file','blob','HEAD:'+path);assert H(current)==pin['indexed_sha256'] and current==g('cat-file','blob',REVIEWED+':'+path);rows[path]=dict(sha256=H(current),new_parameter_interface_module=True)
 assert not g('diff','--name-only',PARENT,'HEAD','--','src','tools','reference')
 return dict(status='CURRENT66_THREE_WHOLE_GENUINE65_LITERAL_INVERSES_AND_ONE_STRICT_SELECTOR_PASS',actual_observer_source=head,actual_parent=PARENT,actual_reviewed_production_source=REVIEWED,production_files=rows,SRC_tools_reference_unchanged=True,compiler_executions=0,model_executions=0,canonical_admission=False)
def emitted(report_path,source_root,input_root,reference):
 from experimental_project import load
 from mean7_crop63 import expected_crop_source
 from mean7_crop_boundary66 import project_selection,metadata
 from mean7_constituents61_native import inverse_macro as constituent_parent
 from mean7_table60_native import inverse_macro as water_parent
 report=json.loads(report_path.read_bytes());assert not report['blocked_calls'] and report['refused']==0
 observer=g('rev-parse','HEAD').decode().strip();original=report['actual_source'];assert not g('diff','--name-only',original,observer,'--','app','src','tools','reference')
 rows=[]
 for i,item in enumerate(report['contexts']):
  emission=item['emission'];assert emission['actual_head']==original and emission['compiler_executions']==emission['model_executions']==0
  output=source_root/('c'+str(i));assert all(H((output/n).read_bytes())==pin for n,pin in emission['generated'].items())
  project=load(input_root/item['name'],original_output=True,soil_table_policy='original-tspack-v1',water_polish_policy='strict-water-always-polish-v1');selected=project_selection(project);assert selected is not None
  macro=(output/'macropore.f90').read_text(encoding='cp1252');parent=water_parent(macro,project) if item['kind']=='water' else constituent_parent(macro,project)
  crop=(output/'MOD_cropdevelopment.f90').read_text(encoding='cp1252');expected=expected_crop_source(reference,project);assert crop==expected
  identity=metadata(project);assert identity['build_identity_owner']=='mean7_crop_boundary66' and identity['policy']=='original-explicit-mean7-crop-lower-boundary-composition66-v1'
  rows.append(dict(name=item['name'],actual_source_emission=original,actual_source_generator_sha256=emission['actual_generator_sha256'],whole_existing_macro_parent_sha256=H(parent.encode('cp1252')),whole_existing_crop_reference_sha256=H(crop.encode('cp1252')),whole_native_parent_inverse=True,whole_crop_reference_source_equal=True,explicit_reference=selected['crop_reference'],new_metadata_owner=identity['build_identity_owner'],generated_files=len(emission['generated'])))
 return dict(status='ACTUAL_CURRENT66_EMITTED_WHOLE_NATIVE_AND_ORIGINAL_CORRECTED_CROP_SOURCE_PARENTS_PASS_NOT_RUNTIME_QUALIFIED',actual_observer_source=observer,actual_original_emission_source=original,original_emission_report_sha256=H(report_path.read_bytes()),contexts=rows,compiler_executions=0,model_executions=0,canonical_admission=False)
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True)
 for n in ('emission-report','source-root','inputs','reference'):p.add_argument('--'+n,type=Path)
 a=p.parse_args();assert not a.output.exists();q=dict(production=production())
 if a.emission_report:q['emitted']=emitted(a.emission_report,a.source_root,a.inputs,a.reference)
 a.output.write_bytes(json.dumps(q,indent=2).encode()+b'\n');print('ACTUAL_WHOLE_PRODUCTION_AND_EMITTED_SOURCE_PARENT_PROOFS_PASS',len(q.get('emitted',{}).get('contexts',[])),flush=True)
if __name__=='__main__':main()
