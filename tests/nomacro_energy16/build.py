"""Compiler-compatible actual original objects; no legacy period replay."""
import hashlib,io,json,os,shutil,subprocess,time,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='998d4593656ab21aa3c01c763932edd6bb30c40d'
H=lambda b:hashlib.sha256(b).hexdigest()
SOURCES=['src/transaction/mod_transaction_reference.f90','src/solver/mod_soil_water_solver_contract.f90',
 'src/solver/mod_process_hydraulic_view.f90','src/process/mod_soil_temperature_contract.f90',
 'src/process/mod_restricted_soil_temperature.f90','src/process/mod_linear_mixture_sensible_storage.f90',
 'src/solver/mod_reference_linear_solver.f90','src/process/mod_soil_energy08.f90','src/process/mod_bare_surface_energy15.f90',
 'src/process/mod_pmdirect_swetr0_process.f90','src/process/mod_reference_et_demand_process.f90',
 'app/soil_energy08/packet.f90','app/soil_energy08/original_surface16.f90','app/soil_energy08/original_temperature.f90']
def provider_archive(opt,energy12=False):
    data='d2ec304d472c2ff7ca1b18a2c4959e8af7fbc048';path='integration/nomacro-energy09/RAW/ENERGY09_RAW_V1.zip'
    digest='23a926e066b7d73f50fbe20bf8c8067364ce85aefcaa61cabe56d4b6ac1e9f90'
    if energy12:
        data='f8fbe82c8df0cee9f5de513f69e6e169a108428a';path='integration/nomacro-energy12/RAW/ENERGY12_RAW_V1.zip'
        digest='d79b88efdbed3910a9bd204058560704381d965b5a2fbebe4af52c943912b963'
    body=subprocess.check_output(['git','cat-file','blob',data+':'+path],cwd=ROOT)
    assert H(body)==digest
    z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
    metadata=dict(data=data,raw_path=path,raw_sha256=digest,original_HTTP=None)
    if not energy12:
        manifest=json.loads(z.read('MANIFEST.json'))['files'];prefix='local/'+opt+'/process/provider/'
        parent=json.loads(z.read('local/'+opt+'/process/parent/BUILD.json'))
    else:
        ids={
         'Windows-O0':('16102807542','975d52d76860a8ebfc0badf0a51038bf37a365bcc7b0ec64c630c6801e39e217'),
         'Windows-O2':('16102058224','343a2daef7cfd74ed0d007fa29ec7c4328bd51c963112393c7ba0bc24b1f9e04'),
         'Ubuntu-O0':('16102039757','3c5b478efcd6a8149c371bc8f9162380a02ffc63f52fad4c0e42e894398c0ace'),
         'Ubuntu-O2':('16101537743','1620d9dcbb22f4bce616f062c545fb2504e7e7a3fa778e16c2e4b0eed0cd570a')}
        artifact,digest=ids[('Windows' if os.name=='nt' else 'Ubuntu')+'-'+opt]
        b=z.read('audit/'+artifact+'.zip');assert H(b)==digest
        z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None;prefix='qualification/provider/'
        manifest={n:dict(bytes=z.getinfo(n).file_size,sha256=H(z.read(n))) for n in z.namelist() if n.startswith(prefix)}
        parent=json.loads(z.read('qualification/parent/BUILD.json'))
        metadata['original_HTTP']=dict(id=artifact,sha256=digest,source='48b5c60036d3062efcebdbc170ac6afd0457bcb4')
    return z,manifest,prefix,parent,metadata
def build(output,opt,energy12=False):
    start=time.monotonic();output.mkdir(parents=True,exist_ok=True)
    z,manifest,prefix,parent,provenance=provider_archive(opt,energy12)
    prefix+='build/'
    compiler=Path(shutil.which('gfortran'));assert H(compiler.read_bytes())==parent['identity']['compiler_sha256']
    pins={}
    for n in z.namelist():
        if n.startswith(prefix) and n.endswith(('.o','.mod','.a')):
            b=z.read(n);assert H(b)==manifest[n]['sha256']
            relative=n.removeprefix(prefix);p=output/'provider'/relative;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);pins[relative]=H(b)
    objects=sorted((output/'provider/swap-obj').glob('*.o'))
    symbols=subprocess.check_output(['nm','-A','--defined-only',*map(str,objects)]).decode()
    import re
    mains={line.rsplit(':',1)[0] for line in symbols.splitlines() if re.search(r'\s[Tt]\s+main$',line)};assert len(mains)==1
    objects=[p for p in objects if str(p) not in mains]
    # Exact admitted parent, only test namespace and outer binding changed.
    b=subprocess.check_output(['git','cat-file','blob',BASE+':app/soil_energy08/original_temperature.f90'],cwd=ROOT)
    parent_adapter=b
    old=b.replace(b'mod_energy14_original_temperature',b'mod_energy16_parent_temperature')
    old=old.replace(b"bind(C,name='__wrap___mod_soiltemperature_MOD_soiltemperature')",b"bind(C,name='energy16_parent_entry')",1)
    assert old.replace(b'mod_energy16_parent_temperature',b'mod_energy14_original_temperature').replace(b"bind(C,name='energy16_parent_entry')",b"bind(C,name='__wrap___mod_soiltemperature_MOD_soiltemperature')",1)==b
    (output/'parent-adapter.f90').write_bytes(old)
    # Original penmon equations, with one diagnostic assignment; complete inverse.
    archive=(ROOT/'reference/swap-4.3.1/source-archives/SWAP.ZIP').read_bytes()
    assert H(archive)=='1a2d798994c2990b397f9349317e3a26f40662fbcff55c9ea484dd638af45151'
    original=zipfile.ZipFile(io.BytesIO(archive)).read('SWAP/MOD_meteo.f90')
    s=original.decode().replace('\r\n','\n');original_lf=s
    s=s.replace('module MOD_meteo','module mod_energy16_original_meteo_query')
    decl='real(8),public,save :: original_surface_probe(3)=0d0\n'
    s=s.replace('implicit none\n','implicit none\n'+decl,1)
    anchor='      ras = raero(chsoil, ud, zact, zh)\n';assert s.count(anchor)==1
    capture='      original_surface_probe=[(rns-rnl)*1d6,rho*cp*1000d0/ras,tav]\n'
    s=s.replace(anchor,anchor+capture,1)
    assert s.replace('module mod_energy16_original_meteo_query','module MOD_meteo').replace(decl,'',1).replace(capture,'',1)==original_lf
    (output/'original-meteo-query.f90').write_text(s,encoding='utf8')
    extra=[]
    for module in ['mod_pmdirect_swetr0_process','mod_reference_et_demand_process']:
        b=subprocess.check_output(['git','cat-file','blob',BASE+':src/process/'+module+'.f90'],cwd=ROOT)
        renamed=b.replace(('module '+module).encode(),('module parent_'+module).encode())
        assert renamed.replace(('module parent_'+module).encode(),('module '+module).encode())==b
        p=output/('parent_'+module+'.f90');p.write_bytes(renamed);extra.append(p)
    flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];commands=[]
    for p in [*[ROOT/n for n in SOURCES],output/'parent-adapter.f90',output/'original-meteo-query.f90',*extra]:
        cmd=[str(compiler),*flags,'-I',str(output),'-I',str(output/'provider/swap-obj'),'-I',str(output/'provider/ttutil-obj'),'-J',str(output),'-c',str(p)]
        commands.append(cmd);q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=45)
        (output/(p.stem+'.compile.stdout')).write_bytes(q.stdout);(output/(p.stem+'.compile.stderr')).write_bytes(q.stderr)
        assert q.returncode==0,(str(p),q.stderr.decode(errors='replace'))
    identity=dict(actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),optimization=opt,
      compiler_sha256=H(compiler.read_bytes()),compiler_version=subprocess.check_output([str(compiler),'--version']).decode().splitlines()[0],
      source_sha256={p:H((ROOT/p).read_bytes()) for p in SOURCES},original_data=provenance['data'],recovered_provider=pins,
      recovered_provider_provenance=provenance,
      instrumented_original_meteo_sha256=H(original),original_meteo_query_sha256=H((output/'original-meteo-query.f90').read_bytes()),
      parent_adapter_sha256=H(parent_adapter),commands=commands,modern_production_units_compiled=len(SOURCES),
      production_legacy_units_recompiled=0,test_only_reversible_original_meteo_probe_units=1,
      original_model_periods=0,compile_seconds=time.monotonic()-start,original_main_excluded=sorted(mains))
    (output/'BUILD.json').write_text(json.dumps(identity,indent=2)+'\n',encoding='utf8')
    return identity,compiler,objects
