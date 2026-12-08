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
def build(output,opt):
    start=time.monotonic();output.mkdir(parents=True,exist_ok=True)
    data='d2ec304d472c2ff7ca1b18a2c4959e8af7fbc048';path='integration/nomacro-energy09/RAW/ENERGY09_RAW_V1.zip'
    body=subprocess.check_output(['git','cat-file','blob',data+':'+path],cwd=ROOT)
    assert H(body)=='23a926e066b7d73f50fbe20bf8c8067364ce85aefcaa61cabe56d4b6ac1e9f90'
    z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
    manifest=json.loads(z.read('MANIFEST.json'))['files'];prefix='local/'+opt+'/process/provider/build/'
    parent=json.loads(z.read('local/'+opt+'/process/parent/BUILD.json'))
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
      source_sha256={p:H((ROOT/p).read_bytes()) for p in SOURCES},original_data=data,recovered_provider=pins,
      instrumented_original_meteo_sha256=H(original),original_meteo_query_sha256=H((output/'original-meteo-query.f90').read_bytes()),
      parent_adapter_sha256=H(parent_adapter),commands=commands,modern_production_units_compiled=len(SOURCES),
      production_legacy_units_recompiled=0,test_only_reversible_original_meteo_probe_units=1,
      original_model_periods=0,compile_seconds=time.monotonic()-start,original_main_excluded=sorted(mains))
    (output/'BUILD.json').write_text(json.dumps(identity,indent=2)+'\n',encoding='utf8')
    return identity,compiler,objects
