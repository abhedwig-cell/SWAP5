"""Dependency-checked native reuse around the unchanged ordinary builder.

This qualification helper never rebinds an old BUILD. The normal builder emits
and describes the new bundle. Only proven unchanged compiler operations reuse
retained artifacts; new physical configurations still require actual model runs.
"""
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time

R=Path(__file__).resolve().parents[2]
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
MODULE=re.compile(r'^\s*module\s+(?!procedure\b|function\b|subroutine\b)([a-z]\w*)',re.I|re.M)
USE=re.compile(r'^\s*use\s*(?:,\s*(?:non_)?intrinsic\s*::\s*|::\s*)?([a-z]\w*)',re.I|re.M)
INTRINSICS={'iso_fortran_env','iso_c_binding','ieee_arithmetic','ieee_exceptions','ieee_features','omp_lib'}

def build(reference,out,opt,project,baseline,receipt,*,interface=None,typed_reuse=None):
    sys.path.insert(0,str(R/'app/hybrid_water'))
    import daily_host as host
    out,baseline,reference,receipt=map(lambda p:Path(p).resolve(),(out,baseline,reference,receipt))
    assert not out.exists();out.mkdir()
    meta=json.loads((baseline/'BUILD.json').read_text());identity=meta['identity']
    retained_ref='867ed55bfacb5f29f8fe7719a492003e9d7148cc'
    rel=receipt.relative_to(R).as_posix();raw=subprocess.check_output(['git','show',retained_ref+':'+rel],cwd=R)
    assert raw==receipt.read_bytes().replace(b'\r\n',b'\n')
    anchor=json.loads(raw);archive=receipt.with_suffix('.zip');assert H(archive)==anchor['sha256']
    assert subprocess.check_output(['git','show',retained_ref+':'+archive.relative_to(R).as_posix()],cwd=R)==archive.read_bytes()
    import zipfile
    with zipfile.ZipFile(archive) as z:
        if 'MANIFEST.json' in z.namelist():
            manifest=json.loads(z.read('MANIFEST.json'))
            prefix='raw/'+baseline.relative_to(Path(manifest['build'])).as_posix()+'/'
        else:
            # The older complete public control authenticates its entire ZIP
            # in the retained receipt rather than embedding a member manifest.
            command=next(row['argv'] for row in anchor['result']['events'] if row['label']=='build')
            assert Path(command[command.index('--output')+1]).resolve()==baseline
            prefix='raw/build/'
            manifest={'members':{n:hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist()}}
    def authenticated(path):
        path=Path(path);digest=manifest['members'].get(prefix+path.relative_to(baseline).as_posix())
        if isinstance(digest,dict):digest=digest['sha256']
        assert digest and H(path)==digest,('Unretained or changed native artifact',path)
        return digest
    authenticated(baseline/'BUILD.json')
    fc=shutil.which('gfortran');assert H(fc)==identity['compiler_sha256']
    assert subprocess.check_output([fc,'--version']).decode().splitlines()[0]==identity['compiler']
    assert subprocess.check_output([fc,'-dumpmachine']).decode().strip()==identity['target']
    assert '-flto' not in identity['donor_flags']
    for path,digest in identity['donor_modules'].items():assert H(reference/'build/swap-obj'/path)==digest
    for path,digest in identity['ttutil_modules'].items():assert H(reference/'build/ttutil-obj'/path)==digest
    assert H(reference/'build/ttutil-obj/libttutil.a')==identity['ttutil_library']
    sources=dict(identity['donor_generated']);sources.update(identity.get('original_typed_interface',{}).get('generated_sources',{}))
    providers={}
    for name,digest in sources.items():
        path=baseline/name;assert H(path)==digest;authenticated(path)
        for module in MODULE.findall(path.read_text(encoding='cp1252')):providers[module.lower()]=name
    kernel_modules=set()
    for path,digest in identity['kernel_sources']:
        assert H(R/path)==digest,('Changed kernel needs fresh baseline or compile',path)
        kernel_modules.update(x.lower() for x in MODULE.findall((R/path).read_text()))
    typed_modules={}
    for path,digest in identity.get('original_typed_interface',{}).get('typed_source_files',{}).items():
        # Changed typed owners have no old module witness. Their real new
        # objects/modules are built by the ordinary closure/reuse contract;
        # donor units importing them must compile with those actual modules.
        if H(R/path)!=digest:continue
        for module in MODULE.findall((R/path).read_text()):typed_modules[module.lower()]=baseline/'typed-soil-water'/(module.lower()+'.mod')
    record={'retained_ref':retained_ref,'baseline_BUILD_sha256':H(baseline/'BUILD.json'),'baseline_raw_receipt':rel,
        'baseline':str(baseline),'new_bundle':str(out),'source_head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),
        'events':[],'old_BUILD_rebound':False,'scientific_PASS_inherited':False,'kernel_module_shadowing_explicitly_excluded':True}
    actual_run=subprocess.run
    def save():(out/'COMPILER_REUSE07.json').write_text(json.dumps(record,indent=2)+'\n')
    def plain_options(argv):
        result=[];i=0
        while i<len(argv):
            value=str(argv[i])
            if value in ('-I','-J'):i+=2;continue
            if value.startswith(('-I','-J')):i+=1;continue
            result.append(value);i+=1
        return result
    def resolve(name,argv):
        paths=[out];i=0
        while i<len(argv):
            value=str(argv[i])
            if value=='-I':paths.append(Path(str(argv[i+1])));i+=2;continue
            if value.startswith('-I'):paths.append(Path(value[2:]))
            i+=1
        return next((p/(name+'.mod') for p in paths if (p/(name+'.mod')).is_file()),None)
    def expected(name):
        if name in providers:
            if name in kernel_modules:return None
            path=baseline/(name+'.mod')
        elif name in typed_modules:path=typed_modules[name]
        else:
            name+='.mod'
            if name in identity['donor_modules']:return identity['donor_modules'][name]
            if name in identity['ttutil_modules']:return identity['ttutil_modules'][name]
            return None
        return authenticated(path) if path.exists() else None
    def hook(argv,*args,**kwargs):
        command=list(map(str,argv));cwd=Path(kwargs.get('cwd',Path.cwd())).resolve()
        is_fc=Path(command[0]).stem.lower()=='gfortran'
        if not is_fc or cwd!=out:return actual_run(argv,*args,**kwargs)
        row={'argv':command,'compiler_invoked':True};record['events'].append(row)
        if '-c' in command:
            unit=Path(command[command.index('-c')+1]);unit=unit if unit.is_absolute() else out/unit
            old=baseline/unit.name;obj=baseline/(unit.stem+'.o')
            plain=plain_options(command[1:command.index('-c')])
            names={x.lower() for x in MODULE.findall(unit.read_text(encoding='cp1252'))}
            reason='changed source, flags or unavailable module witness'
            can=(unit.name in sources and H(unit)==sources[unit.name] and plain==identity['donor_flags'] and obj.exists()
                 and not names&kernel_modules and not any((baseline/(m+'.smod')).exists() for m in names)
                 and not re.search(r'(?mi)^\s*(?:#\s*include|include\b|submodule\b)',unit.read_text(encoding='cp1252')))
            imports={x.lower() for x in USE.findall(unit.read_text(encoding='cp1252'))}-INTRINSICS-names
            checked={}
            if can:
                for module in imports:
                    want=expected(module);current=resolve(module,command)
                    if want is None or current is None or H(current)!=want:can=False;reason='changed/unwitnessed module '+module;break
                    checked[module]=want
            if can:
                authenticated(obj);shutil.copyfile(obj,out/obj.name)
                for module in names:
                    path=baseline/(module+'.mod');authenticated(path);shutil.copyfile(path,out/path.name)
                row.update(compiler_invoked=False,source_sha256=H(unit),object_sha256=H(obj),module_inputs=checked,
                           reused_module_outputs={m:authenticated(baseline/(m+'.mod')) for m in names})
                save();return subprocess.CompletedProcess(argv,0)
            row['fresh_compile_reason']=reason
        elif '-o' in command and Path(command[command.index('-o')+1]).stem=='day_kernel':
            expected_command=['gfortran',*identity['kernel_flags'],*[str(R/p) for p,h in identity['kernel_sources']],
                              str(R/'app/hybrid_water/donor_adapter.f90'),str(R/'app/hybrid_water/main.f90'),'-o',str(out/'day_kernel.exe')]
            if command==expected_command and H(R/'app/hybrid_water/donor_adapter.f90')==identity['adapter'] and H(R/'app/hybrid_water/main.f90')==identity['driver']:
                old=baseline/'day_kernel.exe';authenticated(old);shutil.copyfile(old,out/old.name)
                row.update(compiler_invoked=False,kernel_sha256=H(old),exact_source_flags_argument_sequence=True)
                save();return subprocess.CompletedProcess(argv,0)
        tick=time.monotonic()
        try:return actual_run(argv,*args,**kwargs)
        finally:row['actual_seconds']=time.monotonic()-tick;save()
    save();subprocess.run=hook
    try:
        result=host.build(reference,out,budget_retry=True,runtime_checkpoint=True,kernel_opt=opt,donor_opt=opt,project=project,
                          hydraulic_interface=interface,typed_reuse_record=typed_reuse)
    finally:subprocess.run=actual_run;save()
    assert H(baseline/'BUILD.json')==record['baseline_BUILD_sha256']
    record['actual_compiler_operations']=sum(x['compiler_invoked'] for x in record['events'])
    record['verified_unchanged_compiler_operations_avoided']=sum(not x['compiler_invoked'] for x in record['events'])
    record['status']='ACTUAL_NORMAL_BUILDER_NEW_BUNDLE_WITH_VERIFIED_NATIVE_REUSE_NOT_MODEL_PASS';save()
    return result
