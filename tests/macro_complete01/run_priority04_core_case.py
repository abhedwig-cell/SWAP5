"""One actual FMR column, real MvG/HeadCalc and one active standard domain."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
def run(opt):
    resources=json.loads((REPO/'integration/macro-complete01/PRIORITY04_RESOURCES.json').read_text());raw=Path(resources['raw']);raw.mkdir(exist_ok=True)
    previous=json.loads((raw/f'{opt}-result.json').read_text()) if (raw/f'{opt}-result.json').exists() else {}
    basis=json.loads((PREVIOUS.parent/'pooled-stock-host'/f'{opt}-dependency-build.json').read_text());entries=basis['objects']
    changed={'src/adapter/mod_reference_richards_legacy_binding.f90','src/runtime/mod_fmr_serialized_reference_backend.f90'}
    for e in entries:
        assert sha(e['object'])==e['object_sha256']
        if e['source'] not in changed:assert sha(REPO/e['source'])==e['source_sha256']
    i=1
    while (raw/f'{opt}-{i:03d}').exists():i+=1
    dest=raw/f'{opt}-{i:03d}';dest.mkdir();worker=Path(resources[opt]['path'])/f'core-{i:03d}';worker.mkdir()
    label='tests/macro_complete01/priority04_core_case.f90';source=worker/Path(label).name;source.write_bytes((REPO/label).read_bytes());obj=worker/'probe.o'
    flags=[f for f in entries[-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-I'+basis['worker'],'-J'+str(worker)]
    r=dict(basis=basis,worker=str(worker),folder=str(dest),source=str(source),original_source=label,source_sha256=sha(source),compiler_sha256=sha(COMPILER),runs={})
    def persist():(dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
    replacements={};r['changed_implementations']=[]
    for e in entries:
        if e['source'] not in changed:continue
        old=next((x for x in previous.get('changed_implementations',[]) if x['original_source']==e['source']),None)
        if old and sha(REPO/e['source'])==old['source_sha256'] and sha(old['object'])==old['object_sha256']:
            for module,digest in e['modules'].items():assert sha(Path(old['source']).parent/Path(module).name)==digest
            row=dict(old,reused_current_implementation=True);r['changed_implementations'].append(row)
            replacements[e['source']]=old['object'];continue
        p=REPO/e['source'];snapshot=worker/Path(e.get('compiled_snapshot',str(p))).name;snapshot.write_bytes(p.read_bytes());target=worker/(p.stem+'.o')
        timeout=60 if 'serialized_reference_backend' in p.name else 20
        t=command([COMPILER,*flags,'-c',snapshot,'-o',target],worker,timeout=timeout)
        row=dict(source=str(snapshot),original_source=e['source'],source_sha256=sha(snapshot),compile=t,compiler_preparation_limit=timeout)
        r['changed_implementations'].append(row);persist();assert t['returncode']==0,t
        row.update(object=str(target),object_sha256=sha(target))
        for module,digest in e['modules'].items():assert sha(worker/Path(module).name)==digest,'Public ABI changed; fresh dependent closure required'
        row['public_module_bytes_exact']=True;replacements[e['source']]=target
    r['compile']=command([COMPILER,*flags,'-c',source,'-o',obj],worker);persist();assert r['compile']['returncode']==0,r['compile']
    r.update(object=str(obj),object_sha256=sha(obj));exe=worker/'core.exe';rsp=worker/'link.rsp'
    rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"' for x in [*flags,*[replacements.get(e['source'],e['object']) for e in entries[:-1]],obj,'-o',exe])+'\n')
    r['link']=command([COMPILER,'@'+str(rsp)],worker);persist();assert r['link']['returncode']==0,r['link']
    r.update(executable=str(exe),executable_sha256=sha(exe),link_response=str(rsp),link_response_sha256=sha(rsp))
    for case in ('exchange','rain','reject-retry'):
        out=dest/case;out.mkdir();t=command([exe,case],out);r['runs'][case]=t;persist();print(opt,case,t['returncode'],t['stdout'],t['stderr'],flush=True)
    r.update(core_milestone_complete=False,cold_restart_qualified=False,canonical_admitted=False,full_macro_goal_achieved=False)
    for p in (dest/'result.json',raw/f'{opt}-result.json'):p.write_text(json.dumps(r,indent=2)+'\n')
if __name__=='__main__':run(sys.argv[1])
