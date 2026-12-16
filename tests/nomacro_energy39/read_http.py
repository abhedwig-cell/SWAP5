"""Original native archive, exact old numerical bodies and fresh nonlinear energy."""
import argparse,functools,hashlib,io,json,pathlib,re,struct,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy35.read_http import extract
from tests.nomacro_energy39 import retained,reference
H=lambda b:hashlib.sha256(b).hexdigest();SCI='a4f0d5be2a21502d4fbc88e8c634801d3704112a';RUN=48248993876;archive=functools.lru_cache(maxsize=2)(retained.archive)
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def selected_joint(text,index):
 lines=text.splitlines();start=next(i for i,s in enumerate(lines) if s.startswith('CASE '+str(index)+' '));return list(map(float,next(s for s in lines[start+1:] if s.startswith('JOINT ')).split()[1:]))

def read(path,expected_http_sha256,output):
 http_body=path.read_bytes();http_digest=H(http_body);assert http_digest==expected_http_sha256;output.mkdir(exist_ok=False,parents=True);root=output/'native';z=extract(http_body,root)
 api=json.loads((ROOT/'integration/nomacro-energy39/ORIGINAL_NATIVE_ARTIFACTS.json').read_bytes());entry=next(q for q in api['artifacts'] if q['digest']=='sha256:'+http_digest)
 assert len(http_body)==entry['size_in_bytes'] and entry['workflow_run']['head_sha']==api['source']==SCI and api['run']==RUN and len(api['jobs'])==4 and all(q['conclusion']=='success' for q in api['jobs'])
 meta=json.loads((root/'build/BUILD.json').read_bytes());scope=json.loads((root/'SOURCE.json').read_bytes());report=json.loads((root/'RESULT.json').read_bytes());reuse=json.loads((root/'retained/REUSED.json').read_bytes());old_meta=json.loads((root/'retained/BUILD.json').read_bytes())
 assert meta['actual_source']==scope['actual_head']==report['actual_scientific_source']==report['actual_reader_source']==report['actual_build_source']==SCI
 assert scope['baseline']=='f210a0be036d0de355a23b9c83a6df824e29dd22' and not scope['old_owner_HEAD_projected']
 pin,opt=meta['compiler_sha256'],meta['optimization'];assert len(meta['reused_objects'])==6 and len(meta['objects'])==8 and meta['compiler_executions']==3 and not meta['old_numerical_units_compiled'] and not meta['original_B1_units_compiled']
 cur=archive(retained.DATA,'integration/nomacro-energy32/RAW/ENERGY32_CURRENT_RAW_V1.zip','517ce57dc70db313a7d51a5e5b1de02abd416e3f31da5f6620a27393cf8bffbb');aid=retained.PINS[(pin,opt)];old_http=cur.read('native/'+aid+'.zip');oz=zipfile.ZipFile(io.BytesIO(old_http));assert oz.testzip() is None;prefix='energy32/primitive/';old_build_bytes=oz.read(prefix+'BUILD.json');ob=json.loads(old_build_bytes)
 assert old_meta==ob and ob['actual_source']==reuse['original_actual_compilation_source']==retained.SCI32 and ob['compiler_sha256']==pin and ob['optimization']==opt
 assert H(old_build_bytes)==reuse['original_BUILD_sha256'];assert meta['flags']==ob['flags']
 for i,(name,source_digest) in enumerate(list(ob['sources'].items())[:6]):
  b=git('cat-file','blob',ob['actual_source']+':'+name);assert source_digest in (H(b),H(b.replace(b'\n',b'\r\n'))) and b==git('cat-file','blob','HEAD:'+name)
  obj=str(i)+'.o';actual=oz.read(prefix+obj);r=meta['reused_objects'][obj];assert actual==(root/'build'/obj).read_bytes() and H(actual)==r['sha256']==ob['objects'][obj] and r['original_actual_compilation_source']==ob['actual_source'] and r['original_unit_source']==name and r['original_flags']==ob['flags'] and r['original_BUILD_sha256']==H(old_build_bytes)
 for n in oz.namelist():
  if n.startswith(prefix) and n.endswith('.mod'):assert oz.read(n)==(root/'build'/n.removeprefix(prefix)).read_bytes()
 for name,source_digest in meta['sources'].items():
  b=git('cat-file','blob',SCI+':'+name);assert source_digest in (H(b),H(b.replace(b'\n',b'\r\n'))) and b==git('cat-file','blob','HEAD:'+name)
 for name,object_digest in meta['objects'].items():assert H((root/'build'/name).read_bytes())==object_digest
 commands=json.loads((root/'build/COMMANDS.json').read_bytes());assert commands==meta['commands'] and len(commands)==3
 for i in (0,1):assert commands[i][1:1+len(meta['flags'])]==meta['flags'] and '-c' in commands[i]
 exe='atmosphere39.exe' if pin==retained.WIN else 'atmosphere39';assert H((root/'build'/exe).read_bytes())==meta['executable_sha256']
 execution=json.loads((root/'trial/EXECUTION.json').read_bytes());assert execution['returncode']==0 and execution['actual_build_source']==execution['actual_execution_method_source']==SCI and execution['executable_sha256']==meta['executable_sha256'] and not execution['model_periods_executed']
 scenario_bytes=(root/'trial/SCENARIOS.json').read_bytes();assert H(scenario_bytes)==execution['cases_sha256'];cases=json.loads(scenario_bytes)['cases'];assert len(cases)==35
 original=git('cat-file','blob',SCI+':tests/nomacro_energy39/CASES_PROSPECTIVE.json');assert original in (scenario_bytes,scenario_bytes.replace(b'\r\n',b'\n'))
 note=json.loads((ROOT/'integration/nomacro-energy39/METHOD_METADATA_DELTA.json').read_bytes());current=(ROOT/note['path']).read_text();assert current.replace(note['current_fragment'],note['original_fragment'],1).encode()==original and json.loads(current)['cases']==cases
 fresh=reference.observe(root/'trial',cases)
 for k,v in fresh.items():assert report[k]==v,k
 assert fresh['positive_cases']==14 and fresh['negative_cases']==21
 # Neutral zero-atmosphere control equals the original retained E32 output;
 # this reads the old bytes and executes no old component or owner.
 new=selected_joint((root/'trial/STDOUT.txt').read_text(),10)[:12];old=selected_joint(oz.read(prefix+'STDOUT.txt').decode(),1)
 assert len(new)==len(old)==12 and struct.pack('<12d',*new)==struct.pack('<12d',*old)
 fixture=lambda s:re.search(r'(?ms)^ subroutine fixture\(.*?^ end subroutine\n',s).group()
 assert fixture(git('cat-file','blob',SCI+':tests/nomacro_energy39/driver.f90').decode())==fixture(git('cat-file','blob',ob['actual_source']+':tests/nomacro_energy32/driver.f90').decode())
 (output/'FRESH_INDEPENDENT.json').write_text(json.dumps(fresh,indent=2)+'\n')
 result=dict(status='ORIGINAL_NATIVE_HTTP_NONLINEAR_ATMOSPHERE_PHASE_SOIL_ALL_PARENTS_FULL_EXTERNAL_ENERGY_AND_REAL_OBJECT_CUSTODY_PASS',actual_reader_source=git('rev-parse','HEAD').decode().strip(),original_scientific_source=SCI,original_scientific_run=RUN,original_HTTP_id=entry['id'],original_HTTP_sha256=http_digest,compiler_sha256=pin,optimization=opt,positive_cases=fresh['positive_cases'],negative_cases=fresh['negative_cases'],actual_soil_parent_frames=fresh['actual_soil_parent_frames'],actual_phase_parent_frames=fresh['actual_phase_parent_frames'],maximum_soil_cell_J_cm2=fresh['maximum_soil_cell_J_cm2'],maximum_phase_energy_J_m2=fresh['maximum_phase_energy_J_m2'],maximum_whole_external_energy_J_m2=fresh['maximum_whole_external_energy_J_m2'],original_numerical_compilation_actor=ob['actual_source'],original_numerical_HTTP_id=int(aid),original_numerical_HTTP_sha256=H(old_http),retained_numerical_objects=6,new_compile_link_invocations=3,original_E32_zero_atmosphere_JOINT12_fields_bit_exact=True,original_generic_case_timing_flag_retained_with_exact_metadata_correction=True,compiler_executions=0,model_periods_executed=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--path',type=pathlib.Path,required=True);p.add_argument('--sha',required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();read(a.path,a.sha,a.output)
