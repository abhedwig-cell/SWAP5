"""Private same-proposal SAT FD reuse; audit pays for both original and reuse."""
import json,shutil,os,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'sat-fd-private';RAW.mkdir(exist_ok=True)

def provider_source():
    text=(REPO/'src/runtime/mod_macropore_pooled_material_provider.f90').read_text()
    text=text.replace('only:macropore_standard_storage_view_t','only:macropore_standard_storage_view_t,derive_actual_macropore_contact_view')
    a=text.index('  subroutine pooled_coupling(');z=text.index('  end subroutine',a)
    head,body,tail=text[:a],text[a:z],text[z:]
    body=body.replace('    class(pooled_material_provider_t),intent(in)::self',
        '    use mod_b110_root_sink_provider,only:b110_root_sink_provider_t\n    use mod_rfm_matrix_source_provider,only:rfm_matrix_source_provider_t\n    class(pooled_material_provider_t),intent(in)::self',1)
    body=body.replace('    logical::ok','    logical::ok,reused,audit_reuse\n    character(32)::reuse_mode\n    real(real64)::fast_flux(2),fast_error(2),fast_external\n    integer::work_before')
    body=body.replace('    integer::work_before','    integer::work_before\n    type(pooled_material_provider_t)::probe\n    type(b110_root_sink_provider_t),target::wrong_root\n    type(rfm_matrix_source_provider_t),target::wrong_source\n    real(real64)::probe_h(2),probe_theta(2),probe_k(2)')
    marker='    active=.false.;available=.false.;dexchange_dhead=0'
    body=body.replace(marker,marker+"\n    call get_environment_variable('SWAP5_SAT_FD_MODE',reuse_mode)\n    audit_reuse=trim(reuse_mode)=='audit'")
    marker='      call evaluate_candidate(self,h,theta,candidate,flux,errors,external,ok)'
    assert body.count(marker)==1
    body=body.replace(marker,"""      work_before=self%work%work_used
      if(index(trim(reuse_mode),'negative-')==1.and.j==2)then
        probe=self;probe_h=h;probe_theta=theta;probe_k=k
        select case(trim(reuse_mode))
        case('negative-upper');probe_h(1)=nearest(probe_h(1),1d0)
        case('negative-theta');probe_theta(1)=nearest(probe_theta(1),1d0)
        case('negative-k');probe_k(1)=nearest(probe_k(1),1d0)
        case('negative-boundary');probe%request%boundary%bottom_mode=3
        case('negative-root');probe%request%evaluation%root_sink=>wrong_root
        case('negative-source');probe%request%evaluation%source_sink=>wrong_source
        case('negative-phase');probe%saturated_nodes(2)=.false.
        case('negative-geometry');probe%geometry%volume_domain_cp(1,1)=nearest(probe%geometry%volume_domain_cp(1,1),1d0)
        case('negative-config');probe%config%physics_identity=probe%config%physics_identity+1
        case('negative-history');probe%accepted%material_history%revision=probe%accepted%material_history%revision+1
        end select
        call try_lower_sat_fd_reuse(probe,j,probe_h,probe_theta,probe_k,flux,errors,external,reused)
        write(0,*)'SAT_FD_NEGATIVE_GUARD ',trim(reuse_mode),reused,self%work%work_used-work_before
        if(reused)then
          call fail(self,3,'sat-fd-negative-guard');return
        endif
      else
        if(trim(reuse_mode)=='original')then
          reused=.false.
        else
          call try_lower_sat_fd_reuse(self,j,h,theta,k,flux,errors,external,reused)
        endif
      endif
      if(self%evaluation_failed())return
      ok=reused
      if(reused)then
        write(0,*)'SAT_FD_REUSE ',self%work%jacobian_calls,j,self%work%work_used-work_before,flux,errors,external
        if(audit_reuse)then
          fast_flux=flux;fast_error=errors;fast_external=external
          call evaluate_candidate(self,h,theta,candidate,flux,errors,external,ok)
          if(.not.ok)return
          write(0,*)'SAT_FD_ORIGINAL_AUDIT ',all(fast_flux==flux),all(fast_error==errors), &
            fast_external==external,candidate%same_values(self%work%candidate)
          if(any(fast_flux/=flux).or.any(fast_error/=errors).or.fast_external/=external.or. &
             .not.candidate%same_values(self%work%candidate))then
            call fail(self,3,'sat-fd-private-audit');return
          endif
        endif
      else
        call evaluate_candidate(self,h,theta,candidate,flux,errors,external,ok)
      endif""")
    text=head+body+tail
    marker='    result%work_used=workspace%work_used;result%rate_calls=workspace%rate_calls'
    assert text.count(marker)==1
    text=text.replace(marker,"    write(0,*)'SAT_FD_PROPOSAL ',request%step_duration,workspace%work_used, &\n      workspace%rate_calls,workspace%source_evaluations,workspace%jacobian_calls,workspace%failed\n"+marker)
    helper=(REPO/'tests/macro_complete01/science03_sat_fd_reuse_private.inc').read_text()
    text=text.replace('end module mod_macropore_pooled_material_provider',helper+'\nend module mod_macropore_pooled_material_provider')
    return text

def run(opt,modes=None,prepare=None):
    b=json.loads((PREVIOUS.parent/'two-sided-fmr20'/(opt+'-dependency-build.json')).read_text());entries=b['objects']
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir()
    worker=Path(RES[opt]['path'])/f'worker-science03-{RAW.name}-{number:03d}';worker.mkdir()
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and sha(COMPILER)==e['compiler_sha256']
        for path,digest in e['modules'].items():assert sha(path)==digest;shutil.copyfile(path,worker/Path(path).name)
    label='src/runtime/mod_macropore_pooled_material_provider.f90';e=next(e for e in entries if e['source']==label)
    support=prepare(worker,entries) if prepare else []
    src=worker/Path(label).name;src.write_text(provider_source());obj=worker/(src.stem+'.o')
    flags=[f for f in e['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-J'+str(worker)]
    cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker)
    assert cr['returncode']==0,cr
    for path,digest in e['modules'].items():assert sha(worker/Path(path).name)==digest,'private source changed public ABI'
    replacement=dict(source=str(src),source_sha256=sha(src),object=str(obj),object_sha256=sha(obj),compile=cr)
    replacements={label:obj};replacement_records=[replacement]
    # Actual complete physical work, including original preflight and vertical guards.
    runtime='src/runtime/mod_macropore_single_column_runtime.f90';re=next(q for q in entries if q['source']==runtime)
    rs=worker/Path(runtime).name;rt=(REPO/runtime).read_text()
    marker='    result%material_work_used=pre_work+preflight_work+step%work_used'
    assert rt.count(marker)==1
    rt=rt.replace(marker,marker+"\n    write(0,*)'SAT_FD_RUNTIME_WORK ',accepted%material_history%accepted_day,dt,pre_work,preflight_work,step%work_used,step%valid")
    rs.write_text(rt);ro=worker/(rs.stem+'.o');rc=command([COMPILER,*flags,'-c',rs,'-o',ro],worker);assert rc['returncode']==0,rc
    for path,digest in re['modules'].items():assert sha(worker/Path(path).name)==digest,'private runtime changed public ABI'
    replacements[runtime]=ro;replacement_records.append(dict(source=str(rs),source_sha256=sha(rs),object=str(ro),object_sha256=sha(ro),compile=rc))
    src=REPO/'tests/macro_complete01/science03_sat_fd_private.f90';driver_obj=worker/'probe.o'
    cr=command([COMPILER,*flags,'-c',src,'-o',driver_obj],worker);assert cr['returncode']==0,cr
    exe=worker/'private.exe';rsp=worker/'link.rsp'
    arguments=[*flags,*[replacements.get(q['source'],q['object']) for q in entries[:-1]],*[s['object'] for s in support],driver_obj,'-o',exe]
    rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in arguments)+'\n')
    link=command([COMPILER,'@'+str(rsp)],worker);assert link['returncode']==0,link
    r=dict(build=b,replacements=replacement_records,support_objects=support,source=str(src),source_sha256=sha(src),object=str(driver_obj),object_sha256=sha(driver_obj),compile=cr,
        link=link,link_response=str(rsp),link_response_sha256=sha(rsp),executable=str(exe),executable_sha256=sha(exe),folder=str(dest),public_module_bytes_exact=True)
    (dest/'build.json').write_text(json.dumps(r,indent=2)+'\n')
    old=PREVIOUS.parent/'two-sided-refine64'/f'{opt}-native001/64-policy2/write';native=old/'step011.bin'
    inp=PREVIOUS.parent/'incremental-integrated20'/(opt+'-input.txt');os.environ['SWAP5_DIAG_MATERIAL_EVENTS']='1';r['runs']={}
    for mode in (modes if modes is not None else ('audit','candidate',*[f'negative-{k}' for k in ('upper','theta','k','boundary','root','source','phase','geometry','config','history')])):
        out=dest/mode;out.mkdir();os.environ['SWAP5_SAT_FD_MODE']=mode
        trial=command([exe,inp,'audit' if mode.startswith('negative-') else mode,native,out],out);r['runs'][mode]=trial
        (dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
        assert trial['returncode']==0,dict(mode=mode,returncode=trial['returncode'],stdout_tail=trial['stdout'][-2000:],stderr_tail=trial['stderr'][-1500:])
        assert (out/'step012-before.bin').read_bytes()==(out/'step012-after.bin').read_bytes()==native.read_bytes()
        if mode!='candidate':assert (out/'refusal-owner.bin').read_bytes()==native.read_bytes()
    r['input_sha256']=sha(inp);r['native_owner_sha256']=sha(native)
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    for mode,trial in r['runs'].items():print(opt,mode, '\n'.join(l for l in trial['stderr'].splitlines() if l.lstrip().startswith(('SAT_FD_ORIGINAL','SAT_FD_PROPOSAL'))),flush=True)

if __name__=='__main__':run(sys.argv[1])
