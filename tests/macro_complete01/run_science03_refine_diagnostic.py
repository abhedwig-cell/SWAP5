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


def run(opt,candidate=False):
    b=json.loads((RAW/(opt+'-build.json')).read_text())
    number=1
    kind='adjacent-candidate' if candidate else 'diagnostic'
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
    replacements={};compiled=[]
    for label,marker,extra in changes:
        e=next(e for e in b['objects'] if e['source']==label)
        text=(REPO/label).read_text();assert marker in text
        source=folder/Path(label).name
        if candidate and label.endswith('mod_macropore_arrival_location.f90') and not source.exists():
            a=text.index('    subroutine adjacent_bracket(');end=text.index('    subroutine grown_family_binding()',a)
            text=text[:a]+ADJACENT+text[end:]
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
    link=command([COMPILER,'-'+opt,*[replacements.get(e['source'],e['object']) for e in b['objects']],'-o',exe],folder)
    assert link['returncode']==0,link
    index=1
    while (RAW/f'{opt}-{kind}{index:03d}').exists():index+=1
    dest=RAW/f'{opt}-{kind}{index:03d}';dest.mkdir()
    os.environ['SWAP5_DIAG_MATERIAL_EVENTS']='1'
    old=json.loads((RAW/(opt+'-result.json')).read_text())
    input_path=Path(old['runs'][0]['argv'][1])
    capsule=dest/'checkpoint.bin' if RAW.name=='time-refine18' else Path(old['runs'][0]['argv'][3])
    native=command([exe,input_path,'write',capsule,dest],dest)
    original=Path(old['folder'])
    if not candidate:
        assert native['stdout']==old['runs'][0]['stdout']
        for p in (original/'write').glob('*.bin'):assert (dest/p.name).read_bytes()==p.read_bytes()
    else:
        assert (dest/'checkpoint.bin').read_bytes()==(original/'checkpoint.bin').read_bytes()
    reader=None
    if candidate:
        read_dest=dest/'read';read_dest.mkdir()
        reader=command([exe,RAW/(opt+'-input.txt'),'read',dest/'checkpoint.bin',read_dest],read_dest)
        assert reader['returncode']==native['returncode']!=0
        assert (dest/'refusal-owner.bin').read_bytes()==(read_dest/'refusal-owner.bin').read_bytes()
        for root in (dest,read_dest):
            for before in root.glob('step*-before.bin'):
                assert before.read_bytes()==before.with_name(before.name.replace('-before','-after')).read_bytes()
    result=dict(replacements=compiled,link=link,native=native,reused_objects=b['objects'],
        executable=str(exe),executable_sha256=sha(exe),input_sha256=sha(input_path),
        folder=str(dest),reader=reader,public_modules_exact=True,diagnostics_only=not candidate,full_macro_goal_achieved=False)
    (dest/(kind+'.json')).write_text(json.dumps(result,indent=2)+'\n')
    (RAW/(opt+'-'+kind+'.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(opt,'ADJACENT_CANDIDATE_RESULT' if candidate else 'READ_ONLY_PRIVATE_DIAGNOSTIC_EXACT',native['returncode'])
    print('\n'.join(l for l in native['stderr'].splitlines() if l.startswith((' REFINE',' ARRIVAL_PREFLIGHT'))))


if __name__=='__main__':run(sys.argv[1],len(sys.argv)>2 and sys.argv[2]=='candidate')
