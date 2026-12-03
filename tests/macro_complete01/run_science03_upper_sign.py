"""Only one private locator body, exact ABI; original native trajectory and reader."""
import json,sys,os
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
from science03_upper_sign_patch import patch
RAW=PREVIOUS.parent/'past-darcy-coupled19'
def run(opt,diagnostic=False,adjacent_receipt=False,capture=False,invalid=None):
    b=json.loads((RAW/(opt+'-build.json')).read_text())
    kind=('adjacent-receipt-diagnostic' if diagnostic else 'adjacent-receipt') if adjacent_receipt else ('upper-sign-diagnostic' if diagnostic else 'upper-sign')
    if capture:kind+='-capture'
    if invalid:kind+='-invalid-'+invalid
    folder=Path(RES[opt]['path'])/('worker-science03-'+kind)
    folder.mkdir(exist_ok=True)
    for e in b['objects']:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
        for path,digest in e.get('modules',{}).items():assert sha(path)==digest
    relative='src/runtime/mod_macropore_arrival_location.f90'
    e=next(e for e in b['objects'] if e['source']==relative)
    source=folder/'mod_macropore_arrival_location.f90';text=patch((REPO/relative).read_text())
    if adjacent_receipt:
        from science03_adjacent_receipt_patch import patch as receipt_patch
        text=receipt_patch(text)
    if invalid:
        marker='    if(grown.and.final_source_evaluation%ready().and.last_receipt_day==hi.and.last_receipt_work==used)then'
        assert text.count(marker)==1
        fault='last_receipt_day=nearest(hi,1d0)' if invalid=='day' else 'last_receipt_work=used-1'
        text=text.replace(marker,'    if(final_source_evaluation%ready().and.last_receipt_day==hi.and.last_receipt_work==used)then\n      '+fault+"\n      write(0,*)'RECEIPT_ELIGIBILITY_INVALIDATED'\n    endif\n"+marker)
    if diagnostic:
        pairs=[('      used=used+s%work_used;report%work_used=used',"      write(0,*)'UPPER_SOURCE ',begin,day,used,s%work_used,s%valid,s%status,trim(s%stage)\n"),
          ('      res=dmass-dt*(lower_rate+s%rate)',"      write(0,*)'UPPER_RESIDUAL ',begin,day,dmass-dt*(lower_rate+s%rate),used\n"),
          ("    report%root_work=used;report%stage='prepare-terminal-left-closed-right'","    write(0,*)'UPPER_ROOT ',begin,used,lo,hi,rl,rh,it\n")]
        for marker,extra in pairs:
            assert marker in text;text=text.replace(marker,extra+marker)
    if capture:
        interface="""    interface
      subroutine capture_private_arrival_prefix(m,matrix)
        import::macropore_continuation_state_t,soil_water_physical_state_t
        type(macropore_continuation_state_t),intent(in)::m
        type(soil_water_physical_state_t),intent(in)::matrix
      end subroutine
    end interface
"""
        marker='    prepared=arrival_preparation_t();report=arrival_location_report_t();limit=20000;used=0;alive=.true.'
        assert text.count(marker)==1;text=text.replace(marker,interface+marker)
        marker='    if(.not.ok.or..not.associated(request%evaluation%constitutive))return'
        assert text.count(marker)==1;text=text.replace(marker,marker+'\n    call capture_private_arrival_prefix(accepted,request%base_state)')
    source.write_text(text)
    obj=folder/'upper.o';flags=[f for f in e['flags'] if not f.startswith('-J')]+['-J'+str(folder)]
    compile_result=command([COMPILER,*flags,'-c',source,'-o',obj],folder);assert compile_result['returncode']==0,compile_result
    for path,digest in e.get('modules',{}).items():assert sha(folder/Path(path).name)==digest
    extras=[];capture_build=None
    if capture:
        cs=REPO/'tests/macro_complete01/science03_capture_private_arrival.f90';co=folder/'capture.o'
        capture_flags=flags+['-I'+x for x in sorted({str(Path(mp).parent) for item in b['objects'] for mp in item.get('modules',{})})]
        cr=command([COMPILER,*capture_flags,'-c',cs,'-o',co],folder);assert cr['returncode']==0,cr
        extras=[co];capture_build=dict(source=str(cs),source_sha256=sha(cs),object=str(co),object_sha256=sha(co),compile=cr)
    exe=folder/'upper.exe';link=command([COMPILER,'-'+opt,*[obj if z is e else z['object'] for z in b['objects']],*extras,'-o',exe],folder)
    assert link['returncode']==0,link
    index=1
    while (RAW/f'{opt}-{kind}{index:03d}').exists():index+=1
    dest=RAW/f'{opt}-{kind}{index:03d}';dest.mkdir()
    old=json.loads((RAW/(opt+'-result.json')).read_text());inp=Path(old['runs'][0]['argv'][1])
    os.environ['SWAP5_DIAG_MATERIAL_EVENTS']='1'
    native=command([exe,inp,'write',dest/'checkpoint.bin',dest],dest)
    rd=dest/'read';rd.mkdir();reader=command([exe,inp,'read',dest/'checkpoint.bin',rd],rd)
    for p in dest.glob('*.bin'):
        if (rd/p.name).exists():assert p.read_bytes()==(rd/p.name).read_bytes(),p
    for root in (dest,rd):
        for p in root.glob('step*-before.bin'):assert p.read_bytes()==p.with_name(p.name.replace('-before','-after')).read_bytes()
    for i in range(1,4):assert (dest/f'step{i:03d}.bin').read_bytes()==(Path(old['folder'])/'write'/f'step{i:03d}.bin').read_bytes()
    r=dict(native=native,reader=reader,folder=str(dest),source=str(source),source_sha256=sha(source),object=str(obj),object_sha256=sha(obj),compile=compile_result,link=link,executable=str(exe),executable_sha256=sha(exe),public_module_exact=True,capture_build=capture_build,reused_objects=b['objects'],full_macro_goal_achieved=False)
    (dest/'result.json').write_text(json.dumps(r,indent=2)+'\n')
    (RAW/(opt+'-'+kind+'.json')).write_text(json.dumps(r,indent=2)+'\n')
    print(opt,kind,native['returncode'],reader['returncode']);print('\n'.join(l for l in native['stdout'].splitlines() if l.lstrip().startswith(('REFINE_ADMISSION','FMR_SOURCE'))));print('\n'.join(l for l in native['stderr'].splitlines() if l.lstrip().startswith(('FINAL_ADJACENT_RECEIPT','UPPER_ROOT'))))
if __name__=='__main__':run(sys.argv[1],'diagnostic' in sys.argv[2:],'receipt' in sys.argv[2:],'capture' in sys.argv[2:],next((a[8:] for a in sys.argv[2:] if a.startswith('invalid=')),None))
