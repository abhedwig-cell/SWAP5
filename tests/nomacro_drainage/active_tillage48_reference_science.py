"""Independent original-module counterexample and critical-law raw observations."""
from pathlib import Path
from contextlib import ExitStack
import hashlib,io,json,struct,zipfile,sys
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from active_tillage48_host_science import crc64
import original_tillage_saturated_reference48 as corrected
from original_tillage_saturated48_probe import diagnostic
DATA='12be93dd33a25bdcc32f2668cf867721d1845b25'
SHA=lambda b:hashlib.sha256(b).hexdigest()

def audit(proof=None):
 proof=proof or GitArchiveSource(R,DATA);saturation=[];critical=[]
 original=proof.git('show',proof.revision+':reference/swap-4.3.1/patches/NOMACRO-TILLAGE-MATCHING-READS-01/original-tillage.f90');assert SHA(original)==corrected.ORIGINAL_SHA
 with ExitStack() as stack:
  old=Archive(proof,'TILLAGE48_DISCOVERY_AND_REFERENCE_COMPONENT_RAW_V1',stack);saved=Archive(proof,'TILLAGE48_CAUCHY3_SELECTED_SOURCE_REFUSAL_AND_ORIGINAL_CRITICAL_ORACLE_DISCOVERY_RAW_V1',stack)
  for opt in ('O0','O2'):
   root='evidence/tillage48-saturated-component-'+opt+'-v2';q=json.loads(old.get(root+'/RESULT.json'));assert q['status']=='REAL_PREVIOUS_ZERO_CAPACITY_WATER_LOSS_CORRECTED_POND_TRANSFER_AND_EXACT_UNSATURATED_CONTROL_PASS' and q['physical_model_days']==q['dynamic_SWAP_calls']==0 and q['original_source']==corrected.ORIGINAL_SHA and q['previous_reference']==corrected.previous.REFERENCE_SHA and q['corrected_reference']==corrected.REFERENCE_SHA
   runs=[c for c in q['commands'] if c['kind']=='original_initialization'];assert len(runs)==len(q['contexts'])==4 and all(c['returncode']==0 for c in q['commands']);unsaturated=[]
   for c,command in zip(q['contexts'],runs,strict=True):
    production=(corrected.previous.source(original) if c['source_role']=='previous38' else corrected.source(original));build='work/tillage48-saturated-component-'+opt+'-v2/'+c['source_role'];source=old.get(build+'/tillage.f90');assert source==diagnostic(production) and SHA(source)==c['diagnostic_sha256'] and SHA(production)==c['actual_production_sha256'];assert SHA(old.get(build+'/saturated48.exe'))==c['actual_executable_sha256']
    stdout=old.get(root+'/'+command['stdout']);assert b'NO_DYNAMIC_SWAP_TASK_OR_MODEL_PERIOD_EXECUTED' in stdout and not old.get(root+'/'+command['stderr']);rows=[list(map(float,v.split()[1:])) for v in stdout.decode().splitlines() if v.startswith('SATURATED48_WITNESS ')];assert rows==[c['values']]
    before,after,oldpond,pond,oldsat,newsat,thickness,excess,capacity,error=rows[0];assert abs(error)<1e-10
    if c['state']=='SATURATED_ZERO_CAPACITY':
     independent=(oldsat-newsat)*thickness;assert independent>0 and capacity==0 and abs(independent-excess)<1e-12
     if c['source_role']=='previous38':assert abs(before-after-independent)<1e-12 and pond==oldpond and c['old_counterexample_expected']
     else:assert abs(before-after)<1e-12 and abs(pond-oldpond-independent)<1e-12 and not c['old_counterexample_expected']
    else:assert c['state']=='UNSATURATED_NONZERO_CAPACITY' and capacity>0 and abs(before-after)<1e-12;unsaturated.append(rows[0])
   assert len(unsaturated)==2 and unsaturated[0]==unsaturated[1];saturation.append(dict(optimization=opt,actual_source=q['actual_source'],old_loss_and_corrected_transfer_cm=q['contexts'][0]['independent_expelled_cm'],old_and_new_unsaturated_observations_exact=True))
   root='evidence/tillage48-original-critical-watcon-'+opt+'-v1';q=json.loads(saved.get(root+'/RESULT.json'));assert q['physical_model_days']==q['dynamic_SWAP_calls']==0 and q['status']=='REAL_ORIGINAL_WATCON_CRITICAL_SECANT_REFERENCE_PASS_ANALYTIC_ONLY_ORACLE_COUNTEREXAMPLE_CONFIRMED';build='work/tillage48-original-critical-watcon-'+opt+'-v1';assert SHA(saved.get(build+'/MOD_MvG_functions.f90'))==q['actual_original_MvG_source_sha256']=='a27252d216da65ce20ed3a173ade5404a0f31241ac87349edadb3b3ff9d63390';assert SHA(saved.get(build+'/original-critical-watcon.exe'))==q['actual_executable_sha256']
   origin=[name for name,item in saved.names.items() if isinstance(item,dict) and item['sha256']==q['actual_parameter_origin_native_zip_sha256']];assert len(origin)==1
   with zipfile.ZipFile(io.BytesIO(saved.get(origin[0]))) as z:raw=z.read('macro.bin');manifest=json.loads(z.read('checkpoint.json'));assert SHA(raw)==manifest['files']['macro.bin']
   footer=len(raw)-struct.unpack_from('<q',raw,len(raw)-8)[0];payload=footer+160;assert crc64(raw[footer:-16])==struct.unpack_from('<Q',raw,len(raw)-16)[0] and crc64(raw[payload+136:-40])==struct.unpack_from('<Q',raw,len(raw)-40)[0];_,phase,nl,nn,nc=struct.unpack_from('<5i',raw,payload+136);assert phase==2 and nc>=12;at=payload+164+4*nn+4*nl+24*nn+8*nl;p=list(struct.unpack_from('<12d',raw,at+8*nc*(q['parameter_layer']-1)));assert p==q['actual_parameters'] and p[8]==0
   command=q['commands'][-1];assert command['returncode']==0 and all(c['returncode']==0 for c in q['commands']);stdout=saved.get(root+'/'+command['stdout']);assert b'NO_DYNAMIC_SWAP_TASK_OR_MODEL_PERIOD_EXECUTED' in stdout and not saved.get(root+'/'+command['stderr']);rows=[list(map(float,v.split()[1:])) for v in stdout.decode().splitlines() if v.startswith('ORIGINAL_CRITICAL_WATCON ')];assert rows==q['actual_original_calls'] and len(rows)==7
   analytic=lambda h:p[0]+(p[1]-p[0])/(1+abs(p[3]*h)**p[5])**p[6];crit=analytic(-.01);capacity=(p[1]-crit)/.01;errors=[];bare=[]
   for h,value in rows:
    expected=p[1] if h>=0 else min(p[1],crit+capacity*(h+.01)) if h>-.01 else analytic(h);errors.append(abs(value-expected));bare.append(abs(value-analytic(h)))
   assert max(errors)<1e-15 and max(bare)>1e-8 and abs(crit-q['independent_critical_water'])<1e-15 and abs(capacity-q['independent_secant_capacity'])<1e-15
   critical.append(dict(optimization=opt,actual_source=q['actual_source'],actual_parameter_origin_native_zip_sha256=q['actual_parameter_origin_native_zip_sha256'],original_critical_law_max_error=max(errors),bare_analytic_counterexample_max_error=max(bare),actual_original_calls=7))
 return dict(status='REAL_ORIGINAL_ZERO_CAPACITY_COUNTEREXAMPLE_CORRECTED_TRANSFER_EXACT_UNSATURATED_AND_CRITICAL_SECANT_RAW_OBSERVATIONS_PASS',actual_data=proof.revision,saturation=saturation,critical=critical,original_reference38_preserved=True,separate_reference48=corrected.REFERENCE_SHA,model_executions=0,compiler_executions=0,old_failure_roles_not_reclassified=True)
