"""Whole predecessor source preservation, without replaying a closed owner."""
import argparse,hashlib,json,pathlib,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2];BASE='a1b92baadcd1df91963de3ce7c1afd7aa0061ab0'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return {name:header for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for header,name in [row.split(b'\t',1)]}
def check():
    assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace')
    old,current=tree(BASE),tree('HEAD')
    for path,entry in old.items():assert current.get(path)==entry,('Undeclared old source change',path.decode())
    added=[]
    for path in set(current)-set(old):
        name=path.decode();assert name.startswith(('app/soil_energy28/','tests/nomacro_energy28/','integration/nomacro-energy28/')) or name=='.github/workflows/nomacro-energy28.yml',name
        added.append(name)
    return dict(status='WHOLE_CANONICAL_PREDECESSOR_LITERAL_NEW_EXPLICIT_G0_APPLICATION_ONLY',baseline=BASE,
      actual_head=git('rev-parse','HEAD').decode().strip(),new_paths=sorted(added),old_source_and_science_and_owner_bodies_literal=True,
      old_owner_HEAD_projected=False,old_owner_replayed=False,source_only=True,compiler_executions=0,model_executions=0,
      historical_scientific_equivalence='NOT_QUALIFIED',whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();r=check();a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
