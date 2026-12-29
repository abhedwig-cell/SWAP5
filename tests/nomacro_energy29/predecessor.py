"""Read sealed E28 actual admission/HTTP evidence; never replay an old owner."""
import copy,hashlib,io,json,pathlib,subprocess,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()
CODE='652040ee0f512f8b0d47c60eb5218c29696a5c13'
META='703cafc9ae86524593a1919193d33cb7e1dda7de'
P='a1b92baadcd1df91963de3ce7c1afd7aa0061ab0'
C='512ea07c092e3a89ff00a87c72d5adc3e0f31d4b'
S='c23adfe17704c4ee81316a9240eb9fb29e7eef8d'
M='ac0c25a3cf5bcc7328e8a509aa67a6144298c3c3'
BASE='f783ec39478ed50db22899217f21ee21c130ebdc'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def archive(ref,path,pin):
 body=git('cat-file','blob',ref+':'+path);assert H(body)==pin
 z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
 mf=json.loads(z.read('MANIFEST.json'))
 for n,p in mf['files'].items():
  b=z.read(n);assert len(b)==p['bytes'] and H(b)==p['sha256']
 return z,mf
def verify():
 z,mf=archive(CODE,'integration/nomacro-energy28/AUDIT/ENERGY28_CODE_ADMISSION_RAW_V1.zip','61d32cfd2c2697e47b851ea6c0e511d87e7e449b28b4c72c499e5f3b226cd9ce')
 actors={}
 for label,ref in [('C',C),('S',S),('M',M)]:
  assert z.read('actual-commit-bodies/'+label+'.commit')==git('cat-file','commit',ref)
  report=json.loads(z.read('actors/'+label+'/'+label+'.json'));assert report['actual_head']==report['scope']['actual_head']==ref
  assert report['actual_tree']==git('rev-parse',ref+'^{tree}').decode().strip()
  assert report['bounded_complete_day_positive_ice_bare_warm_G0_application_qualified']
  assert not report['whole_SWAP_energy_qualified'] and not report['nonzero_contact_application_qualified']
  normalized=copy.deepcopy(report);normalized['actual_head']=normalized['scope']['actual_head']='ACTUAL_ACTOR_SEPARATELY_CHECKED';actors[label]=normalized
 assert actors['C']==actors['S']==actors['M']
 assert git('show','-s','--format=%P',S).decode().split()==git('show','-s','--format=%P',M).decode().split()==[P,C]
 for label,member in [('S','audit/PR1926_SOURCE_HTTP.zip'),('M','audit/CANONICAL1926_SOURCE_HTTP.zip')]:
  inner=zipfile.ZipFile(io.BytesIO(z.read(member)));assert inner.testzip() is None
  original=json.loads(inner.read('modular-feedback/nomacro-energy28.json'))
  assert original==json.loads(z.read('actors/'+label+'/'+label+'.json'))
 meta,mm=archive(META,'integration/nomacro-energy28/AUDIT/ENERGY28_METADATA_SCOPE_V1.zip','232224d4f28caa63dcdc3d0cff5fa78932c76f3167616b2a49c89011f15fbb6f')
 changed=git('diff','--name-only',M,BASE).decode().splitlines()
 assert set(changed)=={'integration/nomacro-energy28/'+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
 status=json.loads(git('cat-file','blob',BASE+':integration/nomacro-energy28/STATUS.json'))
 assert status['canonical_admitted'] and status['qualified'] and not status['whole_SWAP_energy_qualified']
 return dict(status='SEALED_E28_ACTUAL_C_GENUINE_S_M_AND_ORIGINAL_CI_HTTP_EXACT_REUSED',code_archive_data=CODE,metadata_archive_data=META,actual_C=C,actual_S=S,actual_M=M,actual_metadata_M=BASE,original_scientific_source=mf['original_scientific_source'],original_scientific_run=mf['original_scientific_run'],original_scientific_data=mf['original_scientific_data'],old_owner_executed=False,old_owner_HEAD_projected=False,old_qualified_periods_repeated=0,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
if __name__=='__main__':print(json.dumps(verify()))
