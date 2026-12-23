"""Read exact original native provider bytes once; no compiler or model call."""
from pathlib import Path
import argparse
import io
import json
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from tests.nomacro_energy25.inspect_retained import archive, DATA, SHA, H
from tests.nomacro_energy25.portable import PINS
from tests.nomacro_science53.audit import UNITS, SOURCE_SHA, disabled_dec, text


def main(output):
    output.mkdir(exist_ok=True)
    assert not list(output.iterdir())
    assert not subprocess.check_output(['git','status','--porcelain'],cwd=ROOT)
    outer = archive()
    rows = []
    for (pin,opt),(aid,expected) in sorted(PINS.items()):
        raw = outer.read('audit/'+aid+'.zip')
        assert H(raw) == expected
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            assert z.testzip() is None
            prefix = 'native/provider/'
            prepared_body = z.read(prefix+'PREPARED.json')
            prepared = json.loads(prepared_body)
            assert prepared['toolchain']['gfortran']['sha256'] == pin
            source_path = 'distribution/SWAP_4.3.1/tools/SWAP/source/SWAP.ZIP'
            source = z.read(prefix+source_path)
            assert H(source) == SOURCE_SHA
            with zipfile.ZipFile(io.BytesIO(source)) as original:
                for unit in UNITS:
                    a = original.read('SWAP/'+unit)
                    b = z.read(prefix+'build/swap-selected/'+unit)
                    expected_source = disabled_dec(a) if unit in ('swap.f90','soilwater.f90') else text(a)
                    assert expected_source == text(b), unit
            names = ['PREPARED.json',source_path]
            names += ['build/swap-selected/'+unit for unit in UNITS]
            names += [name for name in prepared['provider_files'] if name.endswith(('.o','.mod','.a'))]
            root = output/pin/opt/'provider'
            files = {}
            for name in sorted(set(names)):
                body = z.read(prefix+name)
                if name in prepared['provider_files']:
                    assert H(body) == prepared['provider_files'][name], name
                target = root/name
                target.parent.mkdir(parents=True,exist_ok=True)
                target.write_bytes(body)
                files[name] = dict(bytes=len(body),sha256=H(body),original_HTTP_member=prefix+name)
            assert sum(n.startswith('build/swap-obj/') and n.endswith('.o') for n in files) == 63
            receipt = dict(role='Exact original native provider storage view, not a new physics qualification',
                original_data=DATA, original_raw_sha256=SHA,
                original_HTTP_artifact_id=int(aid), original_HTTP_zip_sha256=expected,
                original_compiled_source='9a801a7e0fcb687f9c561612b8551f6c002a53a1',
                compiler_sha256=pin, parent_generated_optimization=opt,
                original_provider_numerical_optimization='O2',
                PREPARED_sha256=H(prepared_body), files=files,
                compiler_executions=0,model_executions=0)
            (root.parent/'CUSTODY.json').write_bytes((json.dumps(receipt,indent=2)+'\n').encode())
            rows.append(dict(compiler_sha256=pin,optimization=opt,
                prefix=f'{output.name}/{pin}/{opt}/provider/',
                original_HTTP_artifact_id=int(aid), files=len(files),
                PREPARED_sha256=H(prepared_body)))
    index = dict(schema='SCIENCE53_EXACT_NATIVE_PROVIDER_VIEWS_V1',
        actual_storage_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),
        original_data=DATA,original_raw_sha256=SHA,contexts=rows,
        compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
    (output/'INDEX.json').write_bytes((json.dumps(index,indent=2)+'\n').encode())
    print('EXACT_ORIGINAL_NATIVE_PROVIDER_VIEWS_READBACK_PASS',len(rows),'contexts, no executions')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,required=True)
    main(p.parse_args().output)
