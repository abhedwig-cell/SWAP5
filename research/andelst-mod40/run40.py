"""Private Andelst experiment. Run in the SWAP5 root with a verified public build."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess as sp
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / 'app/hybrid_water'))
import macro_project as project
from native_inventory import read_native
from macro_v5_mapping import scalar

NAME = 'Andelst MOD40 experimental MOD35 bounded storage and cell-local wall potential'
EXCHANGE = 'src/process/macropore/mod_ppa_wu05a15_exchange_derivative.f90'
DRIVER = 'app/hybrid_water/project_window.f90'


def require(test, label):
    if not test:
        raise ValueError(label)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build(bundle, work):
    meta, base = project.verify_bundle(bundle)
    config = meta['build']
    objects = config['compile']
    exchange_row, driver_row = [next(row for row in objects if row['source']==path) for path in (EXCHANGE,DRIVER)]
    for row in objects:
        require(digest(Path(row['object'])) == row['object_sha256'], row['source'])
    for path in (EXCHANGE, DRIVER):
        dest = work / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / path, dest)
        patch = HERE / (dest.stem + '.patch')
        sp.run(['git', 'apply', '--whitespace=error', str(patch)], cwd=work, check=True)
    require(digest(work / EXCHANGE) == '38b56cc554f8d8de042bfcb256cba59bab269c4ade0667856027618936ede017', 'Exchange patch')
    # Use the normal source mapper in a separate process with its own declaration.
    # Neither the public envelope nor any public native packet is edited.
    tools = work / 'mapper'
    tools.mkdir()
    for path in meta['host_sources']:
        if path.startswith('app/hybrid_water/') and path.endswith('.py'):
            shutil.copyfile(ROOT / path, tools / Path(path).name)
    envelope = json.loads(project.ENVELOPE.read_bytes())
    envelope['physical_operator'] = NAME
    envelope['scope'] = 'MOD40 research only. No public checkpoint import or export.'
    (tools / project.ENVELOPE.name).write_text(json.dumps(envelope))
    source = work / 'original'
    for name, value in envelope['original_inputs'].items():
        target = source / name
        target.parent.mkdir(parents=True, exist_ok=True)
        body = (bundle / 'input/water-view' / name).read_bytes()
        if name == 'swap.swp':
            body = body.replace(b'  SWHEA = 0 ', b'  SWHEA = 1 ', 1)
        target.write_bytes(body)
        require(digest(target) == value, 'Invalid original input ' + name)
    swp = (source / 'swap.swp').read_text(encoding='cp1252')
    area, diam, threshold, top = [scalar(swp, k) for k in ('VLMPSTSS','DIPOMI','PNDMXMP','Z_TP')]
    kmin = 2 * 7.2e8 * (diam * (1 - math.sqrt(1 - area)))**3 / diam
    require(top == 0 and threshold == 0 and kmin >= 1000, 'Unqualified surface geometry')
    sp.run([sys.executable, '-B', '-c',
            'import macro_project as m,sys; m.MODEL=sys.argv[1]; m.prepare_project(sys.argv[2],sys.argv[3])',
            NAME, str(source), str(work / 'input')], cwd=tools, check=True)
    prepared = json.loads((work / 'input/PROJECT.json').read_bytes())
    key = prepared['material_id']
    require(key != meta['project']['material_id'], 'Material identity collision')
    driver = work / DRIVER
    text = driver.read_text()
    require(text.count('RESEARCH_ID_int64') == 1, 'Expected exactly one identity guard')
    driver.write_text(text.replace('RESEARCH_ID_int64', str(key)+'_int64'))
    # Compile local units in their original order with the unmodified public flags.
    rsp = (bundle / 'native-build/link.rsp').read_text()
    exe = work / 'window'
    for prev, new in [(base,exe), (exchange_row['object'],work/EXCHANGE),
                      (driver_row['object'],driver), ('-J'+str(bundle/'native-build'),'-J'+str(work))]:
        require(rsp.count(str(prev)) == 1, 'Unexpected link recipe')
        rsp = rsp.replace(str(prev), str(new))
    (work / 'link.rsp').write_text(rsp)
    sp.run(['gfortran', '@link.rsp'], cwd=work, check=True)
    binding = dict(physical_operator=NAME, material_id=key, public_material_id=meta['project']['material_id'],
                   origin=meta['host_source_head'], optimization=config['optimization'], driver=digest(driver),
                   exchange=digest(work/EXCHANGE), executable=digest(exe), inputs=prepared['native_input_files'])
    (work / 'binding.json').write_text(json.dumps(binding, indent=2)+'\n')
    return binding


def run_day(work, binding, n, seed):
    native = work / 'input/native-input'
    mat = (native / 'material.bin').read_bytes()
    exe = work / 'window'
    require(digest(exe) == binding['executable'], 'Host changed')
    for name, value in binding['inputs'].items():
        require(digest(native / name) == value, 'Input changed')
    child = work / f'day-{n:04d}'
    child.mkdir()
    target = child / 'candidate.bin'
    start = time.monotonic()
    run = sp.run([str(exe),str(native),str(seed) if seed else '-',str(target),str(binding['material_id']),str(n)],
                 cwd=child, timeout=20, capture_output=True)
    elapsed = time.monotonic() - start
    (child / 'stdout').write_bytes(run.stdout)
    (child / 'stderr').write_bytes(run.stderr)
    require(run.returncode == 0 and elapsed <= 20, f'Day {n} rejected. Inspect {child}')
    initial = Path(str(target)+'-initial.bin')
    require(seed is None or seed.read_bytes() == initial.read_bytes(), 'Restart mismatch')
    old, new = [read_native(f.read_bytes(),mat) for f in (initial,target)]
    require(old['clock'] == n-1 and new['clock'] == n, 'Clock mismatch')
    lines = run.stdout.decode().splitlines()
    def parse(name):
        row, = [l for l in lines if l.split()[:1] == [name]]
        values = list(map(float,row.split()[1:]))
        require(len(values)==13 and all(map(math.isfinite,values)) and values[:2]==[n-1,n], name)
        return values
    v = parse('PROJECT_INVENTORY')
    c = parse('PROJECT_COMPONENTS')
    require(max(abs(a-b) for a,b in zip(v[2:10],old['stocks_cm']+new['stocks_cm'])) <= 1e-10, 'Inventories')
    project.check_components(c[2:12],old['stocks_cm'],new['stocks_cm'],c[-1])
    residual = new['stock_cm'] - old['stock_cm'] - v[10] + v[11]
    require(abs(residual)<=1e-9, 'Water balance')
    splits = [l.split() for l in lines if 'STUDY_SPLIT' in l]
    for j, info in enumerate(splits,1):
        a,b = [Path(str(target)+'.'+side+str(j)).read_bytes() for side in ('pre','post')]
        require(a==b and read_native(a,mat)['clock']==float(info[2]), 'Rollback mismatch')
    row = dict(day=n, initial=digest(initial), final=digest(target), groundwater_cm=new['groundwater_cm'],
               stocks_cm=new['stocks_cm'], stocks_start_cm=old['stocks_cm'], components_cm=c[2:12], residual_cm=residual, splits=len(splits), accepted_intervals=sum(1 for line in lines if line.split()[:1]==['PROJECT_INTERVAL'] and line.split()[4]=='0'), maximum_child_component_residual_cm=c[-1], external_in_cm=v[10], external_out_cm=v[11], elapsed_seconds=elapsed)
    with (work / 'accepted.jsonl').open('a') as f:
        f.write(json.dumps(row, allow_nan=False)+'\n')
    return target


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bundle',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--days',type=int,default=3)
    args = parser.parse_args()
    require(1 <= args.days <= 481, 'Outside the original period')
    bundle = args.bundle.resolve()
    work = project.new_output(args.output,bundle)
    work.mkdir(parents=True)
    binding = build(bundle,work)
    seed = None
    for day in range(1,args.days+1):
        seed = run_day(work,binding,day,seed)
        print(day, digest(seed), flush=True)
