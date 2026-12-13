"""Fresh independent six-context complete callback/private/actual-port read."""
import argparse,io,json,pathlib,sys,zipfile,traceback
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import RetainedArchive,H,git,blobs
from tests.nomacro_science107.evidence import callback_context
from app.soil_energy107.bridge_source import render as bridge
from app.soil_energy24.render_original import adapter
from app.soil_energy105.private_source import render as B1
from app.soil_energy105.backend import LEGACY_FLAGS
from tests.nomacro_science107.driver_source import render as driver
from tests.nomacro_science107.native_callback import method
from tests.nomacro_science107.callback import SOURCE_PATHS
LOCAL=dict(data='a30a638b49c09b4b0f4c42a3719aac2854bde57a',path='integration/nomacro-science107/RAW/SCIENCE107_LOCAL_FINITE_CANOPY_PRIVATE_CALLBACK_AND_PREFIX_BOOKS_V1.zip',sha256='46612703e6aa04bf58339084067ddfe8d67ba16f2e06418e5fa0b46362aa5b69',bytes=7275153)
SOURCE='16891c5aabc02737d4cb5ac5e51391f8f1365507'

def bound(reader,base):
 q=json.loads(reader(base+'/CALLBACK107.json'));source=q['actual_source'];assert q['compile_calls']==24 and q['link_calls']==4 and q['thermal_driver_processes']==12 and q['original_periods_reexecuted']==q['hydrological_model_processes']==0
 actual=blobs(source,tuple(q['current_source_hashes']))
 for p,sha in q['current_source_hashes'].items():
  b=actual[p].replace(b'\r\n',b'\n');assert sha in [H(actual[p]),H(b),H(b.replace(b'\n',b'\r\n'))] and (R/p).read_bytes().replace(b'\r\n',b'\n')==b,p
 for name,expected in [('literal/energy24_temperature.f90',adapter()[0]),('fixed/energy24_temperature.f90',bridge()[0]),('caller/driver.f90',driver()[0])]:assert reader(base+'/'+name)==expected
 for event in q['commands']:
  assert event['returncode']==0 and event['status']=='CHILD_RETURNED'
  for field in ['stdout','stderr']:
   row=event[field];b=reader(base+'/'+row['path']);assert len(b)==row['bytes'] and H(b)==row['sha256']
 for label,role in q['contexts'].items():
  assert role['corrected_refusal_changed_bytes']==0 and role['corrected_private_direct_retry_exact'] and role['no_external_restore_between_managed_refusal_and_retry'] and role['actual_original_private_payload_changed_bytes']>0
  before=reader(base+'/private-observed/'+label+'/PRIVATE_BEFORE.bin');after=reader(base+'/private-observed/'+label+'/PRIVATE_AFTER_REFUSAL.bin');assert before!=after and sum(a!=b for a,b in zip(before[104:],after[104:]))==role['actual_original_private_payload_changed_bytes']
 return q

def main(cache,out):
 assert out.is_dir() and not any(out.iterdir());actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');a=RetainedArchive(LOCAL);result=dict(status='BEFORE_FRESH107_READ',actual_reader_source=actor,local_custody=LOCAL,native_source=SOURCE,contexts={},model_executions=0,compiler_executions=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',public_E24_runtime_build_or_period_qualified=False,excluded_pair_actual_selections=0)
 def save():(out/'FRESH107.json').write_text(json.dumps(result,indent=2)+'\n')
 save()
 try:
  for opt in ['O0','O2']:
   base='local-'+opt+'/callback';bound(a.read,base);result['contexts']['local-'+opt]=callback_context(a.read,base,a.read,'audit/read-'+opt+'-v1');save()
  host_reports={};members=0
  for aid,host,sha in [(16687565063,'Ubuntu','973fb126f95e6d397c11fae3b6c009c4e35e82423b5567e52dab55bd397221b7'),(16687405804,'Windows','fcfa418eea75f4752d24fff7d82149d1aac78f63782b5478dad8d8ef3f6f4867')]:
   raw=(cache/(str(aid)+'.zip')).read_bytes();assert H(raw)==sha;z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None;index=json.loads((cache/(str(aid)+'-MEMBERS.json')).read_bytes())
   for n,row in index.items():b=z.read(n);assert len(b)==row['bytes'] and H(b)==row['sha256'];members+=1
   native=json.loads(z.read('NATIVE107.json'));assert native['actual_source']==SOURCE and native['status']=='NATIVE107_CURRENT_HOST_O0_O2_FINITE_CANOPY_PRIVATE_RESTORE_AND_DECLARED_PREFIX_ENERGY_PASS';bc=json.loads(z.read('derived105-B1/BUILD_PRIVATE107.json'));assert native['current_host_B1_compile']==bc and bc['returncode']==0 and bc['flags']==LEGACY_FLAGS and not bc['cross_host_ABI_reuse'] and not bc['original_archive_or_provider_modified'];assert z.read('derived105-B1/private_b1_temperature.f90')==B1()[0]
   prepared=json.loads(z.read('provider-build/provider/PREPARED.json'));assert prepared['toolchain']['gfortran']['sha256']==bc['compiler_sha256'] and prepared['floating_point_profile']['id']=='gnu-x86_64-separate-ops-v1'
   for n,row in bc['files'].items():b=z.read('derived105-B1/'+n);assert len(b)==row['bytes'] and H(b)==row['sha256']
   for opt in ['O0','O2']:
    q=bound(z.read,opt);assert q['actual_source']==SOURCE and q['compiler_sha256']==bc['compiler_sha256'];assert json.loads(z.read(opt+'/CURRENT_HOST_CALLBACK_METHOD_INVERSE107.json'))==method()[1];result['contexts'][host+'-'+opt]=callback_context(z.read,opt,z.read,'read-'+opt);save()
   host_reports[host]=dict(artifact=aid,sha256=sha,compiler_sha256=bc['compiler_sha256'],regular_members=len(index))
  from decimal import Decimal as D
  result.update(status='FRESH_SIX_CONTEXT107_FINITE_CANOPY_PRIVATE_B1_ROLLBACK_LITERAL_PRESERVATION_AND_COMPLETE_PREFIX_ENERGY_PASS',native_original_members_read=members,native_original_HTTPs=host_reports,total_actual_energy_prefixes=sum(q['actual_energy_prefixes'] for q in result['contexts'].values()),total_actual_control_refusals=sum(q['control_refusals'] for q in result['contexts'].values()),maximum_energy_prefix_J_cm2=str(max(D(q['maximum_energy_prefix_J_cm2']) for q in result['contexts'].values())),bounded_selected_callback_private_B1_rollback_qualified=True,public_E24_runtime_build_or_period_qualified=False);assert result['total_actual_energy_prefixes']==72 and result['total_actual_control_refusals']==252;save();print(json.dumps({k:v for k,v in result.items() if k not in ['contexts']}))
 except BaseException as e:
  result.update(status='FRESH107_ORIGINAL_READER_FAILURE_PRESERVED_NOT_QUALIFIED',exception=type(e).__name__,reason=str(e));(out/'ORIGINAL_EXCEPTION.txt').write_text(traceback.format_exc());save();raise

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--cache',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();main(a.cache,a.output)
