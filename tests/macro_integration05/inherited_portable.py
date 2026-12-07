"""Read actual CI ZIP members and compiler/source-bound native proof, no model."""
import argparse,functools,hashlib,json,re,subprocess,zipfile
from pathlib import Path
from evidence import ROOT
def sha(path):return digest(Path(path).read_bytes())

def digest(b):return hashlib.sha256(b).hexdigest()
_SOURCE={}
def source_blob(source,path):
 # Pure immutable-object batch read, never a changed HEAD or Git namespace.
 # Source and every requested object retain their actual original identities.
 if source not in _SOURCE:
  assert re.fullmatch('[0-9a-f]{40}',source)
  names=subprocess.check_output(['git','ls-tree','-r','--name-only','-z',source,'--','src','tests/macro_core','tests/fapp','tests/fsi'],cwd=ROOT).split(b'\0')
  names=[n.decode()for n in names if n]
  raw=subprocess.run(['git','cat-file','--batch'],input=b''.join((source+':'+p+'\n').encode()for p in names),cwd=ROOT,capture_output=True,check=True).stdout
  at=0;values={}
  for name in names:
   end=raw.index(b'\n',at);oid,kind,size=raw[at:end].split();assert kind==b'blob';size=int(size);body=raw[end+1:end+1+size]
   assert hashlib.sha1(b'blob '+str(size).encode()+b'\0'+body).hexdigest()==oid.decode()
   assert raw[end+1+size:end+2+size]==b'\n';at=end+2+size;values[name]=body
  assert at==len(raw);_SOURCE[source]=values
 return _SOURCE[source][path]
def main():
 p=argparse.ArgumentParser();p.add_argument('--raw',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--manifest',type=Path,help='Exact actual run/source/artifact identities; omitted retains the historical v4 selection');a=p.parse_args()
 out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
 source='7d87e9a8ddb6c0be22203ce93163e0bf19882b06'
 hosts=[('ubuntu',15903437155,'0a0dfe069205ee02bc0828e9a75cafd17e07bd7db6f552589b5bf0746e28cb6b'),('windows',15902968191,'abbaee1860098a6adf9844b5035852adc90e76e36f296e6558a9a75ce98de1d2')]
 result=dict(source_head=source,run_id=47453693494,scope='Actual dual-host bounded optional core common-arithmetic artifacts; no original Andelst/thermal/canonical admission inheritance.',hosts={},complete=False,canonical_admitted=False,full_macro_goal_achieved=False)
 selection=None
 if a.manifest:
  selection=json.loads(a.manifest.read_text());source=selection['source_head'];assert len(source)==40
  assert set(selection['hosts'])=={'ubuntu','windows'}
  hosts=[(host,row['artifact_id'],row['sha256'])for host,row in selection['hosts'].items()]
  result.update(source_head=source,run_id=selection['run_id'],selection_manifest_sha256=sha(a.manifest),physical_operator=selection['physical_operator'])
 stub=source_blob(source,'tests/macro_core/science03_fmr_material_stubs.f90').decode().replace('\r\n','\n')
 for host,artifact,expected in hosts:
  archive=a.raw/(selection['hosts'][host]['raw_directory']if selection else'portable-ci-'+host+'-278')/'artifact.zip';assert sha(archive)==expected
  report=dict(artifact_id=artifact,archive_sha256=expected,receipts={},recovered_generated_input_bytes=[])
  with zipfile.ZipFile(archive)as z:
   assert z.testzip()is None
   main=json.loads(z.read('result.json'));assert main['complete']and main['source_head']==source and main['own_cold_and_O0_O2_native_exact']
   if selection:assert main['physical_operator']==selection['physical_operator']
   for opt in ('O0','O2'):
    for family in ('default','representative','independent'):
     prefix=opt+'/'+family+'/';body=z.read(prefix+'result.json');d=json.loads(body)
     assert d['complete']and digest(body)==main['routes'][opt+'-'+family]['receipt_sha256']
     assert all(x in d['flags']for x in ('-'+opt,'-ffp-contract=off','-march=x86-64','-mtune=generic'))
     for name,item in d['files'].items():
      b=z.read(prefix+name);assert len(b)==item.get('bytes',len(b))and digest(b)==item['sha256']
     calls=d['runs'];assert all(x['returncode']==0 and x['seconds']<=20 for x in calls.values())
     report['receipts'][opt+'-'+family]=dict(sha256=digest(body),compiler_sha256=d['compiler_sha256'],actual_native_calls=len(calls),maximum_native_seconds=max(x['seconds']for x in calls.values()),all_recorded_native_bodies_verified=True)
     if family!='default':
      assert d['consistent_matrix_phase']
      if selection and selection['physical_operator']=='hydraulic-potential-wall-v5':assert d['hydraulic_potential_wall']
      generated_name='representative_core.f90'if family=='representative'else'independent_application.f90'
      if family=='representative':
       # The representative producer's actual generated filename is recorded.
       candidates=[name for name in z.namelist()if name.startswith(prefix)and name.endswith('.f90')]
       assert any(digest(z.read(name))==d['generated_source_sha256']for name in candidates)
      else:
       item=next(x for x in d['objects']if x['source'].endswith('priority04_core_case.f90'))
       assert digest(z.read(prefix+generated_name))==item['source_sha256']
      generated=stub
      if family=='independent':
       generated=generated.replace('[-0.5d0, -1.5d0]','[-2.5d0, -7.5d0]').replace('[1.0d0, 1.0d0]','[5.0d0, 5.0d0]').replace('[0.5d0,1.0d0,1.0d0]','[2.5d0,5.0d0,5.0d0]')
      else:
       for field,values in [('z(numnod)',[-2.5,-7.5]),('dz(numnod)',[5.,5.]),('disnod(numnod+1)',[2.5,5.,5.])]:
        generated=re.sub(r'(real\(8\), parameter :: '+re.escape(field)+r' = )[^\n]+',lambda m:m[1]+'['+','.join(repr(float(x))+'d0'for x in values)+']',generated)
      item=next(x for x in d['objects']if x['source'].endswith('science03_fmr_material_stubs.f90'))
      candidates=[generated.encode(),generated.replace('\n','\r\n').encode()]
      actual=next((x for x in candidates if digest(x)==item['source_sha256']),None);assert actual is not None,(host,opt,family,'generated soil input bytes do not match actual compiled input hash')
      saved=out/(digest(actual)+'.f90')
      if saved.exists():assert saved.read_bytes()==actual
      else:saved.write_bytes(actual)
      report['recovered_generated_input_bytes'].append(dict(route=opt+'-'+family,path=saved.name,sha256=digest(actual),role='Storage recovery of exact compiler-input bytes, hash-matched to actual original CI compile receipt; no model replay or new qualification result.'))
   for family in ('default','representative','independent'):
    left=json.loads(z.read('O0/'+family+'/result.json'));right=json.loads(z.read('O2/'+family+'/result.json'));assert left['files']==right['files']
   if selection and selection.get('canonical_owners'):
    assert main['affected_canonical_owner_gates_complete']
    root_results=[];bootstrap_results=[]
    for opt in ('O0','O2'):
     prefix=opt+'/canonical-root/';body=z.read(prefix+'result.json');d=json.loads(body)
     assert d['complete']and d['source_head']==source and digest(body)==main['routes'][opt+'-canonical-root']['receipt_sha256']
     assert {x['case']for x in d['records']}=={'root_contract','root_oxygen'}
     science=[]
     for i,event in enumerate(d['events']):
      assert event['returncode']==0 and event['wall_seconds']<=event['limit_seconds']
      if len(event['command'])==1:
       actual=z.read(prefix+f'{i:05d}-science.stdout');assert digest(actual)==event['stdout_sha256']and event['limit_seconds']==20;science.append(digest(actual))
     assert science==[x['stdout_sha256']for x in d['records']]
     for record in d['records']:
      assert record['execution_seconds']<=20
      for name,expected_source in record['inputs'].items():assert digest(z.read(prefix+expected_source+'-'+Path(name).name))==expected_source
     root_results.append(d)
     report['receipts'][opt+'-canonical-root']=dict(sha256=digest(body),actual_native_calls=2,maximum_native_seconds=max(x['execution_seconds']for x in d['records']),all_science_output_and_input_bodies_verified=True)
     prefix=opt+'/canonical-bootstrap/';body=z.read(prefix+'result.json');d=json.loads(body)
     assert d['complete']and d['caller_no_inline']and d['source_head']==source and digest(body)==main['routes'][opt+'-canonical-bootstrap']['receipt_sha256']
     assert d['run']['returncode']==0 and d['run']['seconds']<=20 and '-fopenmp'in d['flags']
     recipe=source_blob(source,'tests/fapp/run_ppa_wu01_production_application_bootstrap.sh').decode();common=re.search(r'^COMMON=\((.*?)\)',recipe,re.M|re.S).group(1).split()
     assert [x for x in d['flags']if not x.startswith(('-I','-J'))]==common+['-'+opt]
     for row in d['objects']:
      assert row['compile']['returncode']==0
      probe=row['source']=='tests/fapp/test_ppa_wu01_production_application_bootstrap.f90'
      assert ('-fno-inline'in row['compile']['argv'])==probe
      cap=60 if probe or any(x in row['source']for x in ('mod_fmr_production_application_bootstrap','mod_fmr_serialized_reference_backend'))else 20
      assert row['compile']['seconds']<=cap
      original=source_blob(source,row['source'])
      assert row['source_sha256']in{digest(original),digest(original.replace(b'\r\n',b'\n').replace(b'\n',b'\r\n'))}
      if probe or row['source']=='tests/fsi/fsi04_real_headcalc_stubs.f90':assert digest(z.read(prefix+row['source_sha256']+'-'+Path(row['source']).name))==row['source_sha256']
     bootstrap_results.append(d)
     report['receipts'][opt+'-canonical-bootstrap']=dict(sha256=digest(body),actual_native_calls=1,maximum_native_seconds=d['run']['seconds'],actual_unchanged_fourcell_owner_source_verified=True,kernel_flags_original_OpenMP=True,caller_inlining_suppressed_only=True)
    assert {x['case']:x['stdout_sha256']for x in root_results[0]['records']}=={x['case']:x['stdout_sha256']for x in root_results[1]['records']}
    assert bootstrap_results[0]['stable_lines']==bootstrap_results[1]['stable_lines']
    report['affected_canonical_owner_gates_verified']=True
   report['own_cold_and_O0_O2_native_exact']=True
  result['hosts'][host]=report
 result['complete']=True;(out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print('ACTUAL_DUAL_HOST_BOUNDED_CORE_ARTIFACTS_VERIFIED')
if __name__=='__main__':main()
