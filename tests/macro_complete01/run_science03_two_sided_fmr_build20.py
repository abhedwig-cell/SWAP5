"""Fresh FMR dependency preparation, then separately bounded native routes.

Each model route has a hard 20 second timeout. Cold dependency compilation
is separately recorded preparation, not a claim of a sub-20s build. The large
FMR orchestration module has a bounded 60 second compiler-preparation timeout.
No old objects with an unverified public-type ABI are imported.
"""
import importlib.util
import json
import re
import sys
from pathlib import Path
from run_science03 import REPO, COMPILER, command, sha
from run_science03_geometry import RES
from run_science03_cold_material import PREVIOUS as OLD_FMR

RAW=OLD_FMR.parent/'two-sided-fmr20'
RAW.mkdir(exist_ok=True)
HERE=Path(__file__).parent

def prepare(opt):
    spec=importlib.util.spec_from_file_location('fmr_dependencies',REPO/'tests/support/augment_bartholomeus_backend_sources.py')
    dep=importlib.util.module_from_spec(spec);spec.loader.exec_module(dep)
    dep.USE_RE=re.compile(dep.USE_RE.pattern.replace(r'use\s*',r'use\b\s*'),dep.USE_RE.flags)
    seed=HERE/'science03_two_sided_fmr20.f90'
    stub=HERE/'science03_fmr_material_stubs.f90'
    ordered,_=dep.strict_closure(REPO,[seed.relative_to(REPO).as_posix()],
        [stub.relative_to(REPO).as_posix(),seed.relative_to(REPO).as_posix()])
    sources=list(ordered[:-1])+[REPO/'src/legacy/b1_10_port/headcalc.f90',seed]
    folder=Path(RES[opt]['path'])/'worker-science03-two-sided-fmr20';folder.mkdir(exist_ok=True)
    flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-I'+str(folder),'-J'+str(folder)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    receipt=RAW/(opt+'-dependency-build.json')
    previous=json.loads(receipt.read_text()) if receipt.exists() else {}
    records=[];valid_prefix=True
    old={e['source']:e for e in previous.get('objects',[])}
    for i,src in enumerate(sources):
        label=src.relative_to(REPO).as_posix();obj=folder/(src.stem+'.o')
        effective_flags=flags
        compile_timeout=60 if src.name=='mod_fmr_serialized_reference_backend.f90' else 20
        names=dep.MODULE_RE.findall(src.read_text())
        entry=old.get(label)
        reuse=bool(valid_prefix and entry and entry['source_sha256']==sha(src)
            and entry['compiler_sha256']==sha(COMPILER) and entry['flags']==effective_flags
            and obj.exists() and sha(obj)==entry['object_sha256']
            and all(Path(p).exists() and sha(p)==h for p,h in entry['modules'].items()))
        if not reuse:
            valid_prefix=False
            digest_before=sha(src)
            try:
                recipe=command([COMPILER,*effective_flags,'-c',src,'-o',obj],folder,timeout=compile_timeout)
            except Exception as failure:
                (RAW/(opt+'-dependency-timeout.json')).write_text(json.dumps(dict(source=label,
                    source_sha256=digest_before,flags=effective_flags,timeout=compile_timeout,error=str(failure),admitted=False),indent=2)+'\n')
                raise
            assert sha(src)==digest_before,'Source changed during compilation'
            if recipe['returncode']:
                (RAW/(opt+'-dependency-failure.json')).write_text(json.dumps(dict(source=label,recipe=recipe),indent=2)+'\n')
                raise RuntimeError(recipe['stderr'])
            entry=dict(source=label,source_sha256=sha(src),compiler_sha256=sha(COMPILER),flags=effective_flags,
                object=str(obj),object_sha256=sha(obj),recipe=recipe,
                compiler_preparation_timeout_seconds=compile_timeout,
                modules={str(folder/(name.lower()+'.mod')):sha(folder/(name.lower()+'.mod')) for name in names})
        records.append(entry)
        receipt.write_text(json.dumps(dict(objects=records,complete=False,scope='Fresh serial FMR closure; compiler preparation separately bounded/recorded; model routes remain20seconds and material work20000.'),indent=2)+'\n')
        print(opt,i+1,len(sources),'reused' if reuse else 'compiled',label,flush=True)
    receipt.write_text(json.dumps(dict(objects=records,complete=True,scope='Fresh serial FMR closure, not parallel/native-process restart admission.'),indent=2)+'\n')

if __name__=='__main__':prepare(sys.argv[1])
