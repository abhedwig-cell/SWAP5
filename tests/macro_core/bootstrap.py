"""Focused existing-bootstrap/actual-kernel composition, coherent incremental build."""
import argparse,importlib.util,json,re,subprocess
from pathlib import Path
from run import ROOT,FC,command,sha

def main():
    p=argparse.ArgumentParser()
    for k in ('cache','build-dir','result-dir'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--incumbent-only',action='store_true');p.add_argument('--incumbent-transient-only',action='store_true');p.add_argument('--native-profile-smoke-only',action='store_true');a=p.parse_args()
    build=a.build_dir.resolve();out=a.result_dir.resolve()
    for d in (build,out):assert d!=ROOT and ROOT not in d.parents;d.mkdir(parents=True,exist_ok=False)
    prior=json.loads(a.cache.read_text());assert prior['objects'] and prior['compiler_sha256']==sha(FC)
    assert '-'+a.opt in prior['flags']
    includes=[Path(x[2:]) for x in prior['flags'] if x.startswith('-I')]
    flags=[f for f in prior['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(build),*['-I'+str(x) for x in includes],'-J'+str(build)]
    spec=importlib.util.spec_from_file_location('deps',ROOT/'tests/support/augment_bartholomeus_backend_sources.py');dep=importlib.util.module_from_spec(spec);spec.loader.exec_module(dep)
    dep.USE_RE=re.compile(dep.USE_RE.pattern.replace(r'use\s*',r'use\b\s*'),dep.USE_RE.flags)
    probe='tests/macro_core/priority04_core_case.f90';stub='tests/macro_core/science03_fmr_material_stubs.f90'
    ordered,_=dep.strict_closure(ROOT,['src/runtime/mod_fmr_production_application_bootstrap.f90',probe],[stub,probe])
    ordered=ordered[:-1]+[ROOT/'src/legacy/b1_10_port/headcalc.f90',ordered[-1]]
    cache={x['source']:x for x in prior['objects'] if 'object' in x};changed=set()
    result=dict(scope='Existing production bootstrap explicit standard macro profile versus actual qualified two-cell kernel; not original field/application qualification',
      source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),compiler_sha256=sha(FC),optimization=a.opt,flags=flags,
      cache_sha256=sha(a.cache),objects=[],runs={},complete=False)
    result['cache_role']='Individually verified source/compiler/object units; partial prior builds are not promoted to completed builds or native qualification.'
    def persist():(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    for i,source in enumerate(ordered):
        label=source.relative_to(ROOT).as_posix();body=source.read_text();old=cache.get(label,{})
        if label==probe:
            assert body.count('  implicit none')==1 and body.count('contains\n')==1
            body=body.replace('  implicit none','  use mod_fmr_production_application_bootstrap\n  use mod_fmr_serialized_multiswap_runtime,only:fmr_serialized_column_result_t\n  implicit none',1)
            marker="  call require(ok,'macropore policy configured independently')"
            assert body.count(marker)==1;body=body.replace(marker,marker+'\n  call bootstrap_case()\n  stop',1)
            body=body.replace('contains\n','contains\n'+(ROOT/'tests/macro_core/bootstrap_probe.inc').read_text()+'\n',1)
        snapshot=build/source.name;snapshot.write_text(body)
        modules=[m.lower() for m in dep.MODULE_RE.findall(body)];imports={m.lower() for m in dep.USE_RE.findall(body)}
        if old:assert sha(old['object'])==old['object_sha256']
        if sha(snapshot)==old.get('source_sha256') and not imports&changed:
            result['objects'].append(dict(old,recompiled=False));continue
        obj=build/(str(i).zfill(3)+'-'+source.stem+'.o')
        compile_limit=60 if any(x in label for x in ('serialized_reference_backend','production_application_bootstrap')) else 20
        try:c=command([FC,*flags,'-c',snapshot,'-o',obj],build,compile_limit)
        except subprocess.TimeoutExpired as e:
            result['compile_censor']=dict(source=label,limit_seconds=compile_limit,stdout=str(e.stdout),stderr=str(e.stderr));persist();return
        row=dict(source=label,source_sha256=sha(snapshot),snapshot=str(snapshot),compile=c,recompiled=True);result['objects'].append(row);persist();assert c['returncode']==0,c
        row.update(object=str(obj),object_sha256=sha(obj),modules={})
        for m in modules:
            before=next((x/(m+'.mod') for x in includes if (x/(m+'.mod')).exists()),None);after=build/(m+'.mod')
            row['modules'][m]=dict(before=sha(before) if before else None,after=sha(after))
            if before is None or sha(before)!=sha(after):changed.add(m)
    exe=build/'bootstrap.exe';rsp=build/'link.rsp';rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"' for x in [*flags,*[x['object'] for x in result['objects']],'-o',exe]))
    c=command([FC,'@'+str(rsp)],build,20);result['link']=c;persist();assert c['returncode']==0,c
    result.update(build_complete=True,executable=str(exe),executable_sha256=sha(exe));persist()
    cases=[(x,'positive') for x in ('exchange','rain','drainage')]+[('rain',x) for x in ('allocated','reject','missing-selector','missing-policy','source-reduction','wrong-layout','unsupported-store','heat')]
    if a.incumbent_only:cases=[('exchange','incumbent')]
    if a.incumbent_transient_only:cases=[('exchange','incumbent-transient')]
    if a.native_profile_smoke_only:cases=[('rain','positive'),('rain','typed-native')]
    for case,action in cases:
        label=case+'-'+action;prefix=out/label
        try:c=command([exe,case,prefix,action],out,20)
        except subprocess.TimeoutExpired as e:c=dict(returncode=None,censored=True,limit_seconds=20,stdout=str(e.stdout),stderr=str(e.stderr))
        result['runs'][label]=c;persist();assert c['returncode']==0,c
        if action in ('positive','allocated','reject','typed-native'):assert prefix.with_name(label+'-bootstrap.bin').read_bytes()==prefix.with_name(label+'-kernel.bin').read_bytes()
        if action=='reject':assert prefix.with_name(label+'-before.bin').read_bytes()==prefix.with_name(label+'-after.bin').read_bytes()
        if action.startswith('incumbent'):assert prefix.with_name(label+'-bootstrap-physical.bin').read_bytes()==prefix.with_name(label+'-kernel-physical.bin').read_bytes()
    result.update(complete=True,files={x.name:dict(bytes=x.stat().st_size,sha256=sha(x)) for x in out.glob('*.bin')},maximum_native_seconds=max(x['seconds'] for x in result['runs'].values()));persist()
    (build/'build.json').write_text(json.dumps(result,indent=2)+'\n');print(a.opt,'BOOTSTRAP_MACRO_PROFILE_PASS',len(result['objects']),len(result['runs']),flush=True)
if __name__=='__main__':main()
