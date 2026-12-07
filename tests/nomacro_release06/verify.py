"""Current release06 source and evidence owner; never project an old owner HEAD."""
import argparse,hashlib,importlib.util,io,json,re,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
PARENT='1efcbdac76287ab4f680b3b2e4e3211af7e57b49'
PARENT_PROOF='3e01601bf3af7cc96db49d91876a5edc426bc7b0'
SEALED='9ef76d286d5b4c0db3e2e9f078b3debe4bc019aa'
DATA='67d72a20d875e98b2c3c527f0d6a59cd24f36e37'
PACKAGE_SOURCE='820f3192bf5712bc3cfd5863357d44f4910d2daf'
PREFIX='integration/f-ci/nomacro-complete01/'
SELF='tests/nomacro_release06/verify.py'
FCI='.github/workflows/fci-canonical.yml'
MC_HOOKS={
 '.github/workflows/mc-sol01-column-input.yml':'''          if [[ -f tests/nomacro_release06/verify.py ]]; then
            python -B tests/nomacro_release06/mc_controls.py --report "$RUNNER_TEMP/solute-column/qualification/release06-controls.json"
            python -B tests/nomacro_release06/verify.py --output "$RUNNER_TEMP/release06-mc-column-read" > "$RUNNER_TEMP/solute-column/qualification/release06-admission.json"
          el''',
 '.github/workflows/mc-sol01-swp-reader.yml':'''          if [[ -f tests/nomacro_release06/verify.py ]]; then
            python -B tests/nomacro_release06/mc_controls.py --report "$RUNNER_TEMP/swp-reader/column/release06-controls.json"
            python -B tests/nomacro_release06/verify.py --output "$RUNNER_TEMP/release06-mc-swp-read" > "$RUNNER_TEMP/swp-reader/column/release06-admission.json"
          el'''}
METADATA={PREFIX+name for name in ['RELEASE06_STATUS.json','RELEASE06_CANONICAL_ADMISSION_RECEIPT_V1.json','RELEASE06_RECOVERY.md']}
PARENT_METADATA={'integration/macro-integration05/'+name for name in ['CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json','RECOVERY.md']}
HOOK='''          if [[ -f tests/nomacro_release06/verify.py ]]; then
            mkdir -p "$RUNNER_TEMP/modular-feedback"
            python3 -B tests/nomacro_release06/verify.py --output "$RUNNER_TEMP/modular-feedback/nomacro-release06-read" > "$RUNNER_TEMP/modular-feedback/nomacro-release06-admission.json"
          el'''
ARTIFACT='            ${{ runner.temp }}/modular-feedback/nomacro-release06-admission.json\n'
GUARD="        # Original read_solute_cde reads SWBR only for SWSOLU=1. A water\n        # project need not declare this inactive chemical-reservoir selector.\n        # Keep explicit values and every active-constituent check unchanged.\n        if key=='SWBR' and not project.solute and not project.age and not re.search(r'(?mi)^\\s*SWBR\\s*=',text):continue\n"
H=lambda body:hashlib.sha256(body).hexdigest()
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
def blob(ref,path):return git('cat-file','blob',ref+':'+path)
def tree(ref):return {name.decode():header.decode().split() for entry in git('ls-tree','-r','-z',ref).split(b'\0') if entry for header,name in [entry.split(b'\t',1)]}
def normalize(body):
 result,count=re.subn(br"(?m)^SEALED='[0-9a-f]{40}'$",b"SEALED='ACTUAL_ANCHOR'",body);assert count==1;return result

def validate_tree(current,sealed,parent):
 assert set(current)-METADATA==set(sealed)-METADATA,'Unreviewed source/evidence path'
 for path,row in current.items():
  if path not in METADATA|{SELF}:assert row==sealed[path],'Changed sealed dependency: '+path
 for path,row in parent.items():
  if path not in {FCI,'app/hybrid_water/original_output.py',*MC_HOOKS}:assert current.get(path)==row,'Changed admitted predecessor dependency: '+path
 for path in set(current)-set(parent):
  assert path.startswith((PREFIX+'RELEASE06_',PREFIX+'release06-package-v1/','tests/nomacro_release06/')) or path in {'tests/nomacro_drainage/original_output_inactive_selector06.py','tests/nomacro_drainage/practical_release06_archive.py','tools/solute/assess_practical_release06.py','tools/solute/qualify_practical_release06.py','tools/solute/run_original_project.py','docs/science/RELEASE06_PRACTICAL_USER_ROUTE.md','.github/workflows/nomacro-practical-release06.yml'},'Unreviewed new path: '+path

def validate_mc_workflow(path,after,prior):
 hook=MC_HOOKS[path]
 assert after.count(hook)==1 and after.replace(hook,'          ',1)==prior,'Changed existing MC scientific tests or legacy authority body: '+path

def source():
 assert SEALED!='0'*40 and re.fullmatch('[0-9a-f]{40}',SEALED)
 assert not git('status','--porcelain=v1','--untracked-files=all'),'Dirty candidate'
 assert not git('for-each-ref','--format=%(refname)','refs/replace'),'Replacement source namespace'
 git('merge-base','--is-ancestor',PARENT,'HEAD');git('merge-base','--is-ancestor',SEALED,'HEAD')
 current,sealed,parent=tree('HEAD'),tree(SEALED),tree(PARENT);validate_tree(current,sealed,parent)
 assert normalize(blob('HEAD',SELF))==normalize(blob(SEALED,SELF)),'Changed owner body'
 assert git('rev-parse','HEAD:src').strip()==git('rev-parse',PARENT+':src').strip()
 actual=blob('HEAD','app/hybrid_water/original_output.py').decode();before=blob(PARENT,'app/hybrid_water/original_output.py').decode()
 assert actual.count(GUARD)==1 and actual.replace(GUARD,'',1)==before,'Unreviewed physical adapter change'
 assert actual.index('if project.macro or not project.input_directory:raise ValueError')<actual.index(GUARD),'Macro rejection must precede inactive nonmacro selector guard'
 after=blob('HEAD',FCI).decode();prior=blob(PARENT,FCI).decode()
 assert after.count(HOOK)==after.count(ARTIFACT)==1 and after.replace(HOOK,'          ',1).replace(ARTIFACT,'',1)==prior,'Changed predecessor FCI body'
 for path in MC_HOOKS:validate_mc_workflow(path,blob('HEAD',path).decode(),blob(PARENT,path).decode())
 # Actual package runtime is preserved across later CI/evidence/canonical metadata.
 assert not git('diff','--name-only',PACKAGE_SOURCE,'HEAD','--','app','src','reference','tools/solute/run_water.py','tools/solute/run_original_project.py','tools/solute/qualify_practical_release06.py')
 # Reuse the accepted independent filesystem-byte readers, not the old owner.
 spec=importlib.util.spec_from_file_location('release06_parent_readers',ROOT/'tests/macro_integration05/verify.py');module=importlib.util.module_from_spec(spec);sys.path.insert(0,str(ROOT/'tests/macro_integration05'));spec.loader.exec_module(module)
 tracked=module.tracked_working_files();assert tracked.keys()==current.keys();present,metadata=module.working_metadata(ROOT,tracked);pending=[];observed=0
 for path,(mode,kind,digest) in current.items():
  assert kind=='blob' and mode!='120000' and tracked[path][1:]==(mode,digest)
  if not present[path]:continue
  raw=(ROOT/path).read_bytes();observed+=1
  if hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()!=digest:pending.append((path,digest,H(raw)))
 attrs,_=module.attributes(ROOT,[path for path,_,_ in pending]);unusual=[]
 for path,oid,digest in pending:
  raw=(ROOT/path).read_bytes();assert H(raw)==digest
  if not module.indexed_text(raw,path,oid,attrs[path]):unusual.append((path,oid,digest))
 eols,_=module.actual_eol_inventory([path for path,_,_ in unusual])
 for path,oid,digest in unusual:
  raw=(ROOT/path).read_bytes();assert H(raw)==digest;module.original_git_payload(raw,path,oid,eols)
 return dict(actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),source_anchor=SEALED,canonical_parent=PARENT,package_source=PACKAGE_SOURCE,production_SRC=git('rev-parse','HEAD:src').decode().strip(),materialized_files_read=observed,actual_working_metadata=metadata,predecessor_owner_bodies_preserved=True,source_or_HEAD_projected=False)

def parent_receipt():
 raw=blob('HEAD',PREFIX+'RELEASE06_PARENT_CANONICAL_ADMISSION_HTTP_V1.zip');assert H(raw)=='6dbe6c6f1905f04781b54c6fb2d0c07ff5b640cc33a6ac20034ba458ad4d28b6'
 with zipfile.ZipFile(io.BytesIO(raw)) as archive:
  assert archive.testzip() is None;q=json.loads(archive.read('modular-feedback/macro-integration05-admission.json'))
 assert q['current_source']['actual_head']==PARENT_PROOF and q['current_source']['all_predecessor_dependencies_and_owner_bodies_exact'] and not q['current_source']['source_or_HEAD_projected']
 assert q['field']['complete'] and q['inherited_dual_host_v5_processes_and_actual_rollback']['complete']
 assert q['model_executions']==q['compiler_executions']==0 and q['MACRO_CORE_READY']
 # A later parent may contain only the joint owner's three actual-admission records.
 assert set(git('diff','--name-only',PARENT_PROOF,PARENT).decode().splitlines())<=PARENT_METADATA
 return dict(original_HTTP_sha256=H(raw),actual_predecessor_head=PARENT_PROOF,accepted_parent=PARENT,previous_source_receipt_read_at_actual_original_HEAD=True,prior_whole_source_owner_reexecuted=False,whole_scientific_equivalence='NOT_QUALIFIED')

def controls():
 current,frozen,parent=tree('HEAD'),tree(SEALED),tree(PARENT);refused=[]
 for path in ['src/legacy/b1_10_port/headcalc.f90','app/hybrid_water/daily_host.py','app/hybrid_water/original_output.py','tests/macro_integration05/verify.py','tests/nomacro_drainage/mean7_snow_boundary69_verify.py',FCI,*MC_HOOKS,'tests/nomacro_drainage/practical_release06_archive.py']:
  bad=dict(current);bad[path]=['100644','blob','0'*40]
  try:validate_tree(bad,frozen,parent)
  except AssertionError:refused.append(path)
  else:raise AssertionError('Changed source admitted: '+path)
 return dict(role='Source validator controls, no physical negative model selections',refused=refused)

def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args();current=source();out=args.output.resolve();assert ROOT not in out.parents and out!=ROOT;out.mkdir(parents=True,exist_ok=False)
 prior=parent_receipt();sys.path.insert(0,str(ROOT/'tests/nomacro_drainage'));from practical_release06_archive import verify
 science=json.loads(blob('HEAD',PREFIX+'RELEASE06_PORTABLE_SCIENCE_V1.json'));assert science['run_id']==47785891088 and science['actual_source']==PACKAGE_SOURCE and len(science['contexts'])==4
 reports=[]
 for context in science['contexts']:
  raw=blob(DATA,PREFIX+context['retained_archive']);assert H(raw)==context['original_HTTP_sha256'];path=out/context['retained_archive'];path.write_bytes(raw)
  report=verify(path,context['original_HTTP_sha256'],context['optimization']);assert len(report['applications'])==3
  reports.append(dict(host=context['host'],optimization=context['optimization'],artifact_sha256=report['artifact_sha256'],applications=report['applications']))
 assert {(report['host'],report['optimization']) for report in reports}=={(host,opt) for host in ['windows','ubuntu'] for opt in ['O0','O2']}
 work=out/'selector-unit';work.mkdir();command=[sys.executable,'-B',str(ROOT/'tests/nomacro_drainage/original_output_inactive_selector06.py'),'--work',str(work),'--report',str(out/'selector-unit.json')]
 process=subprocess.run(command,cwd=ROOT,capture_output=True,text=True,timeout=30);assert process.returncode==0,process.stderr
 unit=json.loads((out/'selector-unit.json').read_text());assert unit['model_executions']==unit['compiler_executions']==0 and unit['original_input_unchanged']
 assert source()==current
 print(json.dumps(dict(status='CURRENT_PRACTICAL_NONMACRO_SOURCE_FULL_PERIOD_NATIVE_OUTPUT_MASS_AND_TRANSACTION_QUALIFICATION_PASS',current_source=current,predecessor=prior,portable_independent_reads=reports,current_selector_unit=unit,source_controls=controls(),model_executions=0,compiler_executions=0,canonical_admitted=False,TECHNICAL_RELEASE_READY=False,PRACTICAL_FUNCTIONAL_COMPLETE=False,HISTORICAL_COMPATIBILITY_COMPLETE=False,SCIENTIFIC_EQUIVALENCE='NOT_QUALIFIED',remaining_admission='Actual candidate/PR/canonical gates and final explicit four release decisions'),indent=2))
if __name__=='__main__':main()
