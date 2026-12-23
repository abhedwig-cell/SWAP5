"""Read genuine per-host HTTP bytes; never run an old model or project its HEAD."""
import argparse,contextlib,hashlib,io,json,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy28.producer_reuse import verify as reuse_source
from tests.nomacro_energy28.read_application import read,native
from tests.nomacro_energy26.retained import native as old_provider
from app.soil_energy08.protocol import frames
H=lambda b:hashlib.sha256(b).hexdigest()
def blob(ref,path):return subprocess.check_output(['git','cat-file','blob',ref+':'+path],cwd=ROOT)
def checkpoint(path):
    with zipfile.ZipFile(path) as z:return {n:z.read(n) for n in ('result.end','macro.bin')}
def read_http(path,artifact,expected,producer,output):
    body=path.read_bytes();assert H(body)==expected
    output.mkdir(exist_ok=False);source_relation=reuse_source(producer)
    z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
    for member in z.infolist():
        p=pathlib.PurePosixPath(member.filename);assert not p.is_absolute() and '..' not in p.parts
        assert member.external_attr>>16&0o170000!=0o120000
    result=json.loads(z.read('RESULT.json'));build=json.loads(z.read('build/BUILD.json'));old=json.loads(z.read('recovered/REUSED.json'))
    assert result['status']=='BOUNDED_APPLICATION_ENERGY_NATIVE_AND_REAL_REFUSAL_CLEAN_RETRY_PASS'
    assert result['actual_scientific_source']==build['actual_source']==producer
    assert result['optimization']==build['optimization']==old['optimization']
    pin=result['compiler_sha256'];assert build['compiler_sha256']==old['compiler_sha256']==pin
    compiler_host={'863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6':'Windows',
      '3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e':'Ubuntu'}[pin]
    inherited,provenance=old_provider(result['optimization'],pin)
    assert old['provenance']==provenance and old['original_compiled_source']==provenance['original_compiled_source']
    # Read all actual retained inputs/module/object bytes instead of trusting an
    # assertion that the old compiler products could be regenerated.
    for name,p in old['files'].items():
        original=inherited.read(p['original_member']);assert len(original)==p['bytes'] and H(original)==p['sha256']
    for path,pin0 in {**build['sources'],**build['runtime_sources']}.items():
        source=blob(producer,path);assert pin0 in (H(source),H(source.replace(b'\n',b'\r\n'))),path
    for name,pin0 in build['generated'].items():assert H(z.read('build/'+name))==pin0
    assert H(z.read('build/energy28-donor'+('.exe' if compiler_host=='Windows' else '')))==build['donor_sha256']
    assert H(z.read('build/day_kernel'+('.exe' if compiler_host=='Windows' else '')))==build['kernel_sha256']
    objects=0
    for name,pin0 in build['objects'].items():
        if 'build/'+name in z.namelist():actual=z.read('build/'+name)
        else:actual=inherited.read('native/provider/build/swap-obj/'+name)
        assert H(actual)==pin0,name;objects+=1
    for name,p in build['reused_generated'].items():
        assert H(inherited.read('native/parent/'+name))==p['original_source_sha256']
        actual=z.read('build/'+name.removesuffix('.f90')+'.o')
        assert H(actual)==p['original_object_sha256'] and actual==inherited.read('native/parent/'+name.removesuffix('.f90')+'.o')
    # Only current input/result bytes are materialized inside the registered
    # read directory. Imported legacy providers stay once in retained Git.
    extracted={}
    for member in z.infolist():
        name=member.filename
        if member.is_dir() or not name.startswith(('scenario/','suite/')):continue
        target=output/name;target.parent.mkdir(parents=True,exist_ok=True);b=z.read(name);target.write_bytes(b);extracted[name]=H(b)
    for name,pin0 in extracted.items():assert H((output/name).read_bytes())==pin0
    forcing=output/'scenario/energy28.dat';suite=output/'suite'
    assert H(forcing.read_bytes())==json.loads(z.read('scenario/INPUT_ROLES.json'))['forcing_sha256']
    reports={}
    with contextlib.redirect_stdout(io.StringIO()):
        for label in ('full','cold','clean-retry'):reports[label]=read(suite/label,forcing,output/(label+'-INDEPENDENT.json'))
    for day in (2,3):assert checkpoint(suite/f'full/accepted-column-1-day-{day}.zip')==checkpoint(suite/f'cold/accepted-column-1-day-{day}.zip')
    first=suite/'full/accepted-column-1-day-1.zip';cut=native(first)['clock']
    full=list(frames(suite/'full/original/energy08-trace.txt'));cold=list(frames(suite/'cold/original/energy08-trace.txt'))
    assert [r for r in full if r[0]>=cut]==cold
    direct=checkpoint(first)['macro.bin'];owner=direct[direct.index(b'S5SE2801'):]
    failed=suite/'late-caloric-refusal/original'
    assert (failed/'energy28-accepted-before.bin').read_bytes()==(failed/'energy28-accepted-after.bin').read_bytes()==owner
    failed_frames=list(frames(failed/'energy08-trace.txt'));retry=list(frames(suite/'clean-retry/original/energy08-trace.txt'))
    assert failed_frames==retry and failed_frames
    assert checkpoint(suite/'clean-retry/accepted-column-1-day-2.zip')==checkpoint(suite/'full/accepted-column-1-day-2.zip')
    for label in ('late-caloric-refusal','wrong-heat','missing-heat'):
        d=suite/label;error=json.loads((d/'EXECUTION.json').read_bytes());assert error['status']=='ACTUAL_APPLICATION_FAILURE_NO_QUALIFICATION' and error['accepted_days']==0
        assert not list(d.glob('accepted-column-*.zip'))
        assert 'E28 late Snow caloric refusal after actual thermal work' in (d/'original/donor.stderr').read_text()
    pending=suite/'pending-native';assert not (pending/'original/macro.bin').exists() and not (pending/'original/energy08-trace.txt').exists()
    assert 'E28 native requires accepted closed day before opening writer' in (pending/'original/donor.stderr').read_text()
    for label,record in result['actual_native_decoder_controls'].items():
        folder=suite/('native-'+label);assert H((folder/'macro-origin.bin').read_bytes())==record['raw_native_sha256']
        assert record['expected_refusal'] in (folder/'donor.stderr').read_text() and 'HYBRID_READY' not in (folder/'donor.stdout').read_text()
        assert not (folder/'energy08-trace.txt').exists()
    assert result['whole_SWAP_energy_qualified'] is False and result['failed_worker_original_private_water_crop_bytes_restored'] is False
    result0=dict(status='INDEPENDENT_ORIGINAL_HTTP_APPLICATION_ENERGY_NATIVE_REFUSAL_AND_CLEAN_RETRY_PASS',
      original_HTTP_artifact=artifact,original_HTTP_sha256=expected,original_HTTP_bytes=len(body),actual_scientific_source=producer,
      original_compiled_provider_source=old['original_compiled_source'],compiler_host=compiler_host,optimization=result['optimization'],compiler_sha256=pin,
      actual_objects_read=objects,actual_imported_files_read=len(old['files']),actual_extracted_files_verified=len(extracted),source_reuse=source_relation,
      full_steps=reports['full']['thermal_steps'],cold_steps=reports['cold']['thermal_steps'],retry_steps=reports['clean-retry']['thermal_steps'],
      maximum_cell_J_cm2=reports['full']['maximum_cell_J_cm2'],maximum_full_period_J_cm2=reports['full']['maximum_full_period_J_cm2'],
      negative_controls=sorted(result['negative_controls']),native_decoder_controls=sorted(result['actual_native_decoder_controls']),
      whole_native_hot_cold_and_clean_retry_exact=True,owned_accepted_semantic_bytes_preserved_on_late_refusal=True,
      universal_original_private_water_crop_rollback_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',
      old_qualified_periods_repeated=0,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
    (output/'READ_HTTP_RESULT.json').write_text(json.dumps(result0,indent=2)+'\n');print(json.dumps(result0));return result0
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--path',type=pathlib.Path,required=True);p.add_argument('--artifact',type=int,required=True);p.add_argument('--sha256',required=True);p.add_argument('--producer',required=True);p.add_argument('--output',type=pathlib.Path,required=True)
    a=p.parse_args();read_http(a.path,a.artifact,a.sha256,a.producer,a.output)
