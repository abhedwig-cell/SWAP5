"""Recover exact original input bytes; no scientific input synthesis."""
from pathlib import Path
import argparse,hashlib,io,json,subprocess,zipfile
R=Path(__file__).resolve().parents[2]
PREFIX='research/nomacro-audit-response-spatial01/evidence/A_G_RAW_V1'
EXPECTED='8036d6d21cd8ebe41dc20d4ee585855352cdeb42f69a8388233344ec92f2f799'
SHA=lambda b:hashlib.sha256(b).hexdigest()


def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    git=lambda *v:subprocess.check_output(['git','-c','gc.auto=0','-c','maintenance.auto=false',*v],cwd=R)
    head=git('rev-parse','HEAD').decode().strip();raw=git('show','HEAD:'+PREFIX+'.zip')
    index=json.loads(git('show','HEAD:'+PREFIX+'.index.json'))
    assert SHA(raw)==index['sha256']==EXPECTED
    a.output.mkdir();manifest=dict(actual_observer_source=head,original_raw_sha256=EXPECTED,actual_inputs={},compiler_executions=0,model_executions=0)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None and sorted(z.namelist())==sorted(index['members'])
        for factor in [1,2,4]:
            prefix=f'block-B-v2/grass-g{factor}-input/'
            actual={}
            for name in z.namelist():
                if not name.startswith(prefix):continue
                relative=name[len(prefix):];assert relative and not Path(relative).is_absolute() and '..' not in Path(relative).parts
                data=z.read(name);expected=index['members'][name]
                assert SHA(data)==expected['sha256'] and len(data)==expected['bytes']
                target=a.output/f'grid{factor}'/relative;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data);actual[relative]=SHA(data)
            assert len(actual)==10
            manifest['actual_inputs'][str(factor)]=actual
    (a.output/'RESTORATION.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print('THREE_EXACT_ORIGINAL_GRASS_INPUT_GRIDS_RESTORED_NO_MODELS')

if __name__=='__main__':main()
