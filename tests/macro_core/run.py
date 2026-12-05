"""Bounded real production core tests. Outputs must be outside the source tree."""
import argparse,hashlib,importlib.util,json,os,re,shutil,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
FC=Path(shutil.which(os.environ.get('FC') or 'gfortran') or os.environ.get('FC') or 'C:/msys64/ucrt64/bin/gfortran.exe')
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def command(args,cwd,timeout=20):
    start=time.monotonic();env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1')
    env['PATH']=str(FC.parent)+os.pathsep+env.get('PATH','')
    p=subprocess.run([str(x) for x in args],cwd=cwd,capture_output=True,text=True,timeout=timeout,env=env)
    return dict(argv=[str(x) for x in args],returncode=p.returncode,seconds=time.monotonic()-start,stdout=p.stdout,stderr=p.stderr)
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--opt',choices=['O0','O2'],required=True);parser.add_argument('--build-dir',type=Path,required=True);parser.add_argument('--result-dir',type=Path,required=True);parser.add_argument('--reuse-build',type=Path);parser.add_argument('--common-arithmetic',action='store_true');args=parser.parse_args()
    build=args.build_dir.resolve();out=args.result_dir.resolve()
    for p in (build,out):
        if p==ROOT or ROOT in p.parents:raise ValueError('Use allocated build and evidence paths outside checkout')
    build.mkdir(parents=True,exist_ok=False);out.mkdir(parents=True,exist_ok=False)
    fc=FC;assert fc.is_file()
    spec=importlib.util.spec_from_file_location('deps',ROOT/'tests/support/augment_bartholomeus_backend_sources.py');dep=importlib.util.module_from_spec(spec);spec.loader.exec_module(dep)
    dep.USE_RE=re.compile(dep.USE_RE.pattern.replace(r'use\s*',r'use\b\s*'),dep.USE_RE.flags)
    probe='tests/macro_core/priority04_core_case.f90';stub='tests/macro_core/science03_fmr_material_stubs.f90'
    ordered,direct=dep.strict_closure(ROOT,[probe],[stub,probe]);sources=[p.relative_to(ROOT).as_posix() for p in ordered[:-1]]+['src/legacy/b1_10_port/headcalc.f90',probe]
    result=dict(optimization=args.opt,compiler_sha256=sha(fc),source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),sources={p:sha(ROOT/p) for p in sources},dependency_analyzer_sha256=sha(ROOT/'tests/support/augment_bartholomeus_backend_sources.py'),objects=[],runs={},complete=False)
    def persist():(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    flags=['-'+args.opt,'-std=f2008','-ffree-line-length-none','-I'+str(build),'-J'+str(build)]
    if args.common_arithmetic:flags+=['-ffp-contract=off','-march=x86-64','-mtune=generic']
    if args.opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    if args.reuse_build:
        previous=json.loads(args.reuse_build.read_text());assert previous['complete'];assert previous['compiler_sha256']==sha(fc)
        assert '-'+args.opt in previous['flags']
        flags=previous['flags']
        if args.common_arithmetic:assert all(x in flags for x in ('-ffp-contract=off','-march=x86-64','-mtune=generic'))
        cache={x['source'].replace('tests/macro_complete01/','tests/macro_core/'):x for x in previous['objects']};assert set(cache)==set(sources)
        for p in sources:
            x=cache[p];assert sha(ROOT/p)==x['source_sha256'],p;assert sha(x['object'])==x['object_sha256'];result['objects'].append(x)
        exe=Path(previous['executable']);assert sha(exe)==previous['executable_sha256']
        result['reused_coherent_build']=dict(path=str(args.reuse_build),sha256=sha(args.reuse_build),scope=f'Entire compiler/source/object-coherent{len(sources)}unit postimage, not mixed public ABI or fabricated rebuild')
    else:
        for i,p in enumerate(sources):
            target=build/(str(i).zfill(3)+'-'+Path(p).stem+'.o');timeout=60 if 'serialized_reference_backend' in p else 20
            c=command([fc,*flags,'-c',ROOT/p,'-o',target],build,timeout)
            row=dict(source=p,source_sha256=sha(ROOT/p),compile=c);result['objects'].append(row);persist();assert c['returncode']==0,c
            row.update(object=str(target),object_sha256=sha(target))
        exe=build/'core.exe';rsp=build/'link.rsp';rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"' for x in [*flags,*[x['object'] for x in result['objects']],'-o',exe]))
        c=command([fc,'@'+str(rsp)],build);result['link']=c;persist();assert c['returncode']==0,c
    result.update(flags=flags,executable=str(exe),executable_sha256=sha(exe));persist()
    def execute(case,*values):
        c=command([exe,case,*values],out);result['runs'][case]=c;persist();assert c['returncode']==0,c
    for case in ('exchange','rain','reject-retry','drainage'):execute(case)
    execute('matrix-gwl-absent')
    def rows(case):return [x.strip() for x in result['runs'][case]['stdout'].splitlines() if x.strip().startswith(('PRIORITY04_CORE_STATE','PRIORITY04_PAIRED_WATER','PPA_WU05A8_FMR_MACRO_TRIAL|'))]
    assert rows('rain')==rows('reject-retry')
    for label,modes in [('rain',('cold-write','cold-read')),('drainage',('cold-write-drainage','cold-read-drainage')),('wetdry',('wetdry-write','wetdry-read'))]:
        capsule=out/(label+'-checkpoint.bin');direct=out/(label+'-direct.bin');cold=out/(label+'-cold.bin');execute(modes[0],capsule,direct);execute(modes[1],capsule,cold);assert direct.read_bytes()==cold.read_bytes()
    capsule=out/'rain-checkpoint.bin';original=capsule.read_bytes()
    for mode in ('cold-existing-owner','cold-existing-file','cold-unsupported','cold-wrong-parameter','cold-wrong-template','cold-wrong-forcing'):execute(mode,capsule,out/'must-not-exist.bin')
    assert capsule.read_bytes()==original and not (out/'must-not-exist.bin').exists()
    corrupt=out/'corrupt.bin';body=bytearray(original);body[30]^=1;corrupt.write_bytes(body);execute('cold-corrupt',corrupt)
    execute('matrix-only',out/'matrix-off.bin')
    result.update(files={p.name:dict(bytes=p.stat().st_size,sha256=sha(p)) for p in out.glob('*.bin')},complete=True,maximum_route_seconds=max(x['seconds'] for x in result['runs'].values()),canonical_admitted=False,full_macro_goal_achieved=False);persist();print(args.opt,'STANDARD_MACRO_CORE_PROCESS_INTERFACE_PASS',len(sources),len(result['runs']),flush=True)
if __name__=='__main__':main()
