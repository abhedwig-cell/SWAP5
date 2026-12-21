"""Bind actual fresh candidate build artifacts; does not grant scientific acceptance."""
import argparse,hashlib,json,subprocess
from pathlib import Path
R=Path(__file__).resolve().parents[2]
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for key in ('provider','bundle','old-bindings','old-probe','seed','output'):p.add_argument('--'+key,type=Path,required=True)
 a=p.parse_args();assert not a.output.exists()
 old=json.loads(a.old_bindings.read_text());meta=json.loads((a.bundle/'BUILD.json').read_text())
 assert meta['identity']['private_process_state10']['policy']=='compact-module-state-v2'
 files={}
 def add(path,prior=False):
  path=path.resolve();digest=H(path)
  if prior:assert old['files'][str(path)]==digest,('original provider changed',str(path))
  files[str(path)]=digest
 add(a.bundle/'BUILD.json')
 for name,digest in meta['identity']['donor_generated'].items():
  assert H(a.bundle/name)==digest;add(a.bundle/name)
 for directory in (a.provider/'build/swap-obj',a.provider/'build/ttutil-obj',a.bundle):
  for pattern in (('*.mod',)if directory==a.provider/'build/ttutil-obj'else('*.o','*.mod')):
   for path in directory.glob(pattern):
    if directory!=a.bundle and(a.bundle/path.name).exists():continue
    add(path,prior=directory!=a.bundle)
 add(a.provider/'build/ttutil-obj/libttutil.a',prior=True)
 add(a.seed);transform=a.seed.with_suffix('.TRANSFORM16.json');add(transform)
 add(a.old_bindings);add(a.old_probe/'PROBE16.json')
 proof=json.loads(transform.read_text())
 assert proof['new_BUILD_sha256']==H(a.bundle/'BUILD.json')and proof['output_sha256']==H(a.seed)
 assert proof['old_bindings_sha256']==H(a.old_bindings)and proof['old_probe_sha256']==H(a.old_probe/'PROBE16.json')
 result=dict(authority=dict(role='ACTUAL_COMPILED_CANDIDATE_ARTIFACT_BINDINGS_NOT_PRIOR_ACCEPTANCE',source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),BUILD_sha256=H(a.bundle/'BUILD.json'),original_provider_authority=old['authority'],no_compiler_or_model_execution_by_binder=True,scientific_admission=False),files=files,representation_seed_lineage=dict(old_bindings=str(a.old_bindings.resolve()),old_probe=str((a.old_probe/'PROBE16.json').resolve()),transformation=str(transform.resolve())))
 a.output.write_text(json.dumps(result,indent=2)+'\n');print(result['authority']['role'])
if __name__=='__main__':main()
