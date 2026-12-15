"""Build a new authentic original closure from unchanged23 objects and two actual compiles."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import time

R=Path(__file__).resolve().parents[2]
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
CHANGED={'src/legacy/b1_10_port/headcalc.f90','src/adapter/mod_b110_production_soil_water_task2.f90'}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--baseline',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    prior=json.loads(a.baseline.read_text());out=a.output.resolve();out.mkdir(exist_ok=False)
    assert prior['status']=='EXISTING_TYPED_SERVICE_COMPILES_WITH_REAL_ORIGINAL_MODULES_NO_MODEL_CLAIM'
    fc=shutil.which('gfortran');assert H(fc)==prior['compiler_sha256']
    assert subprocess.check_output([fc,'--version']).decode()==prior['compiler_version']
    assert {row['source'] for row in prior['events'] if H(R/row['source'])!=row['source_sha256']}==CHANGED
    assert all(H(row['object'])==row['object_sha256'] for row in prior['events'])
    for row in prior['events']:
        if row['source'] not in CHANGED:
            assert 'use mod_b110_production_soil_water_task2' not in (R/row['source']).read_text().lower()
    assert all(H(row['path'])==row['sha256'] for row in prior['external_module_bindings'].values())
    flags=[v for v in prior['flags'] if not v.startswith(('-J','-I'))]
    flags+=['-J'+str(out),'-I'+str(out),*[v for v in prior['flags'] if v.startswith('-I') and Path(v[2:]).resolve()!=a.baseline.parent.resolve()]]
    copied={m.name:H(m) for m in a.baseline.parent.glob('*.mod')}
    for name in copied:shutil.copyfile(a.baseline.parent/name,out/name)
    record={**prior,'source_head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),
        'flags':flags,'events':[],'status':'COMPILING','retained_actual_baseline':str(a.baseline.resolve()),
        'retained_actual_baseline_sha256':H(a.baseline),'copied_baseline_module_images':copied,
        'new_compiler_calls':0,'verified_unchanged_source_object_compiles_avoided':23}
    def save():(out/'ORIGINAL_TYPED_CLOSURE.json').write_text(json.dumps(record,indent=2)+'\n')
    save()
    for row in prior['events']:
        obj=out/Path(row['object']).name;source=R/row['source']
        event={'source':row['source'],'source_sha256':H(source),'object':str(obj),'original_actual_compilation':row}
        tick=time.monotonic()
        if row['source'] in CHANGED:
            command=[fc,*flags,'-c',str(source),'-o',str(obj)];q=subprocess.run(command,cwd=out,capture_output=True,timeout=60)
            event.update(compiler_invoked=True,argv=command,returncode=q.returncode,stdout=q.stdout.decode(errors='replace'),stderr=q.stderr.decode(errors='replace'))
            record['new_compiler_calls']+=1
        else:
            shutil.copyfile(row['object'],obj);event.update(compiler_invoked=False,returncode=0)
        event.update(seconds=time.monotonic()-tick,object_sha256=H(obj) if obj.exists() else None)
        record['events'].append(event);save();assert event['returncode']==0,event
    record['actual_module_images']={m.name:H(m) for m in out.glob('*.mod')}
    record['status']='EXISTING_TYPED_SERVICE_COMPILES_WITH_REAL_ORIGINAL_MODULES_NO_MODEL_CLAIM';save()
    print(record['optimization'],record['new_compiler_calls'],'actual compiles;23 unchanged compiles avoided')

if __name__=='__main__':main()
