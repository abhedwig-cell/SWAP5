"""Cold branch composition on authentic frozen2a source postimages, not field inputs."""
import argparse, hashlib, importlib.util, json, os, shutil, subprocess
from pathlib import Path


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def main():
    p = argparse.ArgumentParser(); p.add_argument('out', type=Path)
    p.add_argument('--endpoint', action='store_true')
    p.add_argument('--donor', type=Path, required=True); a = p.parse_args()
    repo = Path(__file__).resolve().parents[3]; app = repo/'app/operational_b2'
    out = a.out.resolve(); out.mkdir(exist_ok=False); src = out/'src'; src.mkdir()
    donor = a.donor.resolve(); build = json.loads((donor/'BUILD_OPERATIONAL.json').read_text())
    assert build['object_count'] == 270
    original = donor/'gnu/source'
    for name, digest in build['compiled_source_sha256'].items():
        assert sha(original/name) == digest, name
    for q in original.iterdir():
        if q.is_file():shutil.copyfile(q, src/q.name)
    shutil.copyfile(app/('tests/ground_endpoint_chart_driver.f90' if a.endpoint else 'tests/cold_dry_air_driver.f90'), src/'cold_driver.f90')
    names = ['material_coordinate_hint_patch', 'phase_event_newton_patch',
             'cold_air_branch_retry_patch', 'cold_dry_air_retry_patch']
    if a.endpoint:names.append('ground_endpoint_chart_retry_patch')
    for n in names:shutil.copyfile(app/(n+'.py'), out/(n+'.py'))
    shared = src/'mod_b2_shared_surface_energy.f90'
    load('hint',out/'material_coordinate_hint_patch.py').patch_shared(shared)
    load('fe',out/'phase_event_newton_patch.py').patch_shared(shared)
    shutil.copyfile(shared, out/'reference.f90')
    load('cold_air',out/'cold_air_branch_retry_patch.py').patch_shared(shared)
    load('cold_dry',out/'cold_dry_air_retry_patch.py').patch_shared(shared)
    if a.endpoint:
        shutil.copyfile(shared, out/'reference.f90')
        load('endpoint',out/'ground_endpoint_chart_retry_patch.py').patch_shared(shared)
    shutil.copyfile(shared, out/'candidate.f90')
    deps = load('deps',repo/'tests/support/augment_bartholomeus_backend_sources.py')
    sources, _ = deps.strict_closure(out, ['src/cold_driver.f90'])
    fc = Path('C:/msys64/ucrt64/bin/gfortran.exe')
    env = dict(os.environ,PYTHONDONTWRITEBYTECODE='1'); env['PATH']=str(fc.parent)+os.pathsep+env['PATH']
    receipt = dict(scope='MANUFACTURED_NATIVE_COMPONENT_NOT_FIELD_OR_POPULATION_GO',
                   donor_build_sha256=sha(donor/'BUILD_OPERATIONAL.json'),
                   generators={n:sha(out/(n+'.py')) for n in names}, runs=[])
    for opt in ['O0','O2']:
        for variant in ['reference','candidate']:
            run = out/(opt+'-'+variant); run.mkdir(); frozen = run/'source'; frozen.mkdir()
            for q in sources:
                shutil.copyfile(out/(variant+'.f90') if q.name==shared.name else q, frozen/q.name)
            command = [str(fc),'-'+opt,'-ffree-line-length-none','-fcheck=all','-ffpe-trap=invalid,zero,overflow',
                       *[str(frozen/q.name) for q in sources],'-o',str(run/'cold.exe')]
            cp = subprocess.run(command,cwd=run,env=env,capture_output=True,text=True,timeout=240)
            assert cp.returncode==0,cp.stderr
            cp = subprocess.run([str(run/'cold.exe')],cwd=run,env=env,capture_output=True,text=True,timeout=60)
            (run/'stdout.txt').write_text(cp.stdout); (run/'stderr.txt').write_text(cp.stderr)
            assert cp.returncode==0,cp.stderr
            target = [x for x in cp.stdout.splitlines() if 'COLD_WRONG_GRAPH' in x]
            assert len(target)==2 and all(x.split()[2]==('T' if a.endpoint or variant=='candidate' else 'F') for x in target)
            if a.endpoint:
                endpoint=next(x for x in cp.stdout.splitlines() if 'DEPLETED_GROUND_ROOT' in x)
                assert endpoint.split()[1]==('T' if variant=='candidate' else 'F')
            receipt['runs'].append(dict(opt=opt,variant=variant,returncode=cp.returncode,targets=target,
                normal_sha256=sha(run/'normal.dat'),normal_bytes=(run/'normal.dat').stat().st_size,
                source_sha256={q.name:sha(frozen/q.name) for q in sources}))
            (out/'CHECKS.json').write_text(json.dumps(receipt,indent=2)+'\n')
        assert receipt['runs'][-1]['normal_sha256']==receipt['runs'][-2]['normal_sha256'], 'normal/default physical words changed'
    receipt['status']='PASS_O0_O2'
    (out/'CHECKS.json').write_text(json.dumps(receipt,indent=2)+'\n')


if __name__=='__main__':main()
