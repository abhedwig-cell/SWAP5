"""Read-only actual four-file observation; no crop-body decoder or continuation."""
import argparse,hashlib,json,os,shutil,struct,subprocess,sys
from pathlib import Path
from native_build_snapshot import snapshot_sources
ROOT=Path(__file__).resolve().parents[2]
os.environ['PYTHONDONTWRITEBYTECODE']='1'


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def run(out,checkpoint,pin_path,case_manifest):
 out.mkdir(exist_ok=False)
 pin=json.loads(pin_path.read_text());manifest=json.loads(case_manifest.read_text())
 assert pin['identity']==manifest['identity']
 assert pin['input_sha256']==manifest['files']
 original={suffix:checkpoint.with_suffix('.'+suffix) for suffix in ('b2state','winter','canopy','crop')}
 # Path.with_suffix retains last_accepted basename and only replaces its suffix.
 before={str(p):sha(p) for p in original.values()}
 copies=out/'literal-C1-copy';copies.mkdir()
 paths=[]
 for suffix,p in original.items():
  q=copies/p.name;q.write_bytes(p.read_bytes());paths.append(q)
 raw=paths[0].read_bytes()
 assert struct.unpack_from('<i',raw,16)[0]==2,'Prototype test expects native v2 header'
 configuration=struct.unpack_from('<q',raw,112)[0]
 identity=pin['identity'];image=pin['native_build_manifest']['image_identity']
 sources={Path(p):manifest['files'][name] for name,p in manifest['native_input_paths'].items()}
 for p in (case_manifest.parent/'vegetation').glob('*.in'):sources[p]=sha(p)
 assert all(sha(p)==h for p,h in sources.items())
 originals_before={str(p):sha(p) for p in sources}
 # One tiny source copy supports a refusal control without touching inputs.
 phase=Path(manifest['native_input_paths']['phase.in']);phase_copy=out/'literal-phase.in';phase_copy.write_bytes(phase.read_bytes())
 sources[phase_copy]=sources.pop(phase)
 source_hashes={str(p):h for p,h in sources.items()}
 files={str(p):sha(p) for p in paths}
 def spec(name,case=identity,img=image,cfg=configuration,hashes=None):
  target=out/(name+'.spec');data=['B2_COMPONENT_OBSERVATION_SPEC_V1',case,img,str(cfg)]
  use=hashes or files
  data.extend(use[str(p)]+' '+str(p) for p in paths);data.append(str(len(sources)))
  data.extend(h+' '+str(p) for p,h in sources.items());target.write_text('\n'.join(data)+'\n');return target
 driver=ROOT/'tests/b2-native/checkpoint_observation_driver.f90'
 closure=subprocess.check_output([sys.executable,'-B',str(ROOT/'tests/support/augment_bartholomeus_backend_sources.py'),'--all',str(driver)],cwd=ROOT,text=True).splitlines()
 forbidden=('mod_b2_kernel_state_adapter','mod_b2_seasonal_coupled_interval','mod_b2_vegetation_image_identity','mod_b2_vegetation_column_owner','mod_wofost_crop_native_codec')
 assert not any(any(x in key for x in forbidden) for key in closure),'Unexpected crop/kernel/runtime dependency'
 results={};controls={};source_sets={}
 for opt in ('O0','O2'):
  build=out/opt;build.mkdir();frozen,hashes=snapshot_sources(ROOT,build,closure,'observation');source_sets[opt]=hashes
  exe=build/'observe.exe';command=['gfortran','-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-ffpe-trap=invalid,zero,overflow',*frozen,'-o',str(exe)]
  c=subprocess.run(command,cwd=build,capture_output=True,text=True);assert c.returncode==0,c.stderr
  def execute(name,specification,expected):
   a=subprocess.run([str(exe),str(specification)],cwd=out,capture_output=True,text=True)
   (build/(name+'.stdout')).write_text(a.stdout);(build/(name+'.stderr')).write_text(a.stderr)
   assert f'OBS_STATUS           {expected}' in a.stdout,(name,a.stdout,a.stderr)
   assert (a.returncode==0)==(expected==0)
   return a.stdout
  positive=execute('actual',spec('actual'),0)
  assert 'COMPONENT_ONLY_OBSERVATION' in positive and 'CROP_BODY_UNAVAILABLE T' in positive
  negatives={}
  bad=dict(files);bad[str(paths[0])]='0'*64
  negatives['wrong-file-SHA']=execute('wrong-hash',spec('wrong-hash',hashes=bad),2)
  negatives['wrong-recorded-case']=execute('wrong-case',spec('wrong-case',case='0'*64),5)
  negatives['wrong-recorded-image']=execute('wrong-image',spec('wrong-image',img='0'*64),5)
  negatives['wrong-physical-configuration']=execute('wrong-config',spec('wrong-config',cfg=configuration^1),4)
  saved=paths[1].read_bytes();corrupt=bytearray(saved);corrupt[100]^=1;paths[1].write_bytes(corrupt)
  changed=dict(files);changed[str(paths[1])]=sha(paths[1])
  negatives['wrong-CRC-with-matching-SHA']=execute('wrong-crc',spec('wrong-crc',hashes=changed),3)
  paths[1].write_bytes(saved)
  phase_raw=phase_copy.read_bytes();phase_copy.write_bytes(phase_raw+b'CHANGED_COMPONENT_NEGATIVE_ONLY\n')
  negatives['wrong-source-input-SHA']=execute('wrong-source',spec('wrong-source'),2)
  phase_copy.write_bytes(phase_raw)
  assert execute('actual-repeat',spec('actual-repeat'),0)==positive
  results[opt]=dict(executable_sha256=sha(exe),command=command,positive_stdout=positive,negative_controls=negatives)
 assert source_sets['O0']==source_sets['O2']
 original_readers=('src/adapter/mod_b2_restart_file.f90','src/runtime/mod_b2_interval_state.f90',
                   'src/runtime/mod_b2_winter_state.f90')
 for key in original_readers:
  assert source_sets['O0'][key]==pin['native_build_manifest']['source_sha256'][key], 'Original public reader changed: '+key
 assert results['O0']['positive_stdout']==results['O2']['positive_stdout']
 assert all(sha(Path(p))==h for p,h in before.items())
 assert all(sha(Path(p))==h for p,h in originals_before.items())
 assert all(sha(Path(p))==h for p,h in files.items())
 receipt=dict(status='ACTUAL_COMPONENT_ONLY_PHYSICAL_OBSERVATION_PASS',scope='Read-only detached physical data; authenticated crop fixed header; crop BODY unavailable; no kernel/admission/restart or continuation',
  original_checkpoint_sha256=before,original_execution_pin_sha256=sha(pin_path),original_case_manifest_sha256=sha(case_manifest),
  expected_recorded_image=image,expected_case=identity,expected_configuration=configuration,
  source_input_sha256=source_hashes,source_sha256=source_sets['O0'],same_source_files=len(source_sets['O0']),
  results=results,physical_native_words_O0_O2_exact=True,all_originals_unchanged=True,source_inputs_unchanged=True,
  original_public_readers_byte_exact=True,
  production_image_guards_modified=False,crop_body_decoded=False,committed_kernel_constructed=False)
 (out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({k:v for k,v in receipt.items() if k not in ('results','source_sha256','source_input_sha256')},indent=2))


if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for name in ('output','checkpoint','execution_pin','case_manifest'):p.add_argument(name,type=Path)
 a=p.parse_args();run(a.output.resolve(),a.checkpoint.resolve(),a.execution_pin.resolve(),a.case_manifest.resolve())
