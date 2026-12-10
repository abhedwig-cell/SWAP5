"""One selected real original refusal/repair composition, exact native providers."""
from pathlib import Path
import argparse
import hashlib
import io
import json
import shutil
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from tests.nomacro_science53.audit import boundary
from tests.nomacro_science53.newton import run

DATA = '640cac33aae5aa543edebf39a6e396c4457535c0'
PATH = 'integration/nomacro-science53/RAW/SCIENCE53_NATIVE_PROVIDERS_RAW_V1.zip'
SHA = '0d5cc1c601838e651a3db26910d07dd296f1b9afafb3287a14528f54cc45c1a8'
H = lambda b:hashlib.sha256(b).hexdigest()


def prepare(output,opt,compiler_pin):
    raw = subprocess.check_output(['git','show',DATA+':'+PATH],cwd=ROOT)
    assert H(raw) == SHA
    output.mkdir(exist_ok=False)
    prefix = f'science53-original-native-provider-views-v1/{compiler_pin}/{opt}/'
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None
        m = json.loads(z.read('MANIFEST.json'))['files']
        selected = {n:p for n,p in m.items() if n.startswith(prefix)}
        assert len(selected)>200
        for name,pin in selected.items():
            body = z.read(pin['member'])
            assert len(body) == pin['bytes'] and H(body) == pin['sha256']
            relative = Path(name.removeprefix(prefix))
            assert not relative.is_absolute() and '..' not in relative.parts
            p = output/relative
            p.parent.mkdir(parents=True,exist_ok=True)
            p.write_bytes(body)
    custody = json.loads((output/'CUSTODY.json').read_bytes())
    assert custody['compiler_sha256'] == compiler_pin
    assert custody['parent_generated_optimization'] == opt
    return output/'provider'


def main(output,opt):
    scope = boundary()
    output.mkdir(exist_ok=False)
    compiler_pin = H(Path(shutil.which('gfortran')).read_bytes())
    report = dict(actual_source=scope['actual_head'],boundary=scope,
        compiler_sha256=compiler_pin,optimization=opt,
        selection_sha256=H((ROOT/'tests/nomacro_science53/NATIVE_SELECTION_PROSPECTIVE_V1.json').read_bytes()),
        original_provider_data=DATA,original_provider_sha256=SHA)
    (output/'SOURCE.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    snapshot = output/'SOURCE_SNAPSHOT'
    names = subprocess.check_output(['git','diff','--name-only',scope['baseline'],'HEAD'],cwd=ROOT).decode().splitlines()
    for name in names:
        p = snapshot/name
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(subprocess.check_output(['git','show','HEAD:'+name],cwd=ROOT))
    provider = prepare(output/'retained',opt,compiler_pin)
    run(provider,output/'composition',opt,guard=True)
    result = json.loads((output/'composition/RESULT.json').read_bytes())
    assert result['root_guard']['status'] == 'REAL_REFUSAL_REVALIDATION_AND_CLEAN_DIRECT_RETRY_EXACT'
    assert result['compiler_executions'] == 4
    result.update(status='NATIVE_BOUNDED_ORIGINAL_FEDDES_ROOT_REVALIDATION_AND_DIRECT_RETRY_PASS',
                  original_provider_data=DATA,optimization=opt,
                  whole_private_rollback_qualified=False,canonical_admitted=False)
    (output/'RESULT.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
    print(result['status'],opt,'compiler=4, model-days=0')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--opt',choices=['O0','O2'],required=True)
    a = p.parse_args()
    main(a.output,a.opt)
