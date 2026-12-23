"""Actual original coefficient56 compiled input reader and whole public structural controls.

Consistent finite input-array forgeries require the compiled TTUTIL bit witness;
Python structural validation alone does not claim that authority.
"""
from pathlib import Path
import argparse,hashlib,io,json,math,struct,subprocess,sys,time,traceback,zipfile
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from explicit_bottom9_runtime import m
from external_coefficients55 import POLICY,validate_candidate
from daily_coupling import CoupledDailyColumn
H=lambda raw:hashlib.sha256(raw).hexdigest()

def main():
 p=argparse.ArgumentParser()
 for name in ['inputs','build','reference-work','profile','output']:p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--day',type=int,required=True);p.add_argument('--soil-table-policy',default=POLICY);p.add_argument('--water-polish-policy');p.add_argument('--resume-from',type=Path);a=p.parse_args()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()
 project=m.e.load(a.inputs,original_output=True,soil_table_policy=a.soil_table_policy,water_polish_policy=a.water_polish_policy)
 meta,inputs=m.validate_bundle(a.build,a.reference_work,project);buildraw=(a.build/'BUILD.json').read_bytes()
 prior=json.loads((a.profile/'RESULT.json').read_bytes());assert prior['actual_BUILD_sha256']==H(buildraw)
 source=a.profile/'trajectory'/f'accepted-column-1-day-{a.day}.zip';source_raw=source.read_bytes()
 with zipfile.ZipFile(io.BytesIO(source_raw)) as z:files={n:z.read(n) for n in z.namelist()}
 raw=files['macro.bin'];manifest=json.loads(files['checkpoint.json']);receipt=manifest['receipt'];validate_candidate(raw,receipt,project)
 n=meta['identity']['external_coefficient55']['actual_input_bit_words'];at=len(raw)-344;arrays=at-16*n;root=len(raw)-108
 assert arrays>48 and raw[at:at+8]==b'S5CFX056'
 variations=[]
 def edited(role,changes,python_refuses=True):
  b=bytearray(raw)
  for pos,kind,value in changes:struct.pack_into('<'+kind,b,pos,value)
  variations.append((role,bytes(b),python_refuses))
 for index,value in [(0,54),(1,project.nodes+1),(5,7)]:
  edited('coefficient-foreign-domain-'+str(index),[(at+8+4*index,'i',value),(at+48+4*index,'i',value)])
 edited('coefficient-binding-both-copies',[(at+88,'B',88),(at+152,'B',88)])
 edited('coefficient-stale-clock-both-copies',[(at+216,'d',-1.),(at+224,'d',-1.)])
 edited('coefficient-nonfinite-clock',[(at+216,'d',math.nan),(at+224,'d',math.nan)])
 edited('coefficient-size',[(at+232,'i',235)])
 first=struct.unpack_from('<d',raw,arrays)[0];changed=math.nextafter(first,math.inf)
 edited('array-one-copy',[(arrays,'d',changed)])
 edited('array-both-consistent-finite-copies',[(arrays,'d',changed),(arrays+8*n,'d',changed)],False)
 scalar=arrays+8*(6*meta['identity']['external_coefficient55']['input_domain'][2]*meta['identity']['external_coefficient55']['input_domain'][3])
 old=struct.unpack_from('<d',raw,scalar)[0];changed=math.nextafter(old,math.inf)
 edited('scalar-both-consistent-finite-copies',[(scalar,'d',changed),(scalar+8*n,'d',changed)],False)
 edited('array-both-nonfinite-copies',[(arrays,'d',math.nan),(arrays+8*n,'d',math.nan)])
 edited('root-context-both-copies',[(root+20,'i',7),(root+52,'i',7)])
 edited('root-stale-clock',[(root+64,'d',-1.)])
 wet=struct.unpack_from('<d',raw,root+72)[0];other=.25 if wet!=.25 else .75
 edited('root-same-size-valid-other-wet-carry',[(root+72,'d',other),(root+88,'d',other)])
 edited('root-nonfinite',[(root+72,'d',math.nan),(root+88,'d',math.nan)])
 edited('root-size',[(root+104,'i',107)])
 variations.append(('truncated',raw[:-1],True));variations.append(('trailing',raw+b'x',True))
 a.output.mkdir();q=dict(status='RUNNING_REAL_COEFFICIENT56_NATIVE_INPUT_AND_PUBLIC_STRUCTURAL_CONTROLS',actual_observer=head,method_sha256=H(Path(__file__).read_bytes()),actual_BUILD_sha256=H(buildraw),actual_profile_sha256=H((a.profile/'RESULT.json').read_bytes()),actual_original_checkpoint_sha256=H(source_raw),input_inventory=dict(project.input_inventory),day=a.day,water_polish_policy=project.water_polish_policy,controls=[],physical_model_days=0,compiler_executions=0,original_BUILD_or_native_bytes_rebound=False)
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');save()
 prior_controls={}
 if a.resume_from:
  previous_raw=(a.resume_from/'RESULT.json').read_bytes();previous=json.loads(previous_raw)
  assert previous['actual_BUILD_sha256']==q['actual_BUILD_sha256'] and previous['actual_original_checkpoint_sha256']==q['actual_original_checkpoint_sha256'] and previous['day']==a.day
  prior_controls={v['role']:v for v in previous['controls']}
 try:
  for role,value,python_refuses in [('genuine-before',raw,False),*variations,('genuine-after',raw,False)]:
   if role in prior_controls:
    old=prior_controls[role];target=a.resume_from/role
    assert old['native_sha256']==H(value)==H((target/'origin/macro.bin').read_bytes())
    stdout=(target/'donor.stdout').read_bytes();stderr=(target/'donor.stderr').read_bytes()
    assert (b'HYBRID_READY' in stdout)==old['ready'] and b'HYBRID_DAY_RETURN' not in stdout
    assert (old['python_structural_refusal'] is not None)==python_refuses
    # prepare_column rewrites only the SWP restart/start controls; the native
    # origin and all original parameter/forcing bytes stay independently bound.
    for name,digest in project.input_inventory:
     if name.lower()!='swap.swp':assert H((target/'original'/name).read_bytes())==digest
    if python_refuses:assert H((target/'forged.zip').read_bytes())==old['forged_zip_sha256'] and old['public_constructor_refusal'] and old['public_model_process_attempts']==[]
    q['controls'].append(dict(old,reused_original_control=str(target),previous_failed_cohort_report_sha256=H(previous_raw),actual_original_stdout_sha256=H(stdout),actual_original_stderr_sha256=H(stderr),native_initialization_reexecuted=False));save();print('COEFFICIENT56_RETAINED_CONTROL_READ',role,flush=True);continue
   target=a.output/role;target.mkdir();origin=target/'origin';verified=m.h.verify_checkpoint(source,a.day,meta['binding'],origin);(origin/'macro.bin').write_bytes(value)
   worker=target/'original';m.h.prepare_column(inputs,worker,m.h.ColumnStart('original',a.day,origin,verified),True,True,project)
   start=time.perf_counter();v=subprocess.run([str(m.h.executable(a.build,'day_donor')),'./swap.swp'],cwd=worker,input=b'0 0\n',capture_output=True,timeout=20)
   (target/'donor.stdout').write_bytes(v.stdout);(target/'donor.stderr').write_bytes(v.stderr);ready=b'HYBRID_READY' in v.stdout
   assert b'HYBRID_DAY_RETURN' not in v.stdout
   genuine=role.startswith('genuine');valid_other_state=role=='root-same-size-valid-other-wet-carry';assert ready==(genuine or valid_other_state),(role,v.stdout[-800:],v.stderr[-800:])
   if not genuine and not valid_other_state:assert v.returncode!=0
   try:validate_candidate(value,receipt,project)
   except ValueError as error:refusal=str(error)
   else:refusal=None
   assert (refusal is not None)==python_refuses,(role,refusal)
   item=dict(role=role,native_sha256=H(value),ready=ready,returncode=v.returncode,python_structural_refusal=refusal,compiled_initialization_seconds=time.perf_counter()-start)
   if python_refuses:
    parts=dict(files);bad=json.loads(files['checkpoint.json']);bad['files']['macro.bin']=H(value);parts['macro.bin']=value;parts['checkpoint.json']=(json.dumps(bad,indent=2)+'\n').encode()
    forged=target/'forged.zip'
    with zipfile.ZipFile(forged,'x',zipfile.ZIP_DEFLATED) as z:
     for name,b in parts.items():z.writestr(name,b)
    original_popen=subprocess.Popen;attempts=[]
    def no_model(command,*args,**kwargs):
     if Path(str(command[0])).stem in ('day_donor','day_kernel'):
      attempts.append(list(map(str,command)));raise AssertionError('Model launch before structural refusal')
     return original_popen(command,*args,**kwargs)
    subprocess.Popen=no_model
    try:CoupledDailyColumn(a.build,a.reference_work,target/'public',project,'coefficient56',origin=forged,day=a.day,adopt_native=True)
    except ValueError as error:item.update(public_constructor_refusal=str(error),forged_zip_sha256=H(forged.read_bytes()))
    else:raise AssertionError('Structural forgery accepted by public constructor')
    finally:subprocess.Popen=original_popen
    assert not attempts;item['public_model_process_attempts']=attempts
   q['controls'].append(item);save();print('COEFFICIENT56_NATIVE_CONTROL',role,flush=True)
  assert source.read_bytes()==source_raw and (a.build/'BUILD.json').read_bytes()==buildraw
  q.update(status='REAL_COMPILED_COEFFICIENT56_INPUT_WITNESSES_AND_STRUCTURAL_PUBLIC_EARLY_REFUSALS_PASS',compiled_refusals=len(variations)-1,genuine_compiled_controls=2,valid_alternative_native_dynamic_state_acceptances=1,public_early_structural_refusals=sum(v[2] for v in variations),consistent_finite_input_array_forgeries_require_original_compiled_TTUTIL_witness=True)
 except Exception as error:q.update(status='FAILED_REAL_COEFFICIENT56_CONTROLS_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],flush=True)
if __name__=='__main__':main()
