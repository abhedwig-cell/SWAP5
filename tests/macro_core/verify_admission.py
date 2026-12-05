"""Independent bounded macro owner; never project HEAD into a closed predecessor."""
import argparse,hashlib,io,json,re,subprocess,sys,zipfile
from pathlib import Path
from run import ROOT
from verify_macro_science_archive import verify as science

PARENT='b49a8b625dc8ab253fcec9369ceaba0695f602cd'
SEALED='6e8e508136d9042ccd81668595a938dd66aaadd7'
SOURCE_TREE='9e246577a1246a7d97f18cefd06d4b7f48cea169'
DATA='13506ab15ea57e93a3ca6bb0583559878d71122c'
SELF='tests/macro_core/verify_admission.py'
FCI='.github/workflows/fci-canonical.yml'
PREFIX='integration/macro-core-priority04/'
ARCHIVE='PRIORITY04_HYDRAULIC_WALL_PORTABLE_OWNER_EVIDENCE.zip'
ARCHIVE_SHA='0c61dd8ed0d5a5a55d760daefba07bca7d0ff9c8ebc4c965f29d3c04e281cc51'
HOOK='''          if [[ -f tests/macro_core/verify_admission.py ]]; then
            # Separate bounded optional-core authority; closed nonmacro proof is not rebound.
            python3 -B tests/macro_core/verify_admission.py --output "$RUNNER_TEMP/modular-feedback/macro-core-admission"
          el'''
OLD='          if [[ -f tests/hupsel51/verify_successor.py ]]; then'
ARTIFACT='            ${{ runner.temp }}/modular-feedback/macro-core-admission/**\n'
METADATA={PREFIX+n for n in ('STATUS.json','CANONICAL_ADMISSION_RECEIPT.json','PR1855_CI_CUSTODY.json','ADMISSION_RECOVERY.md')}
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def blob(ref,path):return git('cat-file','blob',ref+':'+path)
def tree(ref):
 return {name.decode():header.decode().split() for entry in git('ls-tree','-r','-z',ref).split(b'\0')if entry for header,name in [entry.split(b'\t',1)]}
def validate_tree(current,sealed,parent):
 assert set(current)-METADATA==set(sealed)-METADATA,'Unreviewed source/evidence path'
 for path in current:
  if path not in METADATA|{SELF}:assert current[path]==sealed[path],'Changed sealed dependency: '+path
 for path in parent:
  if path.startswith(('src/',PREFIX,'tests/macro_core/'))or path in (FCI,'.github/workflows/optional-macro-core-portable.yml'):continue
  assert current.get(path)==parent[path],'Changed canonical predecessor authority: '+path
 assert all(p.startswith(('src/',PREFIX,'tests/macro_core/'))or p in (FCI,'.github/workflows/optional-macro-core-portable.yml')for p in set(current)-set(parent))

def source():
 assert SEALED!='0'*40 and len(DATA)==40
 before=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all'),'Dirty candidate'
 git('merge-base','--is-ancestor',PARENT,'HEAD');git('merge-base','--is-ancestor',SEALED,'HEAD')
 current,frozen,parent=tree('HEAD'),tree(SEALED),tree(PARENT);validate_tree(current,frozen,parent)
 assert git('rev-parse','HEAD:src').decode().strip()==SOURCE_TREE
 pattern=br"(?m)^SEALED='[0-9a-f]{40}'$"
 a,n=re.subn(pattern,b"SEALED='ACTUAL_ANCHOR'",blob('HEAD',SELF));b,m=re.subn(pattern,b"SEALED='ACTUAL_ANCHOR'",blob(SEALED,SELF));assert n==m==1 and a==b,'Changed owner body'
 actual=blob('HEAD',FCI).decode();old=blob(PARENT,FCI).decode();assert actual.count(HOOK)==1 and actual.count(ARTIFACT)==1 and actual.replace(HOOK,'          ',1).replace(ARTIFACT,'',1)==old,'Changed historical F-CI body'
 # These are actual producer dependency objects, not a mutable PASS summary.
 portable=json.loads(blob(SEALED,PREFIX+'PORTABLE_OWNER_RESULT.json'))
 pins=portable['current_relevant_dependency_identity'];assert pins['all_exact']
 for path,oid in pins['objects'].items():
  assert git('rev-parse','HEAD:'+path).decode().strip()==oid==git('rev-parse',pins['ci_source']+':'+path).decode().strip(),path
 return dict(actual_head=before,actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),source_anchor=SEALED,production_source_tree=SOURCE_TREE,canonical_parent=PARENT,
             exact_portable_dependencies=len(pins['objects']),predecessor_authority_preserved=True,closed_nonmacro_current_source_claim=False,source_or_HEAD_projected=False)

def portable(out):
 raw=blob(DATA,'integration/macro-complete01/'+ARCHIVE);assert H(raw)==ARCHIVE_SHA
 recovered={}
 with zipfile.ZipFile(io.BytesIO(raw))as z:
  assert z.testzip()is None
  m=json.loads(z.read('manifest.json'));seen=set()
  for row in m['files']:
   body=z.read(row['member']);assert len(body)==row['bytes']and H(body)==row['sha256'];seen.add(row['member'])
   if row['path'].startswith('raw/')and row['path'].endswith(('/artifact.zip','/selection.json')):
    relative=Path(row['path'][4:]);assert not relative.is_absolute()and '..'not in relative.parts
    target=out/'artifacts'/relative;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(body);recovered[row['path']]=target
 manifest=recovered['raw/portable-owner-ci-ubuntu-322/selection.json'];selection=json.loads(manifest.read_text())
 assert selection['source_head']=='1d204395138542a8cb1a8b7c441dc249ceecac8f'and selection['run_id']==47470933361 and selection['canonical_owners']
 command=[sys.executable,'-B',str(ROOT/'tests/macro_core/verify_portable_ci.py'),'--raw',str(out/'artifacts'),'--manifest',str(manifest),'--output',str(out/'portable-read')]
 p=subprocess.run(command,cwd=ROOT,capture_output=True,text=True,timeout=60)
 (out/'portable.stdout').write_text(p.stdout);(out/'portable.stderr').write_text(p.stderr);assert p.returncode==0,p.stderr
 result=json.loads((out/'portable-read/result.json').read_text());assert result['complete']and set(result['hosts'])=={'ubuntu','windows'}
 assert all(x['affected_canonical_owner_gates_verified']for x in result['hosts'].values())
 return result

def tree_controls():
 current,frozen,parent=tree('HEAD'),tree(SEALED),tree(PARENT);refused=[]
 for path in ('src/legacy/b1_10_port/headcalc.f90','tests/macro_core/verify_portable_ci.py',FCI,'tests/nomacro_drainage/mean7_constituents61_verify.py'):
  altered=dict(current);altered[path]=['100644','blob','0'*40]
  try:validate_tree(altered,frozen,parent)
  except AssertionError:refused.append(path)
  else:raise AssertionError('Accepted changed source/authority '+path)
 return dict(role='Source-tree validator controls, not Fortran model trials',refused=refused)

def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();out=a.output.resolve()
 assert out!=ROOT and ROOT not in out.parents;out.mkdir(parents=True,exist_ok=False)
 current=source();spec=json.loads(blob(SEALED,PREFIX+'ADMISSION_INPUTS.json'));field=science(spec,True);hosts=portable(out);controls=tree_controls()
 assert len(field['data_validator_refusals'])==9 and field['all_480_daily_native_sets_O0_O2_exact']and field['complete']
 assert source()==current
 result=dict(status='BOUNDED_OPTIONAL_MACRO_CORE_CURRENT_SOURCE_AND_INDEPENDENT_IMMUTABLE_SCIENCE_PASS',actual_current_source=current,field=field,portable=hosts,source_validator_controls=controls,
             compiler_executions=0,model_executions=0,numerical_guards_changed=False,canonical_admitted=False,full_macro_goal_achieved=False,
             closed_nonmacro_predecessors='Preserved at their original source identities; no automatic current-whole-source inheritance',extended_historical_scientific_equivalence='NOT_QUALIFIED')
 (out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
