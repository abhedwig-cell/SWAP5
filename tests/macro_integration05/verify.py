"""Joint current composition owner: literal predecessor preservation, genuine HEAD."""
import argparse,hashlib,json,re,subprocess,sys
from pathlib import Path
from evidence import read,H,ROOT,git
sys.path[:0]=[str(ROOT/'tests/macro_core'),str(ROOT/'tests/nomacro_drainage')]
from verify_macro_science_archive import verify as field_science
from verify_admission import portable as inherited_core_portable
from implicit_ria12_source_text import attributes,indexed_text
from ci_checkout_scope07_inherited_custody import original_git_payload
from closed_default_calendar_source_custody import actual_eol_inventory
from explicit_bottom9_analytical_inherited_custody import tracked_working_files
from ria12_active_mean_limits_working_files import observe as working_metadata

PARENT='5b28544af10acfa9f23a49ccc7fb0140bef78821'
SEALED='f7fcf3c4dcc9f3f653f5e44aadbb417473da920d'
SRC='9e246577a1246a7d97f18cefd06d4b7f48cea169'
SELF='tests/macro_integration05/verify.py'
PREFIX='integration/macro-integration05/'
FCI='.github/workflows/fci-canonical.yml'
PORTABLE='.github/workflows/macro-integration05.yml'
RAW_SHA='8cc6f9a8a6b79f9ee9fb7be2629c0918d61671f64d4193221eb86df43c97dac2'
METADATA={PREFIX+p for p in ('CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json','RECOVERY.md')}
HOOK='''          if [[ -f tests/macro_integration05/verify.py ]]; then
            mkdir -p "$RUNNER_TEMP/modular-feedback"
            python3 -B tests/macro_integration05/verify.py --output "$RUNNER_TEMP/modular-feedback/macro-integration05-read" > "$RUNNER_TEMP/modular-feedback/macro-integration05-admission.json"
          el'''
ARTIFACT='            ${{ runner.temp }}/modular-feedback/macro-integration05-admission.json\n'

def blob(ref,path):return git('cat-file','blob',ref+':'+path)
def tree(ref):
 return {name.decode():header.decode().split()for entry in git('ls-tree','-r','-z',ref).split(b'\0')if entry for header,name in [entry.split(b'\t',1)]}

def validate_tree(current,sealed,parent):
 assert set(current)-METADATA==set(sealed)-METADATA,'Unreviewed source/evidence path'
 for p in current:
  if p not in METADATA|{SELF}:assert current[p]==sealed[p],'Changed sealed dependency: '+p
 for p,row in parent.items():
  if p!=FCI:assert current.get(p)==row,'Changed admitted predecessor dependency: '+p
 assert all(p.startswith(('tests/macro_integration05/',PREFIX))or p==PORTABLE for p in set(current)-set(parent))

def source():
 assert SEALED!='0'*40 and re.fullmatch('[0-9a-f]{40}',SEALED)
 assert not git('status','--porcelain=v1','--untracked-files=all'),'Dirty candidate'
 assert not git('for-each-ref','--format=%(refname)','refs/replace'),'Replacement source namespace'
 git('merge-base','--is-ancestor',PARENT,'HEAD');git('merge-base','--is-ancestor',SEALED,'HEAD')
 current,frozen,parent=tree('HEAD'),tree(SEALED),tree(PARENT);validate_tree(current,frozen,parent)
 assert git('rev-parse','HEAD:src').decode().strip()==SRC
 pattern=br"(?m)^SEALED='[0-9a-f]{40}'$"
 a,n=re.subn(pattern,b"SEALED='ACTUAL_ANCHOR'",blob('HEAD',SELF));b,m=re.subn(pattern,b"SEALED='ACTUAL_ANCHOR'",blob(SEALED,SELF));assert n==m==1 and a==b,'Changed owner body'
 after=blob('HEAD',FCI).decode();prior=blob(PARENT,FCI).decode()
 assert after.count(HOOK)==after.count(ARTIFACT)==1 and after.replace(HOOK,'          ',1).replace(ARTIFACT,'',1)==prior,'Changed old FCI dispatch/body'
 # Read materialized working bytes independently of Git's stat cache. A sparse
 # absent file is evidence only through its actual immutable Git object.
 pending=[];observed=0;tracked=tracked_working_files();assert tracked.keys()==current.keys()
 present,metadata=working_metadata(ROOT,tracked)
 for path,(mode,kind,digest)in current.items():
  assert mode!='120000'and kind=='blob'and tracked[path][1:]==(mode,digest)
  p=ROOT/path
  if not present[path]:continue
  raw=p.read_bytes();observed+=1
  if hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()!=digest:pending.append((path,digest,H(raw)))
 attrs,attribute_commands=attributes(ROOT,[p for p,_,_ in pending]);unusual=[]
 for p,oid,h in pending:
  raw=(ROOT/p).read_bytes();assert H(raw)==h
  if not indexed_text(raw,p,oid,attrs[p]):unusual.append((p,oid,h))
 eols,eol_commands=actual_eol_inventory([p for p,_,_ in unusual])
 for p,oid,h in unusual:
  raw=(ROOT/p).read_bytes();assert H(raw)==h;original_git_payload(raw,p,oid,eols)
 return dict(actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),source_anchor=SEALED,canonical_parent=PARENT,production_SRC=SRC,materialized_files_read=observed,actual_working_metadata=metadata,all_predecessor_dependencies_and_owner_bodies_exact=True,source_or_HEAD_projected=False)

def controls():
 current,frozen,parent=tree('HEAD'),tree(SEALED),tree(PARENT);refused=[]
 for path in ('src/legacy/b1_10_port/headcalc.f90','app/hybrid_water/daily_host.py','tests/nomacro_drainage/mean7_snow_boundary69_verify.py','tests/macro_core/verify_admission.py',FCI,'tests/macro_integration05/evidence.py'):
  bad=dict(current);bad[path]=['100644','blob','0'*40]
  try:validate_tree(bad,frozen,parent)
  except AssertionError:refused.append(path)
  else:raise AssertionError('Changed source admitted: '+path)
 return dict(role='Source validator controls, not model trials',refused=refused)

def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args();current=source()
 out=args.output.resolve();assert ROOT not in out.parents and out!=ROOT;out.mkdir(parents=True,exist_ok=False)
 raw=blob('HEAD',PREFIX+'CANDIDATE_NATIVE_RAW_V1.zip');assert H(raw)==RAW_SHA
 native=read(raw,True)
 field=field_science(json.loads(blob('HEAD','integration/macro-core-priority04/ADMISSION_INPUTS.json')),True)
 assert field['complete']and field['actual_compiled_production_units_matched_current_source']==284
 assert field['all_480_daily_native_sets_O0_O2_exact']and len(field['data_validator_refusals'])==9
 # Original v5 preferential input, exchange, strict nonlinear rejection,
 # rollback/direct retry, wet/dry, drainage and bootstrap retain their actual
 # dual-host source/build/native evidence. Invoke its independent byte reader,
 # never the old whole-source owner on a projected predecessor HEAD.
 inherited=inherited_core_portable(out)
 assert inherited['complete']and set(inherited['hosts'])=={'ubuntu','windows'}
 assert source()==current
 print(json.dumps(dict(status='BOUNDED_CURRENT_OPTIONAL_MACRO_COMPOSITION_AND_NAMED_SWMACRO0_PRESERVATION_PASS',current_source=current,native=native,field=field,inherited_dual_host_v5_processes_and_actual_rollback=inherited,source_controls=controls(),model_executions=0,compiler_executions=0,canonical_admitted=False,MACRO_CORE_READY=True,MACRO_INTEGRATED_READY=False,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,MACRO_SCIENTIFIC_EQUIVALENCE='NOT_QUALIFIED',scope='Joint current source/evidence owner; actual admission and portable executions have separate receipts. No predecessor HEAD projection or full historical equivalence.'),indent=2))
if __name__=='__main__':main()
