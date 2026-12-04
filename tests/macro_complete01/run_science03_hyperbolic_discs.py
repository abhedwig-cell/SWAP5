"""Tiny arithmetic helper closure against current native reference worker."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'native-hyperbolic'
def run(opt):
    owner=json.loads((RAW/f'{opt}-result.json').read_text());worker=Path(owner['executable']).parent
    dest=RAW/('helpers-'+opt);dest.mkdir(exist_ok=True)
    source=REPO/'tests/macro_complete01/science03_hyperbolic_probe.f90';snapshot=worker/source.name;snapshot.write_bytes(source.read_bytes())
    obj=worker/(source.stem+'.o');exe=worker/'hyperbolic-discs.exe'
    args=owner['fresh_objects'][0]['compile']['argv'];flags=args[1:args.index('-c')]
    result=dict(source=str(snapshot),source_sha256=sha(snapshot),compiler_sha256=sha(COMPILER),dependencies=[])
    for suffix in ('mod_macropore_reference_disc.f90','mod_macropore_reference_hyperbolic.f90'):
        row=next(e for e in owner['fresh_objects'] if e['source'].endswith(suffix));assert sha(row['source'])==row['source_sha256'] and sha(row['object'])==row['object_sha256'];result['dependencies'].append(row)
    result['compile']=command([COMPILER,*flags,'-c',snapshot,'-o',obj],worker);(dest/'partial-result.json').write_text(json.dumps(result,indent=2)+'\n');assert result['compile']['returncode']==0,result
    result.update(object=str(obj),object_sha256=sha(obj))
    result['link']=command([COMPILER,*flags,*[e['object'] for e in result['dependencies']],obj,'-o',exe],worker);assert result['link']['returncode']==0,result
    result.update(executable=str(exe),executable_sha256=sha(exe));result['run']=command([exe],dest);assert result['run']['returncode']==0 and result['run']['seconds']<20,result
    (dest/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(result['run']['stdout'])
if __name__=='__main__':run(sys.argv[1])
