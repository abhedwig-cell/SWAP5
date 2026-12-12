"""Independent original snapshot/all-word checks; no codec/model execution."""
import argparse,hashlib,json,pathlib,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy47.source import check
H=lambda b:hashlib.sha256(b).hexdigest()
def read(trial,original,build,output):
 scope=check();cases=json.loads((trial/'CASES.json').read_bytes());bm=json.loads((build/'BUILD.json').read_bytes());execution=json.loads((trial/'EXECUTION.json').read_bytes());assert execution['returncode']==0 and execution['numerical_model_executions']==0 and H((trial/'STDOUT.txt').read_bytes())==execution['stdout_sha256'];assert cases['positive']==3 and cases['negative']==12 and cases['model_executions']==0;rows=(trial/'STDOUT.txt').read_text().splitlines();assert len(rows)==len(cases['cases']);proof=[]
 for row,case in zip(rows,cases['cases']):
  assert row.split()==['CODEC47',case['name'],str(case['expected_status']),str(case['words'])];words=(trial/(case['name']+'.words')).read_bytes();assert H(words)==case['words_sha256'] and len(words)==case['words']*8;snapshot=(trial/(case['name']+'.snapshot')).read_bytes()
  if case['expected_status']==0:
   old=(original/case['original_snapshot']['path']).read_bytes();assert H(old)==case['original_snapshot']['sha256'] and len(old)==case['original_snapshot']['bytes'];assert snapshot==old and (trial/(case['name']+'.roundtrip')).read_bytes()==words
  else:assert snapshot==(trial/(case['name']+'.empty')).read_bytes() and not (trial/(case['name']+'.roundtrip')).exists()
  proof.append(dict(name=case['name'],actual_status=case['expected_status'],words_sha256=H(words),snapshot_sha256=H(snapshot),full_snapshot_or_empty_exact=True))
 assert len(bm['retained_objects'])==7 and bm['compiler_executions']==3 and len(bm['invocations'])==3 and all(q['returncode']==0 for q in bm['invocations'])
 for name in ['app/soil_energy47/codec.f90','tests/nomacro_energy47/codec_probe.f90','tests/nomacro_energy47/owner_probe_io.inc']:
  b=subprocess.check_output(['git','cat-file','blob',bm['actual_source']+':'+name],cwd=ROOT);assert b==subprocess.check_output(['git','cat-file','blob','HEAD:'+name],cwd=ROOT);assert bm['sources'][name] in [H(b),H(b.replace(b'\n',b'\r\n'))]
 for name,sha in bm['objects'].items():assert H((build/name).read_bytes())==sha
 for name,sha in bm['retained_objects'].items():assert bm['objects'][name]==sha
 record=dict(status='FRESH_WORKER_COMPLETE_OWNER_STATE_AND_CACHE_ORIGINAL_SNAPSHOT_ALL_WORDS_EXACT_3_POSITIVE_12_TYPED_NEGATIVES_NO_PARTIAL_PUBLICATION',actual_reader_source=scope['actual_source'],actual_codec_compilation_source=bm['actual_source'],actual_owner_compilation_source=bm['actual_owner_compilation_source'],actual_execution_source=execution['actual_source'],compiler_sha256=bm['compiler_sha256'],codec_optimization=bm['optimization'],retained_objects=7,compile_link_invocations=3,original_fixture_source=cases['actual_emission_source'],three_actual_original_state_snapshots_all_bytes_exact=True,all_canonical_native_words_exact=True,all_failed_decodes_publish_empty_only=True,actual_roles=proof,compiler_executions=0,numerical_model_executions=0,whole_public_native_restart_qualified=False,actual_water_application_qualified=False,native_four_contexts_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0);output.write_text(json.dumps(record,indent=2)+'\n');print({k:v for k,v in record.items() if k!='actual_roles'});return record
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--trial',type=pathlib.Path,required=True);p.add_argument('--original',type=pathlib.Path,required=True);p.add_argument('--build',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();read(a.trial,a.original,a.build,a.output)
