"""Selected native microscopic/oxygen protocol, with exact original providers."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
# Pure archive extractor only. Never invoke the closed Science53 boundary/main.
from tests.nomacro_science53.portable import prepare, DATA, SHA
from tests.nomacro_science54.newton import run

BASE='5ca5a454483a906f0616bac389a0f50e91895a28'
H=lambda b:hashlib.sha256(b).hexdigest()


def source():
    def git(*args):
        return subprocess.check_output(['git',*args],cwd=ROOT)
    assert not git('status','--porcelain')
    actual=git('rev-parse','HEAD').decode().strip()
    changed=git('diff','--name-status',BASE,actual).decode().splitlines()
    names=[]
    for row in changed:
        status,name=row.split('\t')
        assert status=='A' and (name.startswith(('tests/nomacro_science54/','integration/nomacro-science54/')) or name=='.github/workflows/nomacro-science54.yml'),row
        names.append(name)
    assert names
    assert git('rev-parse',BASE+':src')==git('rev-parse',actual+':src')
    return dict(actual_source=actual,baseline=BASE,all_old_paths_literal=True,
                original_B1_default_unchanged=True,source_files=names,
                whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED')


def main(output,opt):
    boundary=source()
    output.mkdir(exist_ok=False)
    pin=H(Path(shutil.which('gfortran')).read_bytes())
    assert pin in ('863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6',
                   '3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e')
    report=dict(**boundary,compiler_sha256=pin,optimization=opt,
                original_provider_data=DATA,original_provider_sha256=SHA,
                selection_sha256=H((ROOT/'tests/nomacro_science54/NATIVE_SELECTION_V1.json').read_bytes()))
    (output/'SOURCE.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    for name in boundary['source_files']:
        p=output/'SOURCE_SNAPSHOT'/name;p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(subprocess.check_output(['git','show',boundary['actual_source']+':'+name],cwd=ROOT))
    provider=prepare(output/'retained',opt,pin)
    run(provider,output/'composition',retry=True,opt=opt)
    result=json.loads((output/'composition/RESULT.json').read_bytes())
    assert result['clean_direct_origin_observed_image_exact']
    assert result['retry_and_clean_direct_observed_image_exact']
    assert result['compiler_executions']==3 and result['accepted_model_intervals']==0
    result.update(status='NATIVE_ORIGINAL_MICRO_OXYGEN_LOCAL_PROTOCOL_OBSERVED_INDEPENDENT_READER_PENDING',
                  original_provider_data=DATA,optimization=opt,canonical_admitted=False,
                  public_guard_qualified=False,whole_private_rollback_qualified=False)
    (output/'RESULT.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
    print(result['status'],opt,'compile/link=3, real Newton calls=3, accepted intervals=0')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--opt',choices=['O0','O2'],required=True)
    a=p.parse_args();main(a.output,a.opt)
