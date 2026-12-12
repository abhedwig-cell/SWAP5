"""Small actual-object thermal adapter build, no legacy recompilation/periods."""
import argparse,hashlib,io,json,os,re,shutil,subprocess,time,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
DATA='d2ec304d472c2ff7ca1b18a2c4959e8af7fbc048'
RAW='integration/nomacro-energy09/RAW/ENERGY09_RAW_V1.zip'
SHA='23a926e066b7d73f50fbe20bf8c8067364ce85aefcaa61cabe56d4b6ac1e9f90'
BASE='fba8b98a8e087e61bacd9a4a8609f323e37b7367'
SOURCES=['src/transaction/mod_transaction_reference.f90','src/solver/mod_soil_water_solver_contract.f90',
 'src/solver/mod_process_hydraulic_view.f90','src/process/mod_soil_temperature_contract.f90',
 'src/process/mod_restricted_soil_temperature.f90','src/process/mod_linear_mixture_sensible_storage.f90',
 'src/solver/mod_reference_linear_solver.f90','src/process/mod_soil_energy08.f90',
 'app/soil_energy08/packet.f90','app/soil_energy08/original_temperature.f90']
H=lambda b:hashlib.sha256(b).hexdigest()
def build(output,opt,energy12=False):
    start=time.monotonic();output.mkdir(parents=True,exist_ok=True)
    data,raw_path,raw_sha=DATA,RAW,SHA
    provider_http=None
    if energy12:
        data='f8fbe82c8df0cee9f5de513f69e6e169a108428a';raw_path='integration/nomacro-energy12/RAW/ENERGY12_RAW_V1.zip'
        raw_sha='d79b88efdbed3910a9bd204058560704381d965b5a2fbebe4af52c943912b963'
    raw=subprocess.check_output(['git','cat-file','blob',data+':'+raw_path],cwd=ROOT);assert H(raw)==raw_sha
    z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
    if energy12:
        key=('Windows' if os.name=='nt' else 'Ubuntu')+'-'+opt
        selected={
          'Windows-O0':('16102807542','975d52d76860a8ebfc0badf0a51038bf37a365bcc7b0ec64c630c6801e39e217'),
          'Windows-O2':('16102058224','343a2daef7cfd74ed0d007fa29ec7c4328bd51c963112393c7ba0bc24b1f9e04'),
          'Ubuntu-O0':('16102039757','3c5b478efcd6a8149c371bc8f9162380a02ffc63f52fad4c0e42e894398c0ace'),
          'Ubuntu-O2':('16101537743','1620d9dcbb22f4bce616f062c545fb2504e7e7a3fa778e16c2e4b0eed0cd570a')}
        artifact,digest=selected[key];body=z.read('audit/'+artifact+'.zip');assert H(body)==digest
        z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
        prefix='qualification/provider/build/'
        provider_http=dict(id=artifact,sha256=digest,scientific_source='48b5c60036d3062efcebdbc170ac6afd0457bcb4')
        manifest={n:dict(bytes=z.getinfo(n).file_size,sha256=H(z.read(n))) for n in z.namelist() if n.startswith(prefix)}
        parent_build=json.loads(z.read('qualification/parent/BUILD.json'))
    else:
        manifest=json.loads(z.read('MANIFEST.json'))['files']
        prefix='local/'+opt+'/process/provider/build/'
        parent_build=json.loads(z.read('local/'+opt+'/process/parent/BUILD.json'))
    names=[n for n in z.namelist() if n.startswith(prefix) and n.endswith(('.mod','.o','.a'))]
    assert 200<len(names)<400 and sum(z.getinfo(n).file_size for n in names)<8*1024**2
    pins={}
    for name in names:
        b=z.read(name);pin=manifest[name];assert H(b)==pin['sha256'] and len(b)==pin['bytes']
        relative=name.removeprefix(prefix);path=output/'provider'/relative
        path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(b);pins[relative]=H(b)
    # Source evidence retained separately from compiler products, exact bytes.
    name=prefix+'swap-selected/temperature.f90';b=z.read(name);assert H(b)==manifest[name]['sha256']
    (output/'ORIGINAL_TEMPERATURE_COMPILED_SOURCE.f90').write_bytes(b)
    compiler=Path(shutil.which('gfortran'));assert H(compiler.read_bytes())==parent_build['identity']['compiler_sha256']
    assert parent_build['identity']['donor_flags'][0]=='-'+opt
    objects=sorted((output/'provider/swap-obj').glob('*.o'))
    symbols=subprocess.check_output(['nm','-A','--defined-only',*map(str,objects)])
    (output/'original-object-symbols.txt').write_bytes(symbols)
    main_objects={line.rsplit(':',1)[0] for line in symbols.decode().splitlines() if re.search(r'\s[Tt]\s+main$',line)}
    assert len(main_objects)==1,main_objects
    objects=[p for p in objects if str(p) not in main_objects]
    flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];commands=[]
    for source in SOURCES:
        cmd=[str(compiler),*flags,'-I',str(output),'-I',str(output/'provider/swap-obj'),
          '-I',str(output/'provider/ttutil-obj'),'-J',str(output),'-c',str(ROOT/source)]
        commands.append(cmd);r=subprocess.run(cmd,cwd=output,capture_output=True,timeout=45)
        (output/(Path(source).stem+'.stdout')).write_bytes(r.stdout)
        (output/(Path(source).stem+'.stderr')).write_bytes(r.stderr)
        assert r.returncode==0,(source,r.stderr.decode(errors='replace'))
    # Compare exact admitted adapter physics with a test-only C binding rename.
    old=subprocess.check_output(['git','cat-file','blob',BASE+':app/soil_energy08/original_temperature.f90'],cwd=ROOT)
    marker=b"bind(C,name='__wrap___mod_soiltemperature_MOD_soiltemperature')"
    assert old.count(marker)==1
    parent=old.replace(marker,b"bind(C,name='energy14_parent_entry')",1)
    (output/'parent-adapter.f90').write_bytes(parent)
    cmd=[str(compiler),*flags,'-I',str(output),'-I',str(output/'provider/swap-obj'),'-c','parent-adapter.f90']
    commands.append(cmd);r=subprocess.run(cmd,cwd=output,capture_output=True,timeout=45)
    (output/'parent-compile.stdout').write_bytes(r.stdout);(output/'parent-compile.stderr').write_bytes(r.stderr)
    assert r.returncode==0,r.stderr.decode(errors='replace')
    identity=dict(status='ACTUAL_ORIGINAL_OBJECTS_AND_CHANGED_ADAPTER_COMPILED_LINK_PENDING',
      actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),optimization=opt,
      recovered_data=data,recovered_RAW_sha256=raw_sha,recovered_original_HTTP=provider_http,recovered_objects_modules_libraries=pins,
      compiler_sha256=H(compiler.read_bytes()),compiler_version=subprocess.check_output([str(compiler),'--version']).decode().splitlines()[0],
      sources={s:H((ROOT/s).read_bytes()) for s in SOURCES},commands=commands,original_main_excluded=sorted(main_objects),
      original_temperature_object_sha256=pins['swap-obj/temperature.o'],original_temperature_compiled_source_sha256=H(b),
      parent_adapter_original_sha256=H(old),parent_adapter_binding_rename_sha256=H(parent),
      recompiled_legacy_units=0,repeated_thermal_or_historical_periods=0,compile_seconds=time.monotonic()-start)
    (output/'BUILD.json').write_text(json.dumps(identity,indent=2)+'\n')
    print(json.dumps({k:identity[k] for k in ('status','actual_source','compile_seconds','original_main_excluded')}))
    return identity,objects
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True)
    a=p.parse_args();build(a.output.resolve(),a.opt)
