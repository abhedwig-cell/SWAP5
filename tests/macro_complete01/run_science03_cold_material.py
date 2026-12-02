"""Actual separate-process FMR file continuation in one declared soil context."""
import importlib.util
import json
import re
import shutil
import struct
import sys
import zlib
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_fmr_material import RAW as PREVIOUS
from run_science03_geometry import RES

RAW=PREVIOUS.parent/'cold-material-native';RAW.mkdir(exist_ok=True)
HERE=Path(__file__).parent
PROBE=HERE/'science03_cold_material_probe.f90'

BRANCH='''
  call get_command_argument(2,mode);call get_command_argument(3,capsule);call get_command_argument(4,output)
  read_parameter_id=p%parameter_set_id
  select case(trim(mode))
  case('write-phase-carrier')
    ! Prescribed saturation-boundary carrier, not a solved hydraulic event.
    physical=initial;physical%pressure_head=0;physical%water_content=.405d0
    do i=1,size(physical%macropore%material_history%frames)
      physical%macropore%material_history%frames(i)%theta_end=.405d0
    enddo
    call close_macropore_absorption_epochs(physical%macropore,p%macropore%owned_material%reference, &
      physical%pressure_head,physical%water_content,[.true.,.true.],closed_macro,epoch_report)
    call require(epoch_report%valid,'phase carrier closure')
    physical%macropore=closed_macro
    call fmr_new_b110_committed_state(cold_owner,5050303_int64,physical,1d0,ok)
    call require(ok,'initialized phase carrier')
    call write_fmr_macropore_material_restart(trim(capsule),column,template,p%parameter_set_id,p%macropore,cold_owner,status)
    call require(status==MACRO_FILE_OK,'schema2 phase carrier file')
    write(*,*)'COLD_PHASE_CARRIER_WRITE_PASS ',epoch_report%work_used
  case('read-phase-carrier')
    call read_fmr_macropore_material_restart(trim(capsule),column,template,p%parameter_set_id,p%macropore,cold_owner,status)
    call require(status==MACRO_FILE_OK,'schema2 phase carrier fresh read')
    call get_state(cold_owner,after)
    call require(all(after%macropore%material_history%activation_epoch==0),'inactive phase retained')
    call fmr_capture_checkpoint(cold_owner,checkpoint,ok);call require(ok,'inactive checkpoint')
    call backend%run_trial(column,template,p,cold_owner,forcing,config,1d0,1d0+dt,checkpoint,result,candidate,diagnostics)
    call require(.not.result%completed.and..not.candidate%ready(),'active-only operator refuses inactive phase')
    call get_state(cold_owner,physical);call same(after,physical,'inactive refusal leaves owner exact')
    call write_fmr_macropore_material_restart(trim(output)//'/phase-restored.bin',column,template,p%parameter_set_id, &
      p%macropore,cold_owner,status)
    call require(status==MACRO_FILE_OK,'inactive refusal/restoration output')
    write(*,*)'COLD_PHASE_CARRIER_READ_PASS'
  case('write')
    call trial_commit(backend,committed,1d0)
    call write_fmr_macropore_material_restart(trim(capsule),column,template,p%parameter_set_id,p%macropore,committed,status)
    call require(status==MACRO_FILE_OK,'cold file write')
    call trial_commit(backend,committed,1d0+dt)
    call write_fmr_macropore_material_restart(trim(output)//'/direct.bin',column,template,p%parameter_set_id, &
      p%macropore,committed,status)
    call require(status==MACRO_FILE_OK,'direct continuation file')
    write(*,*)'COLD_WRITE_PASS'
  case('read')
    call read_fmr_macropore_material_restart(trim(capsule),column,template,p%parameter_set_id,p%macropore,cold_owner,status)
    call require(status==MACRO_FILE_OK,'cold file read into fresh owner')
    call trial_commit(backend,cold_owner,1d0+dt)
    call write_fmr_macropore_material_restart(trim(output)//'/restarted.bin',column,template,p%parameter_set_id, &
      p%macropore,cold_owner,status)
    call require(status==MACRO_FILE_OK,'cold continued file')
    write(*,*)'COLD_READ_PASS'
  case('existing-target')
    call read_fmr_macropore_material_restart(trim(capsule),column,template,p%parameter_set_id,p%macropore,committed,status)
    call require(status==MACRO_FILE_INVALID,'existing owner refused')
    call get_state(committed,physical);call same(initial,physical,'existing owner remains exact')
    write(*,*)'COLD_REFUSAL_PASS ',status
  case('existing-file')
    call write_fmr_macropore_material_restart(trim(capsule),column,template,p%parameter_set_id,p%macropore,committed,status)
    call require(status==MACRO_FILE_IO,'existing file refused')
    write(*,*)'COLD_REFUSAL_PASS ',status
  case('unsupported-store')
    physical=initial;allocate(physical%micro_drought_factor_carry);physical%micro_drought_factor_carry=.75d0
    call fmr_new_b110_committed_state(cold_owner,5050303_int64,physical,1d0,ok)
    call require(ok,'unsupported physical fixture owner')
    call write_fmr_macropore_material_restart(trim(capsule),column,template,p%parameter_set_id,p%macropore,cold_owner,status)
    call require(status==MACRO_FILE_INVALID,'unsupported store not silently discarded')
    write(*,*)'COLD_REFUSAL_PASS ',status
  case default
    select case(trim(mode))
    case('wrong-parameter');read_parameter_id=read_parameter_id+1
    case('wrong-physics');p%macropore%owned_material%reference%physics_identity=1005
    case('wrong-rule');p%macropore%owned_material%reference%source_rule_identity=2000
    case('wrong-forcing');column%forcing_handle=column%forcing_handle+1
    case('wrong-template');template%physics_topology_id=template%physics_topology_id+1
    case('reject')
    case default
      error stop 'unknown cold probe mode'
    end select
    call read_fmr_macropore_material_restart(trim(capsule),column,template,read_parameter_id,p%macropore,cold_owner,status)
    call require(status/=MACRO_FILE_OK.and..not.cold_owner%ready(),'invalid capsule publishes no owner')
    write(*,*)'COLD_REFUSAL_PASS ',status
  end select
'''

def generated_probe():
    text=(HERE/'science03_fmr_material_probe.f90').read_text()
    text=text.replace('program science03_fmr_material_probe','program science03_cold_material_probe')
    text=text.replace('  use mod_macropore_history_reference','  use mod_fmr_macropore_material_restart_file\n  use mod_macropore_history_reference',1)
    text=text.replace('  use mod_macropore_history_reference','  use mod_macropore_absorption_epoch\n  use mod_macropore_history_reference',1)
    text=text.replace('  character(2048)::path','  character(2048)::path,mode,capsule,output\n  type(kernel_committed_state_t)::cold_owner\n  type(macropore_continuation_state_t)::closed_macro\n  type(absorption_epoch_report_t)::epoch_report\n  integer(int64)::read_parameter_id',1)
    start=text.index('  p%macropore%owned_material%reference%physics_identity=1005\n')
    end=text.index('\ncontains\n',start)
    return text[:start]+BRANCH+text[end:]

def build(opt,folder_name='worker-science03-cold-material'):
    assert PROBE.read_text()==generated_probe(),'Regenerate the explicitly tracked fixture when the base fixture changes'
    spec=importlib.util.spec_from_file_location('cold_dependencies',REPO/'tests/support/augment_bartholomeus_backend_sources.py')
    dep=importlib.util.module_from_spec(spec);spec.loader.exec_module(dep)
    dep.USE_RE=re.compile(dep.USE_RE.pattern.replace(r'use\s*',r'use\b\s*'),dep.USE_RE.flags)
    stub=HERE/'science03_fmr_material_stubs.f90'
    ordered,_=dep.strict_closure(REPO,[PROBE.relative_to(REPO).as_posix()],
        [stub.relative_to(REPO).as_posix(),PROBE.relative_to(REPO).as_posix()])
    sources=list(ordered[:-1])+[REPO/'src/legacy/b1_10_port/headcalc.f90',PROBE]
    old=json.loads((PREVIOUS/(opt+'-dependency-build.json')).read_text());assert old['complete']
    cache={e['source']:e for e in old['objects']}
    # Validate the ENTIRE old source/ABI closure before reusing any object,
    # independently of the ordering of newly added adapter modules.
    for label,e in cache.items():
        assert sha(REPO/label)==e['source_sha256'],label
        assert sha(COMPILER)==e['compiler_sha256']
        assert sha(e['object'])==e['object_sha256']
        for path,digest in e['modules'].items():assert sha(path)==digest
    folder=Path(RES[opt]['path'])/folder_name;folder.mkdir(exist_ok=True)
    flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-I'+str(folder),'-J'+str(folder)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    records=[]
    for src in sources:
        label=src.relative_to(REPO).as_posix();entry=cache.get(label)
        if entry:
            for path,digest in entry['modules'].items():shutil.copyfile(path,folder/Path(path).name)
            records.append(dict(entry,reused_from_qualified_FMR_cache=True))
        else:
            obj=folder/(src.stem+'.o');digest=sha(src)
            recipe=command([COMPILER,*flags,'-c',src,'-o',obj],folder)
            if recipe['returncode']:
                (RAW/(opt+'-build-failure.json')).write_text(json.dumps(recipe,indent=2)+'\n')
                raise RuntimeError(recipe['stderr'])
            assert sha(src)==digest
            names=dep.MODULE_RE.findall(src.read_text())
            records.append(dict(source=label,source_sha256=digest,compiler_sha256=sha(COMPILER),flags=flags,
                object=str(obj),object_sha256=sha(obj),recipe=recipe,
                modules={str(folder/(name.lower()+'.mod')):sha(folder/(name.lower()+'.mod')) for name in names}))
    exe=folder/'cold.exe';link=command([COMPILER,'-'+opt,*[e['object'] for e in records],'-o',exe],folder)
    result=dict(objects=records,link=link,executable=str(exe),executable_sha256=sha(exe) if link['returncode']==0 else None,
        verified_FMR_dependency_sources=len(cache),
        provenance='All recorded FMR object/module/source bytes and toolchain verified before reuse. Only new adapters and tracked test fixture compiled. No stale public-type ABI imported.')
    (RAW/(opt+'-build.json')).write_text(json.dumps(result,indent=2)+'\n')
    assert link['returncode']==0,link
    print(opt,'COLD_BUILD_PASS',sum(not e.get('reused_from_qualified_FMR_cache',False) for e in records),flush=True)

def route(opt):
    b=json.loads((RAW/(opt+'-build.json')).read_text());exe=b['executable'];assert sha(exe)==b['executable_sha256']
    for e in b['objects']:
        assert sha(REPO/e['source'])==e['source_sha256'];assert sha(e['object'])==e['object_sha256']
    input_path=PREVIOUS/(opt+'-fmr-input.txt')
    old=json.loads((PREVIOUS/(opt+'-fmr-result.json')).read_text());assert sha(input_path)==old['input_sha256']
    index=1
    while (RAW/f'{opt}-run-{index:03d}').exists():index+=1
    folder=RAW/f'{opt}-run-{index:03d}';folder.mkdir()
    capsule=folder/'checkpoint.bin';records=[]
    def call(mode,path,expected):
        native=command([exe,input_path,mode,path,folder],folder)
        records.append(dict(mode=mode,path=str(path),native=native))
        (RAW/(opt+'-route-progress.json')).write_text(json.dumps(dict(folder=str(folder),records=records),indent=2)+'\n')
        assert native['returncode']==0 and expected in native['stdout'],native
        return native
    call('write',capsule,'COLD_WRITE_PASS')
    # This is a new process invocation, with a new backend/worker and a new
    # uninitialized committed owner. The writer process has already exited.
    call('read',capsule,'COLD_READ_PASS')
    expected=folder/'direct.bin';restarted=folder/'restarted.bin'
    assert expected.read_bytes()==restarted.read_bytes(),'Cold owner/provenance/history/continuation bytes differ'
    original=capsule.read_bytes();digest=sha(capsule)
    for mode in ('wrong-parameter','wrong-physics','wrong-rule','wrong-forcing','wrong-template','existing-target','existing-file'):
        call(mode,capsule,'COLD_REFUSAL_PASS');assert sha(capsule)==digest
    unsupported=folder/'unsupported.bin';call('unsupported-store',unsupported,'COLD_REFUSAL_PASS')
    assert not unsupported.exists(),'Unsupported store touched output path'
    corrupt={}
    for label,offset in [('header-bitflip',16),('physical-bitflip',220),('checksum-bitflip',len(original)-1)]:
        data=bytearray(original);data[offset]^=1;corrupt[label]=bytes(data)
    for at in (0,8,207,len(original)//2,len(original)-1):corrupt['truncated-'+str(at)]=original[:at]
    corrupt['trailing-byte']=original+b'\0'
    words=list(struct.unpack('<'+'q'*((len(original)-4)//8),original[:-4]))
    def changed(label,slot,value):
        w=words.copy();w[slot]=value;data=struct.pack('<'+'q'*len(w),*w)
        corrupt[label]=data+struct.pack('<I',zlib.crc32(data))
    for label,slot,value in [('bad-magic',0,0),('bad-version',1,2),('oversized-node-count',13,2**63-1),
        ('oversized-material-count',14,2**63-1),('unbound-time',12,0),('signalling-NaN-time',11,0x7ff0000000000001),
        ('infinite-pressure',26,0x7ff0000000000000),('invalid-revision',10,-1)]:changed(label,slot,value)
    material_start=26+2*words[13];nd=words[material_start+2];n=words[material_start+3]
    history_start=material_start+7+nd+5*nd*n+n
    changed('wrong-inner-physics',history_start+1,words[history_start+1]+1)
    changed('wrong-inner-rule',history_start+2,words[history_start+2]+1)
    for label,data in corrupt.items():
        path=folder/(label+'.bin');path.write_bytes(data);call('reject',path,'COLD_REFUSAL_PASS')
    result=dict(status='SEPARATE_OS_PROCESS_FMR_MATERIAL_COLD_CONTINUATION_EXACT_AND_BOUNDED_FILE_REFUSAL_PASSED',
        optimization=opt,folder=str(folder),executable=exe,executable_sha256=sha(exe),input_sha256=sha(input_path),
        checkpoint_sha256=digest,direct_sha256=sha(expected),cold_sha256=sha(restarted),
        checkpoint_bytes=len(original),records=records,corruption_controls=len(corrupt),
        independent_crc32_verified=zlib.crc32(original[:-4])==struct.unpack('<I',original[-4:])[0],
        maximum_native_route_seconds=max(r['native']['seconds'] for r in records),original_periods_launched=0,
        scope='One original-soil two-cell active-unsaturated fixed pooled-domain context; FMR file continuation, not all optional stores or complete macro migration.',
        original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    assert result['independent_crc32_verified'] and result['maximum_native_route_seconds']<20
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('status','optimization','checkpoint_bytes','corruption_controls','maximum_native_route_seconds')}),flush=True)

def phase_carrier(opt):
    b=json.loads((RAW/(opt+'-build.json')).read_text());exe=b['executable'];assert sha(exe)==b['executable_sha256']
    index=1
    while (RAW/f'{opt}-phase-{index:03d}').exists():index+=1
    folder=RAW/f'{opt}-phase-{index:03d}';folder.mkdir();capsule=folder/'phase.bin'
    runs=[]
    for mode in ('write-phase-carrier','read-phase-carrier'):
        r=command([exe,PREVIOUS/(opt+'-fmr-input.txt'),mode,capsule,folder],folder)
        runs.append(r);assert r['returncode']==0 and 'COLD_PHASE_CARRIER_' in r['stdout'],r
    assert capsule.read_bytes()==(folder/'phase-restored.bin').read_bytes()
    result=dict(status='SCHEMA2_INACTIVE_CARRIER_COLD_TRANSPORT_AND_ACTIVE_OPERATOR_REFUSAL_PASSED',
        executable_sha256=sha(exe),folder=str(folder),runs=runs,capsule_sha256=sha(capsule),
        restored_sha256=sha(folder/'phase-restored.bin'),
        scope='Prescribed theta_s/head0 boundary and exact history-only closure. No hydraulic saturation-event root or saturated continuation is claimed.')
    (RAW/(opt+'-phase-carrier.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(result['status'],flush=True)

if __name__=='__main__':
    if sys.argv[1]=='generate':PROBE.write_text(generated_probe())
    elif len(sys.argv)>2 and sys.argv[2]=='route':route(sys.argv[1])
    elif len(sys.argv)>2 and sys.argv[2]=='phase':phase_carrier(sys.argv[1])
    else:build(sys.argv[1])
