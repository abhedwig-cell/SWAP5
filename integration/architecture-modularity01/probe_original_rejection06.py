"""Observe an actual original-provider Task2 refusal before caller recovery.

Diagnostic adapter only; no old BUILD identity is rebound and no physics or
receipt tolerance is relaxed. All inherited objects are hash verified.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

R=Path(__file__).resolve().parents[2]
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--bundle',type=Path,required=True)
    p.add_argument('--cache',type=Path,required=True)
    p.add_argument('--case',type=Path)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--candidate-headcalc',action='store_true')
    p.add_argument('--retained-baseline',action='store_true')
    p.add_argument('--fault',choices=('missing','nonfinite','newton'),default='missing')
    p.add_argument('--mode',choices=('refusal','retry','direct'),default='refusal')
    a=p.parse_args();base=a.bundle.resolve();out=a.output.resolve();out.mkdir(exist_ok=True)
    provider=a.cache.resolve()/'provider';meta=json.loads((base/'BUILD.json').read_text());identity=meta['identity']
    record=dict(source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),
        status='PREPARING_ACTUAL_REFUSAL_DIAGNOSTIC',base_BUILD_sha256=H(base/'BUILD.json'),
        original_BUILD_rebound=False,qualification_or_admission=False,events=[])
    def save():(out/'REJECTION06.json').write_text(json.dumps(record,indent=2)+'\n')
    def run(argv,label,cwd=out,stdin=None):
        tick=time.monotonic();q=subprocess.run(list(map(str,argv)),cwd=cwd,input=stdin,capture_output=True,timeout=60)
        (out/(label+'.stdout')).write_bytes(q.stdout);(out/(label+'.stderr')).write_bytes(q.stderr)
        row=dict(label=label,argv=list(map(str,argv)),returncode=q.returncode,seconds=time.monotonic()-tick,
                 stdout_sha256=H(out/(label+'.stdout')),stderr_sha256=H(out/(label+'.stderr')))
        record['events'].append(row);save();return q
    sys.path.insert(0,str(R/'app/hybrid_water'))
    import daily_host as host
    from experimental_project import load
    from daily_coupling import validate_bundle
    project=load(a.case or a.cache/'independent-water',original_output=True,time_step_policy='configured-dtmax-physical-growth-v2',
        tillage_reference='tillage-saturated-redistribution-reference48-v1',water_polish_policy='tillage-strict-water-1e-12-pond-jacobian48-v2')
    assert not (a.candidate_headcalc and a.retained_baseline)
    if not (a.candidate_headcalc or a.retained_baseline):
        validate_bundle(base,provider,project)
    else:
        # Explicit changed-source experiment, never an old public BUILD reuse.
        # The complete unchanged baseline was already validated by the first
        # causal actor; authenticate all source identities against retained Git.
        component=identity['original_typed_interface']
        changed={path for path,digest in component['typed_source_files'].items() if H(R/path)!=digest}
        assert changed=={'src/legacy/b1_10_port/headcalc.f90','src/adapter/mod_b110_production_soil_water_task2.f90'}
        for path,digest in component['typed_source_files'].items():
            old=subprocess.check_output(['git','show','1a5e331ad95a9fd2d9bd5925719dc0805852c2e0:'+path],cwd=R)
            assert digest in (hashlib.sha256(old).hexdigest(),hashlib.sha256(old.replace(b'\n',b'\r\n')).hexdigest())
        record['changed_source_experiment_not_old_public_validation']=True
        record['retained_old_native_baseline']=a.retained_baseline
    save()
    source=(base/'original_trial_receipt.f90').read_text()
    record['actual_base_adapter_sha256']=H(base/'original_trial_receipt.f90')
    anchor='  private\n';assert source.count(anchor)==1
    source=source.replace(anchor,anchor+'  logical, save :: diagnostic_first=.true., diagnostic_refuse=.false.\n  character(16),save :: diagnostic_fault="missing"\n')
    source=source.replace('only: ieee_is_finite','only: ieee_is_finite,ieee_value,ieee_quiet_nan',1)
    source=source.replace('only: real64\n','only: real64,int8\n',1)
    anchor='    real(real64) :: target, published_total\n';assert source.count(anchor)==1
    source=source.replace(anchor,anchor+'    integer :: saved_maxit09,saved_backtracking09\n    real(real64),allocatable :: diagnostic_origin(:),diagnostic_after(:)\n    integer(int8),allocatable :: private_origin(:),private_after(:)\n    integer :: private_unit\n    character(16) :: diagnostic_mode\n')
    anchor='    if (continuous_constitutive) then\n'
    assert source.count(anchor)==1
    before='''    call get_environment_variable('ARCH06_MODE',diagnostic_mode)
    call get_environment_variable('ARCH09_FAULT',diagnostic_fault)
    if (trim(diagnostic_mode)=='direct') diagnostic_first=.false.
    if (diagnostic_first) then
       diagnostic_first=.false.;diagnostic_refuse=.true.
       block
         use variables,only:h,theta,pond,gwl,qtop,qbot,runots,epd,reva,runon,k,kmean,itnumb
         diagnostic_origin=[h(1:numnod),theta(1:numnod),pond,gwl,qtop,qbot,runots,epd,reva,runon,k(1:numnod),kmean(1:numnod+1),real(reshape(itnumb,[size(itnumb)]),real64)]
       end block
       call observe_private_capsules(private_origin)
       open(newunit=private_unit,file='private-origin.bin',access='stream',form='unformatted',status='new')
       write(private_unit)private_origin;close(private_unit)
       block
          use variables,only:maxit,maxbacktr
          saved_maxit09=maxit;saved_backtracking09=maxbacktr
          if(trim(diagnostic_fault)=='newton')then
             maxit=2;maxbacktr=1
          endif
       end block
    end if
'''
    source=source.replace(anchor,before+anchor)
    anchor='    if (.not. fldecdt) then\n';assert source.count(anchor)==1
    after='''    if (diagnostic_refuse) then
       block
         use variables,only:h,theta,pond,gwl,qtop,qbot,runots,epd,reva,runon,k,kmean,itnumb
         diagnostic_after=[h(1:numnod),theta(1:numnod),pond,gwl,qtop,qbot,runots,epd,reva,runon,k(1:numnod),kmean(1:numnod+1),real(reshape(itnumb,[size(itnumb)]),real64)]
       end block
       write(*,*) 'ARCH06_REAL_REFUSAL',fldecdt
       write(*,*) 'ARCH06_CHANGED_DEFINED_PHYSICAL_WORDS',count(diagnostic_origin/=diagnostic_after)
       write(*,*) 'ARCH06_MAX_PHYSICAL_DELTA',maxval(abs(diagnostic_origin-diagnostic_after))
       write(*,*) 'ARCH06_HEAD_DELTA',maxval(abs(diagnostic_origin(:numnod)-diagnostic_after(:numnod)))
       call observe_private_capsules(private_after)
       open(newunit=private_unit,file='private-after.bin',access='stream',form='unformatted',status='new')
       write(private_unit)private_after;close(private_unit)
       write(*,*) 'ARCH06_PRIVATE_CAPSULE_BYTES',size(private_origin),size(private_after)
       if(size(private_origin)/=size(private_after))error stop 'Rejected trial resized private capsule'
       if(any(private_origin/=private_after))error stop 'Rejected trial changed original private capsule'
       print *, 'ARCH06_EXISTING_PRIVATE_CAPSULE_BYTES_EXACT'
       if (.not.fldecdt) error stop 'Diagnostic did not execute a real refusal'
       if(any(diagnostic_origin/=diagnostic_after))error stop 'Rejected original trial changed physical state before caller recovery'
       block
          use variables,only:maxit,maxbacktr
          maxit=saved_maxit09;maxbacktr=saved_backtracking09
       end block
       write(*,*)'ARCH09_REFUSAL_CAUSE',trim(diagnostic_fault)
       if (trim(diagnostic_mode)=='retry') then
          diagnostic_refuse=.false.
          if (continuous_constitutive) then
             call run_b110_production_task2(receipt_provider=provider,receipt_tolerance_cm=target, &
                  receipt_polish_iterations=1,require_top_linearization=.true.,accepted_physical_receipt=accepted, &
                  constitutive_provider=hydraulic_provider,consistent_conductivity=.true.)
          else
          call run_b110_production_task2(receipt_provider=provider,receipt_tolerance_cm=target, &
               receipt_polish_iterations=1,require_top_linearization=.true.,accepted_physical_receipt=accepted)
          end if
          if(fldecdt)error stop 'Immediate valid retry refused'
          print *, 'ARCH06_IMMEDIATE_VALID_RETRY_ACCEPTED'
       else
          stop 'ACTUAL_ORIGINAL_TRIAL_REFUSAL_PRESERVES_OBSERVED_PHYSICAL_WORDS'
       end if
    end if
'''
    source=source.replace(anchor,after+anchor)
    anchor='    receipt%available = ieee_is_finite(receipt%integrated_residual_cm)\n';assert source.count(anchor)==1
    source=source.replace(anchor,anchor+'    if (diagnostic_refuse.and.trim(diagnostic_fault)=="missing")receipt%available=.false.\n    if (diagnostic_refuse.and.trim(diagnostic_fault)=="nonfinite")then\n       receipt%available=.true.;receipt%integrated_residual_cm=ieee_value(0d0,ieee_quiet_nan)\n    endif\n')
    anchor='end module original_trial_receipt';assert source.count(anchor)==1
    helper='''subroutine observe_private_capsules(bytes)
    use MOD_irrigation,only:hybrid_irrigation_checkpoint
    use MOD_wofost,only:hybrid_wofost_checkpoint
    use MOD_integral,only:hybrid_output_calendar_checkpoint
    use hybrid_tillage_process_state,only:tillage_checkpoint
    integer(int8),allocatable,intent(out)::bytes(:)
    integer::u,n
    open(newunit=u,status='scratch',access='stream',form='unformatted')
    call hybrid_irrigation_checkpoint(u,.false.)
    call hybrid_wofost_checkpoint(u,.false.)
    call hybrid_output_calendar_checkpoint(u,.false.)
    call tillage_checkpoint(u,.false.)
    inquire(unit=u,size=n);allocate(bytes(n));read(u,pos=1)bytes;close(u)
  end subroutine observe_private_capsules
'''
    source=source.replace(anchor,helper+anchor)
    src=out/'original_trial_receipt.f90';src.write_text(source)
    record['diagnostic_source_sha256']=H(src)
    fc=shutil.which('gfortran');assert H(fc)==identity['compiler_sha256']
    flags=identity['donor_flags'];includes=['-I'+str(out),'-I'+str(base),'-I'+str(base/'typed-soil-water'),'-I'+str(provider/'build/swap-obj'),'-I'+str(provider/'build/ttutil-obj')]
    typed=identity['original_typed_interface']
    replacements={}
    if a.candidate_headcalc:
        flags0=[v for v in typed['typed_flags'] if not v.startswith(('-I','-J'))]
        for path in ('src/adapter/mod_b110_production_soil_water_task2.f90','src/legacy/b1_10_port/headcalc.f90'):
            candidate=out/('candidate-'+Path(path).stem+'.o')
            q=run([fc,*flags0,*includes,'-J'+str(out),'-c',R/path,'-o',candidate],'compile_candidate_'+Path(path).stem)
            assert q.returncode==0,q.stderr.decode(errors='replace')[-2000:]
            replacements[Path(path).stem]=candidate
        record['candidate_sources']={path:H(R/path) for path in changed}
    q=run([fc,*flags,*includes,'-J'+str(out),'-c',src,'-o',out/'original_trial_receipt.o'],'compile_diagnostic')
    assert q.returncode==0,q.stderr.decode(errors='replace')[-2000:]
    for name,digest in identity['donor_objects'].items():assert H(provider/'build/swap-obj'/name)==digest
    for name,digest in identity['donor_generated'].items():assert H(base/name)==digest
    for name,digest in typed['native_artifacts'].items():assert H(base/name)==digest
    generated={p.name:p for p in base.glob('*.o')}
    generated['original_trial_receipt.o']=out/'original_trial_receipt.o'
    native=[Path(row['object']) for row in json.loads((base/'typed-soil-water/ORIGINAL_TYPED_CLOSURE.json').read_text())['events']]
    native=[next((obj for stem,obj in replacements.items() if p.name.endswith('-'+stem+'.o')),p) for p in native]
    original=[p for p in sorted((provider/'build/swap-obj').glob('*.o')) if p.name not in generated and p.name!='headcalc.o']
    objects=[*original,*generated.values(),*native]
    assert len(set(map(str,objects)))==len(objects)
    record['actual_objects']={str(p):H(p) for p in objects};save()
    rsp=out/'link.rsp';rsp.write_text('\n'.join('"'+str(p).replace('\\','/')+'"' for p in [*objects,provider/'build/ttutil-obj/libttutil.a']))
    exe=out/'rejection06.exe';q=run([fc,'-fopenmp','-o',exe,'@'+str(rsp)],'link_diagnostic')
    assert q.returncode==0,q.stderr.decode(errors='replace')[-3000:]
    case=out/'case';shutil.copytree(a.case or a.cache/'independent-water',case)
    host.project_case(case,project)
    os.environ['ARCH06_MODE']=a.mode
    os.environ['ARCH09_FAULT']=a.fault
    record['fault']=a.fault
    q=run([exe,'./swap.swp'],'actual_rejection',cwd=case,stdin=('1 '+str(project.start_clock+1)+'\n0 -1\n').encode())
    record['executable_sha256']=H(exe)
    record['mode']=a.mode
    record['native_files']={name:H(case/name) for name in host.CHECKPOINT_FILES if (case/name).exists()}
    completed=(q.returncode==100 and 'Swap normal completion!' in q.stdout.decode(errors='replace')
               and len(record['native_files'])==len(host.CHECKPOINT_FILES)
               and 'HYBRID_DAY_RETURN 1' in q.stdout.decode(errors='replace'))
    record['normal_original_exit100_with_complete_native']=completed
    record['status']=('ACTUAL_COMPLETE_NATIVE_'+a.mode.upper() if completed else
        'ACTUAL_REJECTION_FAILURE_RETAINED' if q.returncode else 'ACTUAL_OBSERVED_PHYSICAL_WORDS_PRESERVED')
    assert H(base/'BUILD.json')==record['base_BUILD_sha256'];save()
    print(record['status']);print('\n'.join(x for x in q.stdout.decode(errors='replace').splitlines() if 'ARCH06_' in x));print(q.stderr.decode(errors='replace')[-800:])

if __name__=='__main__':main()
