"""Reuse literal accepted19 interfaces/object; no original physics compilation."""
import argparse,json,shutil
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H
from tests.nomacro_science112.custody import Archive
R=Path(__file__).resolve().parents[2]

def prepare(cache):
    assert not git('status','--porcelain') and not list(cache.iterdir())
    actor=git('rev-parse','HEAD').decode().strip()
    pin=json.loads((R/'integration/nomacro-science112/CURRENT_CUSTODY_V1.json').read_bytes())['local112']
    a=Archive(pin);fc=Path(shutil.which('gfortran')).resolve();compiler=H(fc.read_bytes());rows={}
    for opt in ['O0','O2']:
        prefix='local/'+opt+'/build/selected/'
        meta=json.loads(a.read(prefix+'BUILD.json'));assert meta['compiler_sha256']==compiler and meta['optimization']==opt
        path='src/process/mod_dry_canopy_energy19.f90'
        original=git('cat-file','blob',meta['actual_source']+':'+path)
        assert git('cat-file','blob',actor+':'+path)==original
        for name in ['mod_dry_canopy_energy19.mod','mod_dry_canopy_energy19.o']:
            logical=prefix+name;body=a.read(logical);assert H(body)==meta['reused_objects_and_modules'][name]
            p=cache/opt/name;p.parent.mkdir(exist_ok=True);p.write_bytes(body)
            rows[opt+'/'+name]=dict(logical=logical,bytes=len(body),sha256=H(body),original_locator=a.manifest['files'][logical])
    q=dict(status='EXACT_ACCEPTED_CANOPY19_TYPES_AND_OBJECT_RECOVERED_WITH_CURRENT_COMPILER_NO_MODEL_OR_COMPILE',
           actual_source=actor,retained=pin,compiler=dict(path=str(fc),sha256=compiler),materialized=rows,
           original_physics_sources_changed=False,original_physics_compiles=0,model_executions=0)
    (cache/'PREPARED117.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(dict(status=q['status'],files=len(rows),model_executions=0)))
    return q

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);a=p.parse_args();prepare(a.cache)
