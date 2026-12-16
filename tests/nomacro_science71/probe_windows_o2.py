"""Targeted original-binary reproducibility probe, without an inferred corrective PASS."""
import argparse,ctypes,io,json,os,platform,shutil,struct,subprocess,sys,time,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science71.git_bytes import H,git,blobs

def runtime_modules(pid):
    result=dict(available=False,modules={})
    k=ctypes.windll.kernel32;ps=ctypes.windll.psapi
    k.OpenProcess.argtypes=[ctypes.c_uint32,ctypes.c_int,ctypes.c_uint32];k.OpenProcess.restype=ctypes.c_void_p
    k.CloseHandle.argtypes=[ctypes.c_void_p];handle=k.OpenProcess(0x410,False,pid)
    if not handle:return dict(available=False,reason='Own child query handle unavailable')
    try:
        a=(ctypes.c_void_p*1024)();needed=ctypes.c_uint32()
        ps.EnumProcessModulesEx.argtypes=[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_uint32,ctypes.POINTER(ctypes.c_uint32),ctypes.c_uint32]
        ps.GetModuleFileNameExW.argtypes=[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_wchar_p,ctypes.c_uint32]
        if not ps.EnumProcessModulesEx(handle,a,ctypes.sizeof(a),ctypes.byref(needed),3):return dict(available=False,reason='Own child module enumeration unavailable')
        assert needed.value<=ctypes.sizeof(a)
        for module in a[:needed.value//ctypes.sizeof(ctypes.c_void_p)]:
            name=ctypes.create_unicode_buffer(4096)
            if not ps.GetModuleFileNameExW(handle,module,name,len(name)):continue
            p=Path(name.value);base=p.name.lower()
            if any(x in base for x in ['libgfortran','libgcc','libquadmath','libwinpthread','libgomp','ucrtbase']):
                try:body=p.read_bytes();result['modules'][base]=dict(path=str(p),bytes=len(body),sha256=H(body))
                except OSError:result['modules'][base]=dict(path=str(p),body_read='UNAVAILABLE')
        result['available']=True;return result
    finally:k.CloseHandle(handle)

def main(output,preflight_only=False):
    actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
    selection=json.loads((Path(__file__).parent/'SELECT_WINDOWS_O2_PROBE_V1.json').read_bytes());assert selection['original_N4_process_repetitions']==3
    pin=json.loads((ROOT/'integration/nomacro-science71/FIRST_NATIVE_HTTP_CUSTODY.json').read_bytes())
    raw=git('show',pin['data']+':'+pin['path']);assert H(raw)==pin['sha256'];outer=zipfile.ZipFile(io.BytesIO(raw))
    mf=json.loads(outer.read('MANIFEST.json'));row=next(r for r in mf['artifacts'] if r['artifact']['id']==16538677813)
    payload=outer.read('artifacts/16538677813.zip');assert H(payload)==row['artifact']['digest'][7:]
    z=zipfile.ZipFile(io.BytesIO(payload));original_build=json.loads(z.read('joint/BUILD.json'))
    assert original_build['actual_source']=='d005c07054d30cfbd0e611b1441ca50769e965d4' and original_build['status']=='FAILED_model_N4'
    models=original_build['model_source_sha256'];current=blobs(actual,models)
    for path,body in current.items():assert H(body)==models[path],('Changed original compiled model',path)
    original=z.read('joint/joint_surface71.exe');assert H(original)==original_build['executable_sha256']
    fixture=z.read('joint/ACTUAL_WATER_INPUT.txt');failed_stdout=z.read('joint/model_N4.stdout')
    pe=struct.unpack_from('<I',original,0x3c)[0];assert struct.unpack_from('<Q',original,pe+24+72)[0]==2097152
    fc=Path(shutil.which('gfortran') or 'C:/msys64/ucrt64/bin/gfortran.exe').resolve();fc_sha=H(fc.read_bytes())
    output.mkdir(exist_ok=False)
    result=dict(status='ORIGINAL_WINDOWS_O2_N4_REPRODUCIBILITY_PROBE_PREFLIGHT',actual_execution_actor=actual,actual_compilation_actor=original_build['actual_source'],original_raw_custody=pin,original_artifact=16538677813,original_executable_sha256=H(original),original_fixture_sha256=H(fixture),all_original_compiled_model_source_bytes_exact=True,all_original_program_bytes_unchanged=True,original_stack_reserve_bytes=2097152,compiler=str(fc),compiler_sha256=fc_sha,original_compiler_sha256=original_build['compiler_sha256'],compiler_identity_matches=fc_sha==original_build['compiler_sha256'],original_first_attempt_DLL_hashes='UNKNOWN_NOT_RECORDED_BY_FIRST_ACTOR',host=dict(platform=sys.platform,machine=platform.machine()),compiler_executions=0,link_executions=0,events=[],original_CI_failure_still_failure=True,corrective_physical_qualification=False,native_four_qualified=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
    def save():(output/'PROBE_RESULT71.json').write_text(json.dumps(result,indent=2)+'\n')
    save()
    snapshot=dict(current)
    for path,body in blobs(actual,['tests/nomacro_science71/probe_windows_o2.py','tests/nomacro_science71/SELECT_WINDOWS_O2_PROBE_V1.json','.github/workflows/nomacro-science71-o2-probe.yml']).items():snapshot[path]=body
    for path,body in snapshot.items():
        p=output/'SOURCE_SNAPSHOT'/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(body)
    if preflight_only:
        print(json.dumps(dict(status='ORIGINAL_BINARY_PROBE_SOURCE_PREFLIGHT_ONLY',actual_execution_actor=actual,compiler_identity_matches=result['compiler_identity_matches'],compiler_executions=0,model_executions=0)));return
    assert sys.platform=='win32' and result['compiler_identity_matches'],'Original compiler identity required for selected native probe'
    successes=[]
    for attempt in range(1,4):
        folder=output/('attempt_'+str(attempt));folder.mkdir();exe=folder/'joint_surface71.exe';exe.write_bytes(original);assert H(exe.read_bytes())==H(original)
        start=time.monotonic();p=subprocess.Popen([str(exe),'4'],cwd=folder,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={**os.environ,'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'})
        p.stdin.write(fixture);p.stdin.flush();time.sleep(.2)
        modules=runtime_modules(p.pid) if p.poll() is None else dict(available=False,reason='Own process already terminal')
        p.stdin.close();p.stdin=None
        try:stdout,stderr=p.communicate(timeout=60);censored=False
        except subprocess.TimeoutExpired:p.kill();stdout,stderr=p.communicate();censored=True
        (folder/'model.stdout').write_bytes(stdout);(folder/'model.stderr').write_bytes(stderr)
        lines=stdout.decode(errors='replace').splitlines()
        event=dict(attempt=attempt,owned_child_pid=p.pid,returncode=p.returncode,censored_timeout=censored,seconds=time.monotonic()-start,source_program_sha256=H(original),fixture_sha256=H(fixture),actual_runtime_modules=modules,case_headers=[line for line in lines if line.startswith('CASE ')],complete_marker=lines[-1] if lines else None,original_failed_stdout_prefix_exact=stdout.startswith(failed_stdout),original_SIGSEGV_reproduced=b'Program received signal SIGSEGV' in stderr)
        if p.returncode==0 and not censored:
            assert event['complete_marker']=='COMPLETE 6 6 6 6' and len(event['case_headers'])==6
            successes.append([line for line in lines if line.startswith(('BEFORE ','ACCEPTED '))])
        result['events'].append(event);save()
    result['all_successful_repetitions_full_native_frames_exact']=all(v==successes[0] for v in successes) if successes else None
    result['original_SIGSEGV_reproduced']=any(e['original_SIGSEGV_reproduced'] for e in result['events'])
    result['status']='ORIGINAL_WINDOWS_O2_N4_REPRODUCIBILITY_OBSERVED_NO_AUTOMATIC_QUALIFICATION'
    assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');save()
    print(json.dumps({k:v for k,v in result.items() if k!='events'}))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();main(a.output.resolve(),a.preflight_only)
