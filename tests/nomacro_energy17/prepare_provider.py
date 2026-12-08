"""Recover compatible original compiler bytes; explicitly new dependency descriptor."""
import argparse,hashlib,importlib.util,json,re,shutil,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
spec=importlib.util.spec_from_file_location('energy17_original_provider',ROOT/'tests/nomacro_energy16/build.py');prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
def prepare(output,opt,energy12):
    output.mkdir(exist_ok=False);z,manifest,prefix,parent,provenance=prior.provider_archive(opt,energy12)
    compiler=Path(shutil.which('gfortran'));assert H(compiler.read_bytes())==parent['identity']['compiler_sha256']
    assert parent['identity']['donor_flags'][0]=='-'+opt
    prefix+='build/';pins={}
    for name in z.namelist():
        if name.startswith(prefix) and name.endswith(('.o','.mod','.a')):
            b=z.read(name);assert H(b)==manifest[name]['sha256'];relative=name.removeprefix(prefix)
            p=output/'provider'/relative;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);pins[relative]=H(b)
    objects=sorted((output/'provider/swap-obj').glob('*.o'));symbols=subprocess.check_output(['nm','-A','--defined-only',*map(str,objects)]).decode()
    mains={line.rsplit(':',1)[0] for line in symbols.splitlines() if re.search(r'\s[Tt]\s+main$',line)};assert len(mains)==1
    result=dict(schema='SWAP5_ENERGY17_DERIVED_PROVIDER_DESCRIPTOR_V1',role='New recovery descriptor, not a projected original BUILD or scientific qualification',actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),optimization=opt,compiler_sha256=H(compiler.read_bytes()),recovered_provider=pins,original_main_excluded=sorted(mains),original_archive_provenance=provenance,original_model_periods_repeated=0,compiler_executions=0)
    (output/'BUILD.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps({k:v for k,v in result.items() if k not in ('recovered_provider','original_main_excluded')}));return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--provider-energy12',action='store_true');a=p.parse_args();prepare(a.output.resolve(),a.opt,a.provider_energy12)
