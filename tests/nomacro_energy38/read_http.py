"""Read original native HTTP and independently verify TEST inverse, real objects and physics."""
import argparse,contextlib,copy,functools,hashlib,io,json,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy35.read_http import extract
from tests.nomacro_energy38 import retained
from tests.nomacro_energy38.read import read as independent
H=lambda b:hashlib.sha256(b).hexdigest();SCI='9f4f521a3401c293fa628b4737f5ae4cff9042a5';RUN=48242636766
archive=functools.lru_cache(maxsize=2)(retained.archive)
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def normalize(r):r=copy.deepcopy(r);r.pop('actual_reader_source');return r

def read(path,sha,output):
 b=path.read_bytes();assert H(b)==sha;output.mkdir(exist_ok=False,parents=True);root=output/'native';z=extract(b,root)
 api=json.loads((ROOT/'integration/nomacro-energy38/ORIGINAL_NATIVE_ARTIFACTS.json').read_bytes());entry=next(q for q in api['artifacts'] if q['digest']=='sha256:'+sha)
 assert len(b)==entry['size_in_bytes'] and entry['workflow_run']['head_sha']==api['source']==SCI and api['run']==RUN and len(api['jobs'])==4 and all(q['conclusion']=='success' for q in api['jobs'])
 meta=json.loads((root/'build/BUILD.json').read_bytes());scope=json.loads((root/'SOURCE.json').read_bytes());report=json.loads((root/'RESULT.json').read_bytes());reused=json.loads((root/'retained/REUSED.json').read_bytes())
 assert meta['actual_source']==scope['actual_head']==report['actual_scientific_source']==report['actual_reader_source']==report['actual_build_source']==SCI
 assert scope['actual_qualified_candidate']=='fd53ae9ddbd184e1f8a4ee5e9f4f5c8878046309' and scope['canonical_admission_not_inferred'] and not scope['old_owner_HEAD_projected']
 pin,opt=meta['compiler_sha256'],meta['optimization'];assert meta['original_application_optimization']==meta['retained_E30_optimization']==opt
 assert len(meta['reused_objects'])==89 and len(meta['objects'])==91 and meta['compiler_executions']==3 and not meta['original_B1_numerical_recompiled']
 old=archive(retained.E37,'integration/nomacro-energy37/RAW/ENERGY37_CURRENT_RAW_V1.zip','7fd100781903acbf542efed961a0b8c93e8240a0abeab4d61f2d0f3bd486af1b');aid=retained.PINS[(pin,opt)][0];body=old.read('native-main/'+aid+'.zip');oz=zipfile.ZipFile(io.BytesIO(body));assert oz.testzip() is None;ob=json.loads(oz.read('build/BUILD.json'))
 assert meta['original_application_source']==ob['actual_source']==retained.SCI37 and ob['compiler_sha256']==pin and ob['optimization']==opt
 assert H(oz.read('build/BUILD.json'))==meta['original_application_BUILD_sha256']==reused['original_actors']['previous']['actual_original_BUILD_sha256']
 assert set(meta['reused_objects'])==set(ob['objects'])-{'runtime.o','swap_main.o'}
 for name,p in meta['reused_objects'].items():
  actual=oz.read('build/'+name);assert actual==(root/'build'/name).read_bytes() and H(actual)==p['sha256']==ob['objects'][name] and p['original_numerical_compilation']==ob['reused_objects'].get(name)
 for name,object_sha in meta['objects'].items():assert H((root/'build'/name).read_bytes())==object_sha
 inverse=json.loads((root/'emitted/INSTRUMENTATION_INVERSE.json').read_bytes());assert inverse==meta['exact_production_body_inverse'] and inverse['actual_source']==SCI and inverse['exact_textual_inverse']
 actual=(root/'build/runtime-test38.f90').read_bytes();assert actual==(root/'emitted/runtime-test38.f90').read_bytes() and H(actual)==inverse['instrumented_sha256']
 for edit in reversed(inverse['edits']):
  a,b=edit['original'].encode(),edit['instrumented'].encode();assert actual.count(b)==1;actual=actual.replace(b,a,1)
 original=git('cat-file','blob',SCI+':app/soil_energy37/runtime.f90');assert actual==original and H(actual)==inverse['original_sha256']
 assert original==git('cat-file','blob',ob['actual_source']+':app/soil_energy37/runtime.f90')==git('cat-file','blob','HEAD:app/soil_energy37/runtime.f90')
 assert (root/'build/driver.f90').read_bytes().replace(b'\r\n',b'\n')==git('cat-file','blob',SCI+':tests/nomacro_energy38/driver.f90')
 commands=json.loads((root/'build/COMMANDS.json').read_bytes());assert commands==meta['commands'] and len(commands)==3 and all('-'+opt in commands[i] and '-c' in commands[i] for i in (0,1)) and commands[2][1]=='-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature'
 exe='typed-rollback38.exe' if pin==retained.WIN else 'typed-rollback38';assert H((root/'build'/exe).read_bytes())==meta['executable_sha256']
 with contextlib.redirect_stdout(io.StringIO()):fresh=independent(root/'typed',output/'FRESH_INDEPENDENT.json')
 published=json.loads((root/'INDEPENDENT.json').read_bytes());assert published['actual_reader_source']==SCI and normalize(fresh)==normalize(published)
 for k,v in published.items():assert report[k]==v
 fixture=json.loads((root/'typed/FIXTURE.json').read_bytes());assert fixture['actual_execution_method_source']==SCI and not fixture['SWTILL1_SWBOTB9_selected']
 result=dict(status='ORIGINAL_NATIVE_HTTP_TYPED_SAME_PROCESS_PENDING_ROLLBACK_FULL_SEMANTIC_RETRY_AND_ACTUAL_ORIGINAL_OBJECTS_INDEPENDENT_PASS',actual_reader_source=git('rev-parse','HEAD').decode().strip(),original_scientific_source=SCI,original_scientific_run=RUN,original_HTTP_id=entry['id'],original_HTTP_sha256=sha,compiler_sha256=pin,optimization=opt,original_application_source=ob['actual_source'],original_application_HTTP_id=int(aid),original_application_HTTP_sha256=H(body),actual_retained_application_objects=89,new_TEST_compile_link_invocations=3,original_production_body_exact_inverse=True,actual_fresh_independent=normalize(fresh),compiler_executions=0,model_periods_executed=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items() if k!='actual_fresh_independent'});return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--path',type=pathlib.Path,required=True);p.add_argument('--sha',required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();read(a.path,a.sha,a.output)
