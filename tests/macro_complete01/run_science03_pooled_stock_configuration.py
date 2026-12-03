"""Valid old FMR configuration must refuse an explicitly synthetic schema3 owner."""
import json,sys
from pathlib import Path
import run_science03_history_prefix_capture as template
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
ROOT=PREVIOUS.parent;RAW=ROOT/'pooled-stock-configuration';RAW.mkdir(exist_ok=True)

def program():
    text=template.program();text=text.replace('  integer::query_index,remaining','  type(macropore_continuation_state_t)::synthetic\n  integer::query_index,remaining')
    a=text.index('  horizon_end=1d0+2d0**(-15);unit_work=0');b=text.index('  call encode_macropore_material_words(after%macropore,native_words',a)
    body='''  call require(p%macropore%matches_material_state(after%macropore),'actual valid old FMR configuration match')
  synthetic=after%macropore;deallocate(synthetic%material_history);allocate(synthetic%material_history)
  associate(h=>synthetic%material_history)
    h%schema=3;h%num_domains=1;h%num_nodes=n
    h%physics_identity=ref%physics_identity;h%source_rule_identity=ref%source_rule_identity
    h%lineage_id=907003;h%revision=0;h%accepted_day=time
    h%contact_path_identity=1;h%contact_top_node=1;h%contact_bottom_domain=synthetic%icp_bottom_domain
    h%contact_height_cm=ref%height_cm
    h%activation_epoch=merge(1_int64,0_int64,after%water_content<ref%theta_s)
    h%common_reference=[0d0,0d0];h%activation_begin_day=[0d0,0d0]
    h%matrix_reference_volume_cm=after%macropore%material_history%matrix_reference_volume_cm
    allocate(h%patches(0),h%frames(n),h%closed_epochs(0))
    do i=1,n
      associate(f=>h%frames(i))
        f%node=i;f%frame_id=i;f%activation_epoch=h%activation_epoch(i)
        f%begin_day=0;f%end_day=time;f%theta_begin=after%water_content(i);f%theta_end=f%theta_begin
        f%capacity_begin_cm=synthetic%volume_domain_cp(:,i);f%capacity_end_cm=f%capacity_begin_cm
        f%water_begin_cm=synthetic%water_domain_cp(:,i);f%water_end_cm=f%water_begin_cm
        f%wet_lower_begin_cm=[0d0];f%wet_lower_end_cm=[0d0]
        f%wet_upper_begin_cm=f%water_begin_cm/f%capacity_begin_cm*ref%height_cm(i)
        f%wet_upper_end_cm=f%wet_upper_begin_cm
      end associate
    enddo
  end associate
  call require(synthetic%ready(),'ready synthetic identity-negative schema3 owner')
  call require(.not.p%macropore%matches_material_state(synthetic),'old valid FMR config refuses new contact semantics')
  unit_work=0
  write(*,*)'OLD_FMR_CONFIG_REFUSES_SYNTHETIC_SCHEMA3_SAME_PHYSICS_SOURCE_IDS_PASS'
'''
    return text[:a]+body+text[b:]

def run(opt):
    b=json.loads((ROOT/'pooled-stock-host'/f'{opt}-dependency-build.json').read_text());entries=b['objects']
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir();worker=Path(RES[opt]['path'])/f'worker-science03-pooled-stock-configuration-{number:03d}';worker.mkdir()
    for e in entries:assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
    src=worker/'configuration.f90';src.write_text(program());obj=worker/'configuration.o';exe=worker/'configuration.exe';rsp=worker/'link.rsp'
    flags=[f for f in entries[-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+b['worker'],'-J'+str(worker)]
    cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker)
    r=dict(build=b,folder=str(dest),source=str(src),source_sha256=sha(src),compile=cr)
    def persist():(dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
    persist();assert cr['returncode']==0,cr
    rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"' for x in [*flags,*[e['object'] for e in entries[:-1]],obj,'-o',exe])+'\n')
    lr=command([COMPILER,'@'+str(rsp)],worker);assert lr['returncode']==0,lr
    prior=json.loads((ROOT/'history-prefix-capture'/f'{opt}-result.json').read_text());owner=Path(prior['runs']['16']['input'])
    assert sha(owner)==prior['runs']['16']['input_sha256'];inp=ROOT/'incremental-integrated20'/(opt+'-input.txt')
    r.update(object=str(obj),object_sha256=sha(obj),link=lr,executable=str(exe),executable_sha256=sha(exe),input=str(owner),input_sha256=sha(owner),link_response=str(rsp),link_response_sha256=sha(rsp))
    r['trial']=command([exe,inp,'prefix',owner,dest],dest);persist();assert r['trial']['returncode']==0,r['trial']
    assert (dest/'roundtrip.bin').read_bytes()==owner.read_bytes()
    r.update(actual_old_FMR_native_roundtrip_exact=True,synthetic_schema3_is_identity_negative_only=True,no_old_history_conversion_performed=True,model_period_invocations=0,full_macro_goal_achieved=False)
    for p in (dest/'result.json',RAW/f'{opt}-result.json'):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,'VALID_OLD_CONFIG_SCHEMA3_REFUSAL_AND_OLD_NATIVE_ROUNDTRIP_PASS')

if __name__=='__main__':run(sys.argv[1])
