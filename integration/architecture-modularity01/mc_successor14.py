"""Current composed MC controls; frozen RC1 owners are never HEAD-projected."""
import argparse,hashlib,importlib.util,io,json,subprocess,unittest,zipfile
from pathlib import Path
import verify_scope as current
R=Path(__file__).resolve().parents[2];D=Path(__file__).resolve().parent
BASE='2dfc7795026ed71a220659a8d79c18513eedaf1d';H=lambda b:hashlib.sha256(b).hexdigest()
MC={'.github/workflows/mc-sol01-column-input.yml','.github/workflows/mc-sol01-swp-reader.yml'}
def workflow_bound(path,body,proof,head_tree):
 assert path in MC and path in proof['files']
 assert H(body)==proof['files'][path]['new_sha256']
 assert current.entry(body)==head_tree[path]==current.tree(proof['implementation'])[path]
 lines=body.decode().splitlines(keepends=True)
 for edit in reversed(proof['files'][path]['inverse_splices']):
  assert ''.join(lines[edit['new_start']:edit['new_end']])==edit['new']
  lines[edit['new_start']:edit['new_end']]=edit['old'].splitlines(keepends=True)
 restored=''.join(lines).encode();assert restored==current.git('show',BASE+':'+path)
 return restored
def main():
 p=argparse.ArgumentParser();p.add_argument('--report',type=Path,required=True);p.add_argument('--rc1-report',type=Path,required=True);a=p.parse_args()
 closed=current.check();head=closed['actual_head'];tree=current.tree(head);proof=json.loads((D/'COMPACT_RUNTIME_INVERSE14.json').read_bytes())
 # Run the same ten genuine legacy data controls that the accepted MC owner
 # selected. Its fixed-HEAD source gate is not run against a fabricated tree.
 path=R/'tests/hupsel51/test_successor.py';spec=importlib.util.spec_from_file_location('literal_mc_legacy_controls14',path);legacy=importlib.util.module_from_spec(spec);spec.loader.exec_module(legacy)
 assert path.read_bytes().replace(b'\r\n',b'\n')==current.git('show',BASE+':tests/hupsel51/test_successor.py')
 names=unittest.defaultTestLoader.getTestCaseNames(legacy.Boundaries);omitted='test_original_workflow_body_cannot_be_rewritten';assert len(names)==11 and names.count(omitted)==1;selected=[n for n in names if n!=omitted];stream=io.StringIO();tests=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.TestSuite(legacy.Boundaries(n)for n in selected));assert tests.wasSuccessful(),stream.getvalue()
 controls=[]
 for name in sorted(MC):
  body=current.git('show',head+':'+name);workflow_bound(name,body,proof,tree)
  attacks=[('rewritten-current-dispatch',body.replace(b'python',b'echo',1)),('changed-original-optimization',body.replace(b'--optimization O0',b'--optimization O2',1)),('omitted-current-control',body.replace(b'python -B integration/architecture-modularity01/mc_successor14.py',b'echo',1))]
  for role,changed in attacks:
   assert changed!=body
   try:workflow_bound(name,changed,proof,tree)
   except AssertionError:controls.append(dict(workflow=name,attack=role,refused=True))
   else:raise AssertionError(('Changed actual MC workflow accepted',name,role))
 result=dict(status='TEN_LITERAL_LEGACY_MC_DATA_CONTROLS_AND_SIX_CURRENT_WORKFLOW_REFUSALS_PASS',actual_head=head,closed_source=closed,legacy_output=stream.getvalue(),legacy_methods=selected,actual_workflow_mutation_refusals=controls,old_closed_control_source_changed=False,old_closed_owner_executed_at_projected_HEAD=False,compiler_calls=0,model_calls=0)
 a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(result,indent=2)+'\n')
 prefix='integration/release-consolidation01/';baseline=current.tree(BASE);frozen=[name for name in baseline if name.startswith(prefix)]
 assert all(tree.get(name)==baseline[name]for name in frozen),'Frozen RC1 source/evidence changed'
 read=lambda name:current.git('show',head+':'+prefix+name)
 receipt=json.loads(read('FINAL_SOURCE.json'));body=read('FINAL_SOURCE.zip');assert H(body)==receipt['sha256']=='de49df59a6a4c8a0b712255aafc88979a952353de0acee9176f9abc91fc76d49'
 with zipfile.ZipFile(io.BytesIO(body))as z:
  assert z.testzip()is None;manifest=json.loads(z.read('RELEASE_MANIFEST.json'));assert manifest['source_commit']==receipt['source_commit']=='2b8438dcec8cd19c43b09c9b7a52fab76caca1f2'
  for name,sha in manifest['files'].items():assert H(z.read(name))==sha,name
 original=json.loads(read('CI_INDEPENDENT_READBACK.json'));examples=json.loads(read('CI_EXAMPLE_READBACK.json'));suffix=json.loads(read('CI_SUFFIX_READBACK.json'));assert sum(x['scope']=='A'and x['complete']for x in original['reports'])==4;assert len(examples['reports'])==4 and all(x['complete']for x in examples['reports']);assert len(suffix['reports'])==2 and all(x['complete']and x['days']==481 and x['old_accepted_days_reexecuted']==0 for x in suffix['reports'])
 for name,expected in [('CI_CURRENT','failure'),('CI_EXAMPLE','success'),('CI_SUFFIX','success')]:
  run=json.loads(read(name+'/RUN.json'));assert run['status']=='completed'and run['conclusion']==expected
 raw=json.loads(read('raw/MANIFEST.json'));assert len(raw['parts'])==24 and raw['raw_files']==8152 and raw['all_original_bytes_read_back']
 retained=dict(status='CURRENT_COMPOSED_SOURCE_AND_FROZEN_RC1_PACKAGE_AND_ORIGINAL_PROOFS_PRESERVED',actual_head=head,source_guard=closed,frozen_RC1_entries_literal=len(frozen),package_sha256=H(body),actual_qualified_package_members_CRC_and_SHA256_read_back=True,original_main_failure_retained=True,old_closed_owner_executed_or_HEAD_projected=False,compiler_calls=0,model_calls=0,no_new_release_or_tag=True,scope='Preserved immutable RC1 distribution and original actual bounded platform proof. Current changed compact state has its separate ARCH-MOD14 qualification; no new general RC1 execution or identical donor/FMR physical-route claim.')
 a.rc1_report.parent.mkdir(parents=True,exist_ok=True);a.rc1_report.write_text(json.dumps(retained,indent=2)+'\n');print(result['status']);print(retained['status'])
if __name__=='__main__':main()
