"""Audit final actors against retained reference bytes without rerunning that reference."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import zipfile

R=Path(__file__).resolve().parents[2]
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--work',type=Path,required=True)
    a=p.parse_args();w=a.work;out=w/'arch-mod10-defined-causal'
    prior=json.loads((R/'integration/architecture-modularity01/PRIVATE_PROCESS10_RAW.json').read_text())
    def authenticated(path):
        record=prior['members'][path.relative_to(w).as_posix()]
        assert path.stat().st_size==record['bytes'] and H(path)==record['sha256'],path
    sys.path.insert(0,str(R/'app/hybrid_water'))
    import daily_host as host
    from experimental_project import load,inspect
    from implicit_groundwater_state import enabled as implicit_groundwater
    provider=w/'arch-mod01-original-input-cache/provider'
    case=provider/'distribution/SWAP_4.3.1/cases/2.grassgrowth'
    project=load(case,original_output=True)
    result=dict(head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),
                reference_model_reexecutions=0,optimizations={})
    for opt in ('O0','O2'):
        current=w/('arch-mod10-defined-'+opt);old=w/('arch-mod10-private-process-'+opt)/'warm-reference01'
        rows={}
        for label in ('numeric02','analytic02','rotation02','numeric02-owner','analytic02-owner',
                      'numeric02-external','analytic02-external','rotation02-external'):
            path=current/label/'REPORT.json';row=json.loads(path.read_text())
            assert row['status'].endswith(('PASS','EXACT')), (path,row['status'])
            rows[label]=dict(status=row['status'],report_sha256=H(path),actual_head=row.get('head'))
        build=old/'bundle/BUILD.json';authenticated(build)
        identity=json.loads(build.read_text())['identity']
        emitted=out/('default-final03-'+opt);emitted.mkdir()
        retry=project.solute or project.age or implicit_groundwater(project) or inspect(project.input_directory)['boundary']['SWBOTB']!=1
        emission=host.build(provider,emitted,budget_retry=retry,runtime_checkpoint=True,
                            project=project,kernel_opt=opt,donor_opt=opt,source_only=True)
        assert emission['generated']==identity['donor_generated']
        assert emission['donor_flags']==identity['donor_flags']
        assert emission['unchanged_donor_objects']==identity['donor_objects']
        assert emission['compiler_executions']==emission['model_executions']==0
        (emitted/'SOURCE_EMISSION.json').write_text(json.dumps(emission,indent=2)+'\n')
        reference=old/'direct/daily.jsonl';authenticated(reference)
        physics=lambda f:[{k:v for k,v in json.loads(s).items() if k!='revision'} for s in f.read_text().splitlines()]
        assert physics(reference)==physics(current/'numeric02/direct/daily.jsonl')
        filename='accepted-column-1-day-152.zip';reference=old/'direct'/filename;authenticated(reference)
        with zipfile.ZipFile(reference) as x,zipfile.ZipFile(current/'numeric02/direct'/filename) as y:
            assert x.read('result.end')==y.read('result.end')
            size=y.read('macro.bin').index(b'S5PVT010')
            assert x.read('macro.bin')==y.read('macro.bin')[:size]
        # Execute the startup refusal against this actual coordinator/object
        # set. Its schema seal changed with the crop owner repair.
        negative=next(e for e in json.loads((out/'DEFINED_STORAGE_NEGATIVES10.json').read_text())['events'] if e['label']=='before-initialize-'+opt)
        target=out/('before-init02-'+opt);target.mkdir()
        (target/'before_init.f90').write_bytes((out/('before-init-'+opt)/'before_init.f90').read_bytes())
        argv=[v.replace('numeric01','numeric02').replace('before-init-'+opt,'before-init02-'+opt) for v in negative['compile_argv']]
        q=subprocess.run(argv,cwd=target,capture_output=True,timeout=60)
        (target/'compile.stdout').write_bytes(q.stdout);(target/'compile.stderr').write_bytes(q.stderr)
        assert q.returncode==0
        executable=Path(argv[argv.index('-o')+1])
        q=subprocess.run([str(executable)],cwd=target,capture_output=True,timeout=20)
        (target/'run.stdout').write_bytes(q.stdout);(target/'run.stderr').write_bytes(q.stderr)
        assert q.returncode!=0 and b'Private owner storage was not initialized' in q.stderr
        (target/'REPORT.json').write_text(json.dumps(dict(status='ACTUAL_BEFORE_INITIALIZE_REFUSAL_PASS',compile_argv=argv,returncode=q.returncode,coordinator_source_sha256=H(current/'numeric02/bundle/private_process_state10.f90')),indent=2)+'\n')
        result['optimizations'][opt]=dict(actors=rows,default_source_and_flags_literal=True,
            default_unchanged_object_eligibility_literal=True,physical_days_exact=152,
            preexisting_native_bytes_exact=size,reference_locator=reference.relative_to(w).as_posix(),
            actual_current_startup_refused=True)
    for label,days in (('numeric02',152),('analytic02',152),('rotation02',10)):
        with zipfile.ZipFile(w/f'arch-mod10-defined-O0/{label}/direct/accepted-column-1-day-{days}.zip') as x,zipfile.ZipFile(w/f'arch-mod10-defined-O2/{label}/direct/accepted-column-1-day-{days}.zip') as y:
            assert all(x.read(n)==y.read(n) for n in host.CHECKPOINT_FILES)
    result.update(status='FINAL_LOCAL_ACTORS_AND_AUTHENTICATED_REFERENCE_AUDIT_PASS',
                  cross_optimization_complete_native_exact=True)
    (out/'FINAL_LOCAL10.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['status'])


if __name__=='__main__':main()
