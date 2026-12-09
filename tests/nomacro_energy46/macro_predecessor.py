"""Read actual macro-project08 admission and native custody; no old owner replay."""
import copy,hashlib,io,json,pathlib,subprocess,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
DATA='6c3ff720341854c309f6544810ffaf2b9ea9bf4a';CODE='4e5937265988a64462b99734d8d0310acafc3754';C='3190ef4c4df5f7f1ebbb07c3c9f6391cc0fc20eb';S='aeae6d46fc6a3936dacc2b9e76fe19ac0db3562f';P='ccfa5f31826ff35d645fac2b7c83089ca9a1a75c';TREE='d1d9688e2912217adbd5cf2302efb51b02876f99'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def verify():
 body=git('cat-file','blob',DATA+':integration/macro-project08/ADMISSION_001.zip');assert H(body)=='dce28bbde1ac9a8640935164d4d9650fa1b376dc3d48c1a9697082e2e9018949';z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None;mf=json.loads(z.read('manifest.json'));assert mf['M']==CODE and mf['S']==S and mf['original_data']=='2f702539363265bb1dc9d69b82de3c75c3edda79';records={}
 for q in mf['files']:
  b=z.read(q['member']);assert H(b)==q['sha256'] and len(b)==q['bytes'];records[q['path']]=b
 def read(p):return json.loads(records['macro-project08-evidence/'+p])
 reports=[]
 for actor,path in [(C,'owner-local003/source.json'),(S,'owner-S001/source.json'),(CODE,'owner-M001/source.json')]:
  q=read(path);assert q['actual_head']==q['source']['actual_head']==actor and q['actual_tree']==q['source']['actual_tree']==TREE==git('rev-parse',actor+'^{tree}').decode().strip();q['actual_head']=q['source']['actual_head']='ACTUAL_ACTOR_SEPARATELY_CHECKED';reports.append(q)
 assert reports[0]==reports[1]==reports[2]
 for actor in [S,CODE]:assert git('show','-s','--format=%P',actor).decode().split()==[P,C]
 for label,actor,path in [('S',S,'owner-S001/source.json'),('M',CODE,'owner-M001/source.json')]:
  a=records['macro-project08-evidence/FCI-'+label+'/artifact.zip'];api=read('FCI-'+label+'-ARTIFACTS.json');assert len(api)==1 and H(a)==api[0]['digest'].split(':')[1] and len(a)==api[0]['size_in_bytes'];inner=zipfile.ZipFile(io.BytesIO(a));assert inner.testzip() is None and json.loads(inner.read('modular-feedback/macro-project08.json'))==read(path);receipt=read('FCI-'+label+'/INDEPENDENT_READBACK.json');assert receipt['complete'] and receipt['all_members_read']
 science=reports[2]['science'];assert science['Windows_O0_O2_complete_native_exact'] and science['Ubuntu_O0_O2_complete_native_exact'] and science['own_cold_complete_native_and_cumulative_history_exact'] and science['existing_default_original_day_exact'];assert all(q['complete'] and q['native_calls']==q['compiler_calls']==0 for q in science['contexts'])
 native=read('CANONICAL_M_READBACK.json');assert native['actual_M']==CODE and native['C']==C and native['genuine_S']==S and native['complete'] and native['entire_C_S_M_trees_exact'] and native['actual_M_O0_O2_public_source_project_and_own_cold_complete'] and native['component_and_total_balances_closed'] and native['physics_and_budgets_unchanged'] and not native['field_qualified'] and not native['automatic_legacy_project_converter']
 for opt in ['O0','O2']:
  q=read('postimage-M-'+opt+'/RESULT.json');assert q['source_commit']==CODE and q['optimization']==opt and q['complete'] and q['public_source_to_production_native_exact_to_original'] and q['own_cold_complete_native_and_cumulative_history_exact'] and all(s['returncode']==0 for s in q['commands'])
 for p in ['app/hybrid_water/macro_project08.f90','app/hybrid_water/macro_project08.py','app/hybrid_water/macro_project08_build.py','tools/solute/run_water.py']:
  assert git('cat-file','blob','HEAD:'+p)==git('cat-file','blob',CODE+':'+p)
 return dict(status='ACTUAL_MACRO_PROJECT08_CODE_C_GENUINE_S_M_ORIGINAL_CI_AND_NATIVE_POSTIMAGE_CUSTODY_REUSED_LITERAL',actual_code_M=CODE,actual_C=C,genuine_S=S,actual_tree=TREE,actual_admission_data=DATA,original_scientific_data=mf['original_data'],reused_actual_source_report=reports[2],actual_native_postimage=native,default_launcher_preserved_literal=True,old_owner_executed=False,old_owner_HEAD_projected=False,native_calls=0,compiler_calls=0,automatic_legacy_project_converter=False,field_qualified=False,whole_SWAP_energy_qualified=False)
