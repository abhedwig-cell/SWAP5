"""Actual failed postimage stays failed; original native assertions and energy source stay exact."""
import copy,json
from tests.nomacro_science68.current_scope import git,tree,blob,H,BASE
from tests.nomacro_science67.evidence import archive,predecessor66,inherited66,native67
def actual67():
 z,mf=archive('80c98902ebe33b143ba394691b6289280c14649c','integration/nomacro-science67/AUDIT/SCIENCE67_CODE_ADMISSION_PARTIAL_POSTIMAGE_V1.zip','4c2af6e3296acfd02785524a0085b8b9d3d7669cd1fe375eaf1ab1c2990aff8a')
 a=mf['actual_admission'];assert a['M']==BASE and a['selected_PR_terminal_success']==11 and a['selected_M_terminal_success']==4 and a['selected_M_terminal_failure']==1
 assert a['PR_test_selection_incomplete_for_HeadCalc_dependency'] and not a['metadata_closure_issued'] and not a['source_postimage_ready'] and a['failed_postimage_run']==48753117010
 reports=[]
 for label in ['C','S','M']:
  assert z.read(mf['files'][label+'_RAW_COMMIT.bin']['member'])==git('cat-file','commit',a[label]);assert git('rev-parse',a[label]+'^{tree}').decode().strip()==a['actual_tree']
  r=json.loads(z.read(mf['files'][label+'.json']['member']));assert r.pop('actual_head')==a[label] and r['scope'].pop('actual_head')==a[label];reports.append(r)
 assert reports[0]==reports[1]==reports[2] and reports[2]['bounded_N1_N2_full_selected_energy_qualified'] and not reports[2]['whole_SWAP_energy_qualified']
 failure=json.loads(z.read(mf['files']['M_FCI58_ORIGINAL_FAILURE_LOGS67.json']['member']));assert 'fsi35_preservation.py' in failure['content'] and 'AssertionError' in failure['content']
 return dict(status='ACTUAL67_CODE_C_GENUINE_S_M_AND_FAILED_FSI35_POSTIMAGE_PRESERVED_WITHOUT_PROMOTION',actual_code_M=BASE,data='80c98902ebe33b143ba394691b6289280c14649c',selected_PR_terminal_success=11,selected_M_terminal_success=4,selected_M_terminal_failure=1,failed_postimage_run=48753117010,old_postimage_failure_not_promoted=True,old_metadata_closure_not_issued=True)
def original_local68():
 z,mf=archive('02efacca26e40bae412356f5c1609f7bc9774202','integration/nomacro-science68/RAW/SCIENCE68_ORIGINAL_FSI35_LOCAL_O0_O2_V1.zip','b29be0f2e7e3dfa70cee871147efb0dba75c4122ea48091b1b080bb6f1117737')
 r=mf['result'];assert r['actual_producer']=='26cfe256f370128b0ae8e7b4af26d3f7a045b2e5' and r['actual_reader']=='de8892dce50c39f89b2ede4cbc0adffc2d9ed409' and r['actual_component_processes']==6
 assert r['O0_O2_full_stdout_exact'] and r['all_original_native_assertions_unchanged'] and not r['physics_changed'] and r['original_native_closure_files']==28 and r['current_source_files_including_soilwater']==29
 for path,pin in r['source_pins'].items():assert H(blob('HEAD',path))==pin['sha256'] and blob('HEAD',path)==blob(r['actual_producer'],path)
 for path in ['tests/nomacro_science68/fsi35_preservation.py','tests/nomacro_science68/build_native.py','integration/nomacro-science68/FSI35_SOURCE_SUCCESSOR_V1.json']:
  assert blob('HEAD',path)==blob(r['actual_producer'],path)
 assert blob('HEAD','tests/nomacro_science68/read_native.py')==blob(r['actual_reader'],'tests/nomacro_science68/read_native.py')
 for opt in ['O0','O2']:
  prefix='science68-original-fsi35-'+opt+'-v1/compiled/';p=mf['files'][prefix+'BUILD68.json'];build=json.loads(z.read(p['member']));assert build['actual_source']==r['actual_producer'] and all(e['returncode']==0 for e in build['events'])
  for name,row in r['outputs'].items():
   p=mf['files'][prefix+name+'.txt'];b=z.read(p['member']);assert len(b)==row['bytes'] and H(b)==row['sha256'] and all(mark.encode() in b for mark in row['original_marks'])
 return dict(status=r['status'],data='02efacca26e40bae412356f5c1609f7bc9774202',actual_producer=r['actual_producer'],actual_reader=r['actual_reader'],actual_component_processes=6,original_native_closure_files=28,current_source_files_including_soilwater=29,O0_O2_full_stdout_exact=True,all_original_native_assertions_unchanged=True,whole_SWAP_energy_qualified=False)
