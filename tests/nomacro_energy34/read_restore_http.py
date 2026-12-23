"""Read original zero-day native decoder proof; no compiler/executable invocation."""
import argparse,hashlib,io,json,pathlib,stat,struct,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy34.restore_consumer import BASE,ADDED,tree
from tests.nomacro_energy34.retained import WIN
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def read(path,sha,producer,artifact,original,output):
 body=path.read_bytes();assert H(body)==sha;z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
 assert len(z.namelist())==len(set(z.namelist()));output.mkdir(exist_ok=False,parents=True)
 for q in z.infolist():
  assert not q.filename.startswith('/') and '\\' not in q.filename and ':' not in q.filename and '..' not in pathlib.PurePosixPath(q.filename).parts and not stat.S_ISLNK(q.external_attr>>16)
 source=json.loads(z.read('SOURCE.json'));r=json.loads(z.read('RESULT.json'));raw=json.loads(z.read('controls/RESULT.json'))
 assert source['actual_head']==r['actual_reader_source']==raw['actual_reader_source']==producer
 assert source['original_source']==r['original_scientific_source']==r['actual_binary_build_source']==raw['actual_binary_build_source']==BASE
 old,produced=tree(BASE),tree(producer)
 for n,h in old.items():assert produced.get(n)==h,n
 assert {n.decode() for n in set(produced)-set(old)}==ADDED and source['old_entries_preserved']==len(old) and source['actual_new_paths']==sorted(ADDED)
 for name in ['decoder.py','restore_consumer.py']:
  p='tests/nomacro_energy34/'+name;assert git('cat-file','blob',producer+':'+p)==git('cat-file','blob','HEAD:'+p)
 manifest=json.loads(git('cat-file','blob',producer+':integration/nomacro-energy34/ORIGINAL_NATIVE_INPUTS.json'))
 assert manifest['original_source']==BASE and manifest['original_run']==48218157890
 mainbytes=original.read_bytes();main=zipfile.ZipFile(io.BytesIO(mainbytes));assert main.testzip() is None;build=json.loads(main.read('build/BUILD.json'))
 pin=build['compiler_sha256'];opt=build['optimization'];context='ENERGY34-'+('windows-latest' if pin==WIN else 'ubuntu-latest')+'-'+opt;record=manifest['contexts'][context]
 assert record['original_HTTP_sha256']==H(mainbytes)==source['original_HTTP_sha256']==r['original_HTTP_sha256'] and record['original_bytes']==len(mainbytes)
 assert record['artifact']==source['original_artifact']==r['original_native_artifact'] and record['files']=={q.filename:dict(bytes=q.file_size,sha256=H(main.read(q.filename))) for q in main.infolist() if not q.is_dir()}
 assert source['original_input_files']==r['original_input_files']==len(record['files'])==554
 assert source['compiler_sha256']==r['compiler_sha256']==pin and source['optimization']==r['optimization']==opt
 assert all(source[k]==r[k]==0 for k in ['compiler_executions','model_day_executions'])
 exe='energy34-donor.exe' if pin==WIN else 'energy34-donor';assert H(main.read('build/'+exe))==build['donor_sha256']==r['donor_sha256']==raw['donor_sha256']
 expected=[('outer-model',1,'Foreign nonmacro checkpoint'),('binding',1,'E34 foreign native owner'),('invalid-availability',1,'E34 invalid native temperature availability'),('cold-missing-temperature',1,'E34 missing active phase temperature'),('empty-active-temperature',2,'E34 empty phase temperature'),('empty-nonzero-temperature',2,'E34 empty phase temperature'),('negative-phase-mass',1,'E34 phase mass domain'),('mass-join',1,'E34 original total/phase mass join'),('cold-liquid-nonequilibrium',1,'E34 non-equilibrium native phase'),('temperature-range',1,'E34 non-equilibrium native phase'),('clock',1,'E34 native clock/day'),('origin-ledger',1,'E34 imported full origin ledger'),('trailing',1,'Trailing nonmacro checkpoint bytes')]
 assert r['actual_refusals']==raw['actual_refusals']==13 and set(r['controls'])==set(raw['controls'])=={n for n,_,_ in expected}
 records={}
 for name,cut,message in expected:
  q=r['controls'][name];assert q==raw['controls'][name] and q['expected_refusal']==message and q['cut']==cut and q['returncode']!=0
  cp=zipfile.ZipFile(io.BytesIO(main.read(f'full/accepted-column-1-day-{cut}.zip')));assert cp.testzip() is None;b=bytearray(cp.read('macro.bin'));i=b.index(b'S5SE3401')
  # Independent field-oriented mutation specification of the actual format.
  doubles={'empty-nonzero-temperature':(192,1.),'negative-phase-mass':(176,-1.),'mass-join':(184,5.),'temperature-range':(192,-60.)}
  flags={'invalid-availability':2,'cold-missing-temperature':0,'empty-active-temperature':1}
  if name=='outer-model':b[:8]=b'S5EW3001'
  elif name=='binding':b[i+8]=48 if b[i+8]!=48 else 49
  elif name in doubles:
   offset,value=doubles[name];struct.pack_into('<d',b,i+offset,value)
  elif name in flags:struct.pack_into('<i',b,i+200,flags[name])
  elif name=='cold-liquid-nonequilibrium':
   for offset,value in [(104,.001),(176,.01),(184,5.99)]:struct.pack_into('<d',b,i+offset,value)
  elif name=='clock':struct.pack_into('<d',b,i+88,struct.unpack_from('<d',b,i+88)[0]+1.)
  elif name=='origin-ledger':b[i+126]^=1
  else:assert name=='trailing';b+=b'X'
  prefix='controls/'+name+'/'
  assert z.read(prefix+'macro-origin.bin')==b and H(b)==q['actual_native_sha256']
  stderr=z.read(prefix+'donor.stderr');stdout=z.read(prefix+'donor.stdout');assert message.encode() in stderr and H(stderr)==q['stderr_sha256'] and b'HYBRID_READY' not in stdout
  assert prefix+'energy08-trace.txt' not in z.namelist() and prefix+'macro.bin' not in z.namelist()
  assert q['actual_accepted_model_intervals']==0 and not q['new_public_native_opened'] and q['input_disk_bytes_unchanged']
  records[name]=dict(expected_refusal=message,actual_native_sha256=H(b),actual_returncode=q['returncode'],actual_accepted_intervals=0)
 assert r['all_original_input_bytes_unchanged'] and not r['universal_private_inprocess_restore_rollback_qualified'] and not r['whole_SWAP_energy_qualified']
 result=dict(status='ORIGINAL_NATIVE_DECODER_HTTP_SOURCE_BINARY_AND_THIRTEEN_ZERO_DAY_REFUSAL_BYTES_CUSTODY_PASS',actual_reader_source=git('rev-parse','HEAD').decode().strip(),actual_consumer_source=producer,actual_original_scientific_source=BASE,artifact=str(artifact),archive_sha256=sha,original_native_artifact=record['artifact'],original_native_HTTP_sha256=H(mainbytes),compiler_sha256=pin,optimization=opt,actual_refusals=len(records),controls=records,all_original_input_files=554,all_original_binaries_unchanged=True,compiler_executions=0,model_day_executions=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items() if k!='controls'});return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--path',type=pathlib.Path,required=True);p.add_argument('--sha',required=True);p.add_argument('--producer',required=True);p.add_argument('--artifact',required=True);p.add_argument('--original',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();read(a.path,a.sha,a.producer,a.artifact,a.original,a.output)
