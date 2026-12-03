"""Private-body read-only diagnostics of the literal eight-step refinement refusal."""
import json
import os
import shutil
import sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_cold_material import PREVIOUS
from run_science03_candidate_frontier import PROVIDER,PREFLIGHT

RAW=PREVIOUS.parent/os.environ.get('SWAP5_REFINE_DIAG_PARENT','time-refine18')

ADJACENT='''    subroutine adjacent_bracket(time,residual,done)
      real(real64),intent(in)::time,residual
      logical,intent(out)::done
      real(real64)::neighbor,rf,nwet,nh,current,current_residual
      integer::step
      type(arrival_source_result_t)::neighbor_source
      done=.false.
      if(residual==0.or.abs(residual)>4*margin*spacing(time))return
      current=time;current_residual=residual
      do step=1,4
        neighbor=nearest(current,sign(1d0,current_residual))
        if(neighbor<lo.or.neighbor>hi)return
        if(neighbor==lo)then
          rf=rl
        else if(neighbor==hi)then
          rf=rh
        else
          call value(neighbor,rf,nwet,nh,neighbor_source)
          if(.not.alive)return
        endif
        if(rf*current_residual<0)then
          if(current_residual>0)then
            lo=current;rl=current_residual;hi=neighbor;rh=rf
          else
            lo=neighbor;rl=rf;hi=current;rh=current_residual
          endif
          done=.true.;return
        endif
        if(rf==0)return
        current=neighbor;current_residual=rf
      enddo
    end subroutine
'''
ORIGINAL_ORDER='''    report%stage='lower-bound'
    call value(lo,rl,wet,hs,source)
    if(.not.alive)return
    report%stage='upper-bound'
    call value(hi,rh,wet,hs,upper)
    if(.not.alive)return
    if(rl<=0.or.rh>=0)then
      report%stage='boundary-root-not-bracketed';return
    endif
'''
UPPER_FIRST='''    report%stage='upper-bound'
    call value(hi,rh,wet,hs,upper)
    if(.not.alive)return
    if(rh>=0)then
      report%stage='upper-root-sign-not-negative';return
    endif
    report%stage='lower-bound'
    call value(lo,rl,wet,hs,source)
    if(.not.alive)return
    if(rl<=0)then
      report%stage='boundary-root-not-bracketed';return
    endif
'''


def run(opt,candidate=False,upper_first=False,capture=False,lower_bound=False,source_cost=False):
    b=json.loads((RAW/(opt+'-build.json')).read_text())
    uniform_refinement=Path(b['objects'][-1]['source']).name.startswith('science03_time_refine')
    number=1
    kind='source-cost-diagnostic' if source_cost else ('lower-bound-candidate' if lower_bound else ('upper-first-capture' if capture else ('upper-first-candidate' if upper_first else ('adjacent-candidate' if candidate else 'diagnostic'))))
    any_candidate=candidate or upper_first
    if upper_first:assert RAW.name in ('source-receipt-continuation','lower-bound-continuation')
    while (Path(RES[opt]['path'])/f'worker-science03-refine-{kind}{number:03d}').exists():number+=1
    folder=Path(RES[opt]['path'])/f'worker-science03-refine-{kind}{number:03d}';folder.mkdir()
    for e in b['objects']:
        assert sha(REPO/e['source'])==e['source_sha256']
        assert sha(e['object'])==e['object_sha256']
        for path,digest in e.get('modules',{}).items():
            assert sha(path)==digest;shutil.copyfile(path,folder/Path(path).name)
    changes=(
        ('src/runtime/mod_macropore_pooled_material_provider.f90',"      call fail(self,built%status,'active-candidate-builder');return",PROVIDER),
        ('src/runtime/mod_macropore_single_column_runtime.f90','            preflight_work=arrival_report%work_used',PREFLIGHT),
        ('src/runtime/mod_macropore_arrival_location.f90','      used=used+s%work_used;report%work_used=used',
         "      write(0,*)'REFINE_SOURCE_QUERY ',begin,day,z,used,s%work_used,s%valid,s%status,trim(s%stage), &\n        s%rate,s%reference,s%cut_iterations\n"),
        ('src/runtime/mod_macropore_arrival_location.f90','      res=dmass-dt*(lower_rate+s%rate)',
         "      write(0,*)'REFINE_BOUNDARY_ROW ',begin,day,dmass-dt*(lower_rate+s%rate),used\n"),
        ('src/runtime/mod_macropore_arrival_location.f90','      lower_rate=conductance*(lower_head-drop)',
         "      write(0,'(A,5ES27.17)')'REFINE_POINT_SOURCE_PROOF ',day,z,s%rate_error,s%past_crossing_margin,s%mean_error\n"),
        ('src/runtime/mod_macropore_arrival_location.f90',"    report%root_work=used;report%stage='prepare-terminal-left-closed-right'",
         "    write(0,*)'REFINE_ROOT_PREPARATION ',used,lo,hi,rl,rh,it\n"),
        ('src/transaction/mod_transaction_reference.f90','      result%temporal_error = terr',
         "      write(0,*)'REFINE_ACTUAL_TEMPORAL ',t0,attempt_dt,terr,policy%temporal_tolerance\n"),
        ('src/runtime/mod_macropore_arrival_preparation.f90','    report%work_used=report%work_used+source%work_used',
         "    write(0,*)'REFINE_PREPARATION_SOURCE ',report%work_used,source%work_used,source%valid,source%status,trim(source%stage)\n"),
        ('src/runtime/mod_macropore_arrival_preparation.f90',"    report%stage='left-source';remaining=limit-report%work_used",
         "    write(0,'(A,4ES27.17)')'REFINE_PREPARATION_POINT ',day,wet(1),saturated%horizontal_conductivity(1),shape(1)\n"),
    )
    if source_cost:
        changes=changes+(
            ('src/process/macropore/mod_macropore_arrival_source.f90',"          result%stage='grown-past-clock-bound'",
             "          write(0,*)'COST_PAST_BEGIN ',end_day,idx,result%work_used,width\n"),
            ('src/process/macropore/mod_macropore_arrival_source.f90',"          if(fl<=0)cycle",
             "          if(fl<=0)write(0,*)'COST_PAST_DARCY ',end_day,idx,result%work_used,fl\n"),
            ('src/process/macropore/mod_macropore_arrival_source.f90',"          past_extra=past_extra+past_speed*amount",
             "          write(0,*)'COST_PAST_ACTIVE ',end_day,idx,result%work_used,past_speed*amount\n"),
            ('src/process/macropore/mod_macropore_arrival_source.f90',"      result%stage='grown-young-cut'",
             "      write(0,*)'COST_YOUNG_BEGIN ',end_day,result%work_used,past_extra\n"),
            ('src/process/macropore/mod_macropore_arrival_source.f90',"      result%stage='grown-final-source-gate'",
             "      write(0,*)'COST_YOUNG_END ',end_day,result%work_used,young_extra,cut,whole\n"),
        )
    replacements={};compiled=[]
    for label,marker,extra in changes:
        e=next(e for e in b['objects'] if e['source']==label)
        text=(REPO/label).read_text();assert marker in text
        source=folder/Path(label).name
        if candidate and label.endswith('mod_macropore_arrival_location.f90') and not source.exists():
            a=text.index('    subroutine adjacent_bracket(');end=text.index('    subroutine grown_family_binding()',a)
            text=text[:a]+ADJACENT+text[end:]
        if upper_first and label.endswith('mod_macropore_arrival_location.f90') and not source.exists():
            assert text.count(ORIGINAL_ORDER)==1
            text=text.replace(ORIGINAL_ORDER,UPPER_FIRST)
            if lower_bound:
                from science03_lower_bound_patch import patch
                text=patch(text)
            if capture:
                marker_start='    prepared=arrival_preparation_t();report=arrival_location_report_t();limit=20000;used=0;alive=.true.'
                interface='''    interface
      subroutine capture_private_arrival_prefix(m,matrix)
        import::macropore_continuation_state_t,soil_water_physical_state_t
        type(macropore_continuation_state_t),intent(in)::m
        type(soil_water_physical_state_t),intent(in)::matrix
      end subroutine
    end interface
'''
                assert text.count(marker_start)==1
                text=text.replace(marker_start,interface+marker_start)
                marker_ready='    if(.not.ok.or..not.associated(request%evaluation%constitutive))return'
                assert text.count(marker_ready)==1
                text=text.replace(marker_ready,marker_ready+'\n    call capture_private_arrival_prefix(accepted,request%base_state)')
        if source.exists():text=source.read_text()
        source.write_text(text.replace(marker,extra+marker))
        obj=folder/(source.stem+'.o')
        flags=[f for f in e['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(folder),'-J'+str(folder)]
        recipe=command([COMPILER,*flags,'-c',source,'-o',obj],folder)
        assert recipe['returncode']==0,recipe
        for path,digest in e.get('modules',{}).items():assert sha(folder/Path(path).name)==digest
        compiled.append(dict(original=label,original_sha256=e['source_sha256'],source=str(source),source_sha256=sha(source),
            object=str(obj),object_sha256=sha(obj),compile=recipe,public_modules_exact=True))
        replacements[label]=obj
    exe=folder/'diagnostic.exe'
    extra_objects=[];capture_build=None
    if capture:
        capture_source=REPO/'tests/macro_complete01/science03_capture_private_arrival.f90'
        capture_object=folder/'capture.o'
        flags=[f for f in b['objects'][0]['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(folder),'-J'+str(folder)]
        recipe=command([COMPILER,*flags,'-c',capture_source,'-o',capture_object],folder)
        assert recipe['returncode']==0,recipe
        capture_build=dict(source=str(capture_source),source_sha256=sha(capture_source),object=str(capture_object),
            object_sha256=sha(capture_object),compile=recipe)
        extra_objects.append(capture_object)
    link=command([COMPILER,'-'+opt,*[replacements.get(e['source'],e['object']) for e in b['objects']],*extra_objects,'-o',exe],folder)
    assert link['returncode']==0,link
    index=1
    while (RAW/f'{opt}-{kind}{index:03d}').exists():index+=1
    dest=RAW/f'{opt}-{kind}{index:03d}';dest.mkdir()
    os.environ['SWAP5_DIAG_MATERIAL_EVENTS']='1'
    old=json.loads((RAW/(opt+'-result.json')).read_text())
    input_path=Path(old['runs'][0]['argv'][1])
    capsule=dest/'checkpoint.bin' if uniform_refinement else Path(old['runs'][0]['argv'][3])
    native=command([exe,input_path,'write',capsule,dest],dest)
    (dest/'native.json').write_text(json.dumps(native,indent=2)+'\n')
    original=Path(old['folder'])
    if not any_candidate:
        assert native['stdout']==old['runs'][0]['stdout']
        for p in (original/'write').glob('*.bin'):assert (dest/p.name).read_bytes()==p.read_bytes()
    elif candidate:
        assert (dest/'checkpoint.bin').read_bytes()==(original/'checkpoint.bin').read_bytes()
    else:
        assert (dest/'retry.bin').read_bytes()==(original/'write/retry.bin').read_bytes()
    reader=None
    if any_candidate:
        read_dest=dest/'read';read_dest.mkdir()
        own_capsule=dest/('retry.bin' if upper_first else 'checkpoint.bin')
        reader=command([exe,input_path,'read',own_capsule,read_dest],read_dest)
        (dest/'reader.json').write_text(json.dumps(reader,indent=2)+'\n')
        assert reader['returncode']==native['returncode']
        if native['returncode']==0:
            assert upper_first and (dest/'continued.bin').read_bytes()==(read_dest/'continued.bin').read_bytes()
        else:
            assert (dest/'refusal-owner.bin').read_bytes()==(read_dest/'refusal-owner.bin').read_bytes()
        for root in (dest,read_dest):
            for before in root.glob('step*-before.bin'):
                assert before.read_bytes()==before.with_name(before.name.replace('-before','-after')).read_bytes()
        if capture:
            for name in ('private-half-macro.bin','private-half-matrix.bin'):
                assert (dest/name).read_bytes()==(read_dest/name).read_bytes()
            previous=json.loads((RAW/(opt+'-upper-first-candidate.json')).read_text())
            assert native['stdout']==previous['native']['stdout'] and reader['stdout']==previous['reader']['stdout']
    result=dict(replacements=compiled,link=link,native=native,reused_objects=b['objects'],
        executable=str(exe),executable_sha256=sha(exe),input_sha256=sha(input_path),
        folder=str(dest),reader=reader,public_modules_exact=True,diagnostics_only=not any_candidate,
        ordering_only_candidate=upper_first and not lower_bound,lower_bound_candidate=lower_bound,source_cost_only=source_cost,capture_build=capture_build,full_macro_goal_achieved=False)
    (dest/(kind+'.json')).write_text(json.dumps(result,indent=2)+'\n')
    (RAW/(opt+'-'+kind+'.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(opt,kind,native['returncode'])
    print('\n'.join(l for l in native['stderr'].splitlines() if l.startswith((' REFINE',' ARRIVAL_PREFLIGHT'))))


if __name__=='__main__':run(sys.argv[1],len(sys.argv)>2 and sys.argv[2]=='candidate',
    len(sys.argv)>2 and sys.argv[2] in ('upper-first','upper-first-capture','lower-bound'),len(sys.argv)>2 and sys.argv[2]=='upper-first-capture',
    len(sys.argv)>2 and sys.argv[2]=='lower-bound')
