"""Link a fresh real driver using source- and object-verified owned build inputs."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time

R = Path(__file__).resolve().parents[2]


def H(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--build', type=Path, required=True)
    p.add_argument('--driver', default='integration/architecture-modularity01/macro_switch_probe.f90')
    p.add_argument('--name', default='macro_switch')
    a = p.parse_args()
    out = a.build.resolve()
    report = json.loads((out / 'REPORT.json').read_text())
    source = R / a.driver
    objects = [out / name for name in report['object_sha256']]
    assert all(H(p) == report['object_sha256'][p.name] for p in objects)
    assert H(report['compiler']) == report['compiler_sha256']
    assert all(H(R / p) == digest for p, digest in report['source_sha256'].items())
    exe = out / (a.name + ('.exe' if os.name == 'nt' else ''))
    rsp = out / (a.name + '.rsp')
    rsp.write_text('\n'.join('"' + str(x).replace('\\', '/') + '"' for x in
                            [*report['flags'], source, *objects, '-o', exe]), encoding='utf-8')
    def command(argv, limit):
        start = time.monotonic()
        q = subprocess.run(argv, cwd=out, capture_output=True, timeout=limit,
                           env={**os.environ, 'OMP_NUM_THREADS': '1'})
        return {'argv': argv, 'returncode': q.returncode, 'seconds': time.monotonic() - start,
                'stdout': q.stdout.decode(errors='replace'), 'stderr': q.stderr.decode(errors='replace')}
    link = command([report['compiler'], '@' + str(rsp)], 60)
    run = command([str(exe)], 20) if link['returncode'] == 0 else None
    result = {'source_head': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=R, text=True).strip(),
              'driver': a.driver, 'driver_source_sha256': H(source), 'optimization': report['optimization'],
              'source_dependencies_rechecked': report['source_sha256'],
              'object_dependencies_rechecked': report['object_sha256'],
              'module_images_observed_at_link': {p.name: H(p) for p in out.glob('*.mod')},
              'compiler_sha256': H(report['compiler']), 'flags': report['flags'], 'link': link, 'run': run,
              'executable_sha256': H(exe) if exe.exists() else None,
              'compiled_modules_reused': len(objects), 'new_model_run_not_inherited': True}
    (out / ('ADDITIONAL_' + a.name + '.json')).write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'link': link['returncode'], 'stderr': link['stderr'][-1200:],
                      'run': None if run is None else {**run, 'stdout': run['stdout'][-450:], 'stderr': run['stderr'][-900:]}}))


if __name__ == '__main__':
    main()
