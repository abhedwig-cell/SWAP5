"""Apply unchanged accepted cell/operator auditor to affected original packets."""
import argparse,copy,io,json,pathlib,sys,time,traceback,zipfile
from decimal import Decimal as D,localcontext
R=pathlib.Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');W=pathlib.Path(__file__).parent;sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import RetainedArchive,H,git,blobs
from tests.nomacro_science102.evidence import LogicalPath
from tests.nomacro_energy08 import audit as auditor
from app.soil_energy08.protocol import frames
CODE='7b7142b61829361e268054a0b7ff600204cd9996';META='59e9e83ef5241d30a95d8469245cd4911225e83b'

def control(path):
 with localcontext() as ctx:
  ctx.prec=100;ex=D.from_float
  for index,(t,dt,c,r) in enumerate(frames(path)):
   heat=[abs(ex(k)*(ex(r['temperature'][i])-ex(r['temperature'][i+1]))) for i,k in enumerate(c['conductance'])]
   j=max(range(len(heat)),key=heat.__getitem__)
   if heat[j]<=D('2e-9'):continue
   baseline=auditor.ref.solve(c,r['temperature']);altered=copy.deepcopy(c);altered['conductance'][j]=0.0;changed=auditor.ref.solve(altered,r['temperature']);cell=max(abs(D(x)) for x in changed['cell_residual']);column_delta=abs(D(changed['column_residual'])-D(baseline['column_residual']))
   assert cell>D('1e-9') and column_delta<D('1e-80')
   return dict(status='LOCAL_CELL_GATE_REFUSED_WHILE_INTERNAL_EXCHANGE_CANCELS_IN_COLUMN',frame=index,time=t,dt=dt,face_index_zero_based=j+1,original_conductance=c['conductance'][j],actual_internal_heat_J_cm2=str(heat[j]),maximum_control_cell_residual_J_cm2=str(cell),column_residual_change_J_cm2=str(column_delta),raw_or_model_changed=False,scientific_qualification_from_control=False)
  raise AssertionError('No discriminating original internal conductive exchange')

def main(source_ref):
 assert git('show',source_ref+':local_cell_audit.py')==pathlib.Path(__file__).read_bytes();actor=git('rev-parse','HEAD').decode().strip();assert actor==META and not git('status','--porcelain');deps=['tests/nomacro_energy08/audit.py','reference/soil-energy08/oracle.py','app/soil_energy08/protocol.py'];before=blobs(CODE,deps);assert before==blobs(actor,deps)
 pins=json.loads(git('show',CODE+':integration/nomacro-science108/CURRENT_CUSTODY_V1.json'));local=RetainedArchive(pins['local108']);native=RetainedArchive(pins['native108']);cut=json.loads(native.read('audit/ORIGINAL_NATIVE108_HTTP_CUSTODY_V1.json'));contexts={};opened=[]
 for opt in ['O0','O2']:contexts['local-'+opt]=(local.read,'audit/public-'+opt+'-v1/selected')
 for ar in cut['artifacts']:
  raw=native.read('original-http/'+str(ar['id'])+'.zip');assert H(raw)==ar['sha256'];z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None;opened.append(z);host='Windows' if 'windows' in ar['name'] else 'Ubuntu'
  for opt in ['O0','O2']:contexts[host+'-'+opt]=(z.read,opt+'/public/selected')
 assert len(contexts)==6;calls=0;original=auditor.ref.solve
 def counted(*a,**k):
  nonlocal calls
  calls+=1;return original(*a,**k)
 auditor.ref.solve=counted;start=time.perf_counter();q=dict(status='BEFORE_CURRENT_PUBLIC109_INDEPENDENT_LOCAL_CELL_OPERATOR_AND_SOIL_PREFIX_AUDIT',actual_reader_recipe_source=source_ref,actual_reader_recipe_sha256=H(pathlib.Path(__file__).read_bytes()),actual_application_authority=CODE,actual_metadata_authority=META,unchanged_accepted_auditor_and_oracle_sha256={p:H(b) for p,b in before.items()},scientific_custody=pins,contexts={},controls={},model_executions=0,compiler_executions=0,whole_SWAP_energy_qualified=False,whole_crop_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0,root_task_active=True)
 def save():(W/'LOCAL_CELL109_V1.json').write_text(json.dumps(q,indent=2)+'\n')
 save()
 try:
  for name,(reader,prefix) in contexts.items():
   q['contexts'][name]={}
   for kind in ['full','cold']:
    path=LogicalPath(reader,prefix+'/'+kind+'/original')/'energy08-trace.txt';q['contexts'][name][kind]=auditor.audit(path);assert q['contexts'][name][kind]['status']=='PASS';save()
    if kind=='full':q['controls'][name]=control(path);save()
  count=sum(b['frames'] for v in q['contexts'].values() for b in v.values());assert count==9228 and len(q['controls'])==6 and calls==2*count+12
  assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');q.update(status='CURRENT_PUBLIC109_SIX_PROFILE_FULL_COLD_LOCAL_CELL_OPERATOR_SOLUTION_REPORTED_LEDGER_AND_SOIL_PREFIX_PASS',actual_selected_soil_frames=count,actual_reference_operator_calls=calls,actual_control_refusals=len(q['controls']),maximum_cell_J_cm2=str(max(D(b['max_cell_J_cm2']) for v in q['contexts'].values() for b in v.values())),maximum_temperature_error_K=str(max(D(b['max_temperature_error_K']) for v in q['contexts'].values() for b in v.values())),maximum_soil_prefix_J_cm2=str(max(D(b['max_cumulative_J_cm2']) for v in q['contexts'].values() for b in v.values())),fixed_cell_column_prefix_limit_J_cm2='1e-9',fixed_temperature_limit_K='1e-10',wall_seconds=time.perf_counter()-start);save();print(json.dumps({k:q[k] for k in ['status','actual_selected_soil_frames','actual_reference_operator_calls','actual_control_refusals','maximum_cell_J_cm2','maximum_temperature_error_K','maximum_soil_prefix_J_cm2','wall_seconds']}))
 except BaseException as e:q.update(status='ORIGINAL_CURRENT_LOCAL_CELL109_READER_REFUSAL_PRESERVED_NOT_QUALIFIED',exception=type(e).__name__,reason=str(e),actual_reference_operator_calls=calls,wall_seconds=time.perf_counter()-start);(W/'ORIGINAL_LOCAL_CELL109_EXCEPTION.txt').write_text(traceback.format_exc());save();raise
 finally:auditor.ref.solve=original
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--source-ref',required=True);main(p.parse_args().source_ref)
