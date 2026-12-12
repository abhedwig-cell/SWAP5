"""Read-only source; isolated original/stack-reserve diagnostic copies, never a PASS replacement."""
import argparse,ctypes,hashlib,io,json,os,struct,subprocess,sys,time,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science71.git_bytes import H,git

def main(output):
    actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
    pin=json.loads((ROOT/'integration/nomacro-science71/FIRST_NATIVE_HTTP_CUSTODY.json').read_bytes())
    raw=git('show',pin['data']+':'+pin['path']);assert H(raw)==pin['sha256']
    outer=zipfile.ZipFile(io.BytesIO(raw));mf=json.loads(outer.read('MANIFEST.json'))
    row=next(x for x in mf['artifacts'] if x['artifact']['id']==16538677813)
    payload=outer.read('artifacts/16538677813.zip');assert H(payload)==row['artifact']['digest'][7:]
    z=zipfile.ZipFile(io.BytesIO(payload));build=json.loads(z.read('joint/BUILD.json'))
    assert build['status']=='FAILED_model_N4' and build['actual_source']=='d005c07054d30cfbd0e611b1441ca50769e965d4'
    original=z.read('joint/joint_surface71.exe');assert H(original)==build['executable_sha256']
    fixture=z.read('joint/ACTUAL_WATER_INPUT.txt')
    pe=struct.unpack_from('<I',original,0x3c)[0];assert original[pe:pe+4]==b'PE\x00\x00'
    optional=pe+24;assert struct.unpack_from('<H',original,optional)[0]==0x20b
    reserve_offset=optional+72;checksum_offset=optional+64
    old_reserve=struct.unpack_from('<Q',original,reserve_offset)[0];assert old_reserve==2*1024*1024
    changed=bytearray(original);struct.pack_into('<Q',changed,reserve_offset,16*1024*1024)
    # Use the platform checksum API; code, data, imports and all actual object
    # bytes stay unchanged. These copies are diagnostics, not release binaries.
    header_sum=ctypes.c_uint32();checksum=ctypes.c_uint32();buf=ctypes.create_string_buffer(bytes(changed))
    api=ctypes.windll.imagehlp.CheckSumMappedFile
    api.argtypes=[ctypes.c_void_p,ctypes.c_uint32,ctypes.POINTER(ctypes.c_uint32),ctypes.POINTER(ctypes.c_uint32)];api.restype=ctypes.c_void_p
    assert api(buf,len(changed),ctypes.byref(header_sum),ctypes.byref(checksum))
    struct.pack_into('<I',changed,checksum_offset,checksum.value)
    diffs=[i for i,(a,b) in enumerate(zip(original,changed)) if a!=b]
    allowed=set(range(reserve_offset,reserve_offset+8))|set(range(checksum_offset,checksum_offset+4));assert diffs and set(diffs)<=allowed
    output.mkdir(exist_ok=False)
    result=dict(status='RUNNING_BOUNDED_ORIGINAL_WINDOWS_O2_N4_DIAGNOSTIC',actual_diagnostic_source=actual,original_failed_actor=build['actual_source'],original_artifact=16538677813,original_raw_custody=pin,original_executable_sha256=H(original),original_stack_reserve_bytes=old_reserve,diagnostic_stack_reserve_bytes=16*1024*1024,exact_changed_byte_offsets=diffs,all_code_data_imports_and_compiled_object_bytes_unchanged=True,local_runtime_is_not_original_CI_runtime=True,diagnostic_only=True,original_CI_failure_still_failure=True,native_four_qualified=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0,events=[])
    def save():(output/'DIAGNOSTIC_RESULT71.json').write_text(json.dumps(result,indent=2)+'\n')
    save()
    for label,body in [('original',original),('stack16MiB',bytes(changed))]:
        folder=output/label;folder.mkdir();exe=folder/'joint_surface71.exe';exe.write_bytes(body);assert H(exe.read_bytes())==H(body)
        start=time.monotonic()
        try:
            r=subprocess.run([str(exe),'4'],input=fixture,cwd=folder,capture_output=True,timeout=60,env={**os.environ,'OMP_NUM_THREADS':'1','OMP_DYNAMIC':'false'})
            stdout=r.stdout;stderr=r.stderr;event=dict(label=label,returncode=r.returncode,seconds=time.monotonic()-start,executable_sha256=H(body),actual_processes=1,timeout=False)
        except subprocess.TimeoutExpired as e:
            stdout=e.stdout or b'';stderr=e.stderr or b'';event=dict(label=label,returncode=None,seconds=time.monotonic()-start,executable_sha256=H(body),actual_processes=1,timeout=True)
        (folder/'model.stdout').write_bytes(stdout);(folder/'model.stderr').write_bytes(stderr)
        event['completed_case_headers']=[x for x in stdout.decode(errors='replace').splitlines() if x.startswith('CASE ')]
        event['complete_marker']=stdout.decode(errors='replace').splitlines()[-1] if stdout else None
        result['events'].append(event);save()
    result['status']='LOCAL_ORIGINAL_AND_STACK_RESERVE_DIAGNOSTIC_OBSERVED_NOT_CI_QUALIFICATION'
    assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');save();print(json.dumps(result))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);main(p.parse_args().output.resolve())
