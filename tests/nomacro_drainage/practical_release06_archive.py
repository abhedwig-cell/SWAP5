"""Independent read of original CI HTTP ZIP bytes; no model/compiler execution."""
import argparse,fnmatch,hashlib,io,json,re,sys,zipfile
from decimal import Decimal,localcontext
from pathlib import Path,PurePosixPath
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'nomacro_scheduled_subsurface'))
from original_output_files import compare as compare_output

SOURCE='820f3192bf5712bc3cfd5863357d44f4910d2daf'
H=lambda raw:hashlib.sha256(raw).hexdigest()

class View:
 def __init__(self,archive,path):self.archive,self.path=archive,path.rstrip('/')
 def __truediv__(self,name):return View(self.archive,self.path+'/'+name)
 @property
 def name(self):return PurePosixPath(self.path).name
 @property
 def suffix(self):return PurePosixPath(self.path).suffix
 def read_bytes(self):return self.archive.read(self.path)
 def read_text(self,encoding='utf8'):return self.read_bytes().decode(encoding)
 def glob(self,pattern):
  prefix=self.path+'/'
  return [View(self.archive,name) for name in self.archive.namelist() if name.startswith(prefix) and '/' not in name[len(prefix):] and fnmatch.fnmatchcase(name[len(prefix):],pattern)]

def native(archive,name):
 with zipfile.ZipFile(io.BytesIO(archive.read(name))) as checkpoint:
  assert checkpoint.testzip() is None
  return {key:checkpoint.read(key) for key in ('result.end','macro.bin')},json.loads(checkpoint.read('checkpoint.json'))['receipt']

def audit(archive,prefix,start,end):
 raw=archive.read(prefix+'/daily.jsonl');rows=[json.loads(line) for line in raw.splitlines()]
 assert [r['day'] for r in rows]==list(range(start+1,end+1))
 with localcontext() as context:
  context.prec=100;maximum=solute_max=prefix_max=total=Decimal(0)
  for line in raw.splitlines():
   row=json.loads(line,parse_float=Decimal)
   water=sum(row['stock_start_cm'])-sum(row['stock_end_cm'])+sum(row['external_flux_cm'][:7])-sum(row['external_flux_cm'][7:])
   assert row['committed'] is True and abs(water)<=Decimal('1e-10') and abs(row['kernel_residual_cm'])<=Decimal('1e-10')
   maximum=max(maximum,abs(water));total+=water;prefix_max=max(prefix_max,abs(total))
   if 'solute_ledger_mg_cm2' in row:
    ledger=row['solute_ledger_mg_cm2'];assert len(ledger)==9
    solute=row['solute_end_mg_cm2']-row['solute_start_mg_cm2']-sum(ledger[2:5])+sum(ledger[5:8])
    assert abs(solute)<=Decimal('1e-10');solute_max=max(solute_max,abs(solute))
 stdout=archive.read(prefix+'/original/donor.stdout')
 assert list(map(int,re.findall(rb'^HYBRID_DAY_RETURN\s+(\d+)\s+',stdout,re.M)))==list(range(start+1,end+1))
 assert b'Swap normal completion!' in stdout
 diagnostics=[]
 for name in archive.namelist():
  if name.startswith(prefix+'/') and PurePosixPath(name).suffix.lower() in ('.wrn','.war','.log','.err','.stdout'):
   body=archive.read(name);assert b'No convergence was reached' not in body,name;diagnostics.append(dict(member=name,sha256=H(body)))
 assert diagnostics
 return rows,dict(actual_rows_sha256=H(raw),water_daily_max_cm=str(maximum),water_prefix_max_cm=str(prefix_max),solute_daily_max_mg_cm2=str(solute_max),stronger_prefix_bound_claimed=False,actual_original_diagnostics=diagnostics)

def verify(path,digest,optimization):
 body=path.read_bytes();assert H(body)==digest
 with zipfile.ZipFile(io.BytesIO(body)) as archive:
  assert archive.testzip() is None
  inventory={name:dict(bytes=len(raw),sha256=H(raw)) for name in archive.namelist() if not name.endswith('/') for raw in [archive.read(name)]}
  q=json.loads(archive.read('release06-proof/QUALIFICATION.json'))
  assert q['source']==SOURCE and q['optimization']==optimization
  assert q['status']=='FULL_PERIODS_OWN_NATIVE_COLD_NONEMPTY_OUTPUT_INDEPENDENT_LEDGERS_PUBLIC_TRANSACTIONS_PASS'
  assert q['projects']==['grass','hupsel','saltfarm'] and len(q['applications'])==3
  assert all(event['returncode']==0 for event in q['events'])
  package=archive.read('release06-source.zip');assert H(package)=='6057d85db16578db4179e77fd246d4f53e547dcf881da2aaf145421c420ad47c'
  with zipfile.ZipFile(io.BytesIO(package)) as source:
   manifest=json.loads(source.read('RELEASE_MANIFEST.json'));assert manifest['source_commit']==SOURCE
   for name,pin in manifest['files'].items():assert H(source.read(name))==pin,name
  prepared=json.loads(archive.read('release06-proof/provider/PREPARED.json'))
  for name,pin in prepared['provider_files'].items():assert H(archive.read('release06-proof/provider/'+name))==pin,name
  result=[]
  for name,last,date in [('grass',1827,'1980-01-01'),('hupsel',1096,'2002-01-01'),('saltfarm',1461,'2012-01-01')]:
   prefix='release06-proof/'+name;build=json.loads(archive.read(prefix+'-build/BUILD.json'));identity=build['identity']
   assert '-'+optimization in identity['kernel_flags'] and '-'+optimization in identity['donor_flags']
   for unit,pin in identity['donor_generated'].items():assert H(archive.read(prefix+'-build/'+unit))==pin,unit
   for unit,pin in identity['donor_objects'].items():assert H(archive.read('release06-proof/provider/build/swap-obj/'+unit))==pin,unit
   full,science=audit(archive,prefix+'-full',0,last);cold,cold_science=audit(archive,prefix+'-cold',2,last);short,_=audit(archive,prefix+'-prefix',0,2)
   physical=lambda row:{k:v for k,v in row.items() if k not in ('column','revision')}
   assert list(map(physical,short))==list(map(physical,full[:2]))
   assert list(map(physical,cold))==list(map(physical,full[2:]))
   assert native(archive,prefix+f'-full/accepted-column-1-day-{last}.zip')[0]==native(archive,prefix+f'-cold/accepted-column-1-day-{last}.zip')[0]
   selected=identity['original_output'] if name!='saltfarm' else dict(flprintdt=False,nprintday=1)
   outputs=compare_output(View(archive,prefix+'-full/original'),View(archive,prefix+'-cold/original'),selected,2,last,date)
   assert outputs and sum(row['continuation_records'] for row in outputs.values())>0
   for day,owner in [(1,'transaction'),(2,'recovered')]:
    direct,receipt=native(archive,prefix+f'-{owner}/accepted-column-1-day-{day}.zip')
    for key,value in receipt.items():
     if key not in ('column','revision','candidate_only','coupling'):assert value==full[day-1][key],(name,day,key)
    for trial in (1,2):assert native(archive,prefix+f'-{owner}/trial-{trial}/accepted-column-1-day-{day}.zip')[0]==direct
   assert native(archive,prefix+'-recovered/accepted-column-1-day-2.zip')[0]==native(archive,prefix+'-prefix/accepted-column-1-day-2.zip')[0]
   result.append(dict(project=name,days=last,optimization=optimization,independent_full=science,independent_cold=cold_science,entire_physical_suffix_exact=True,entire_native_endpoint_exact=True,nonempty_original_outputs=outputs,actual_four_private_trial_native_replays_and_public_recovery_exact=True,actual_BUILD_sha256=H(archive.read(prefix+'-build/BUILD.json'))))
 return dict(status='INDEPENDENT_ORIGINAL_HTTP_ARTIFACT_ALL_MEMBERS_SOURCES_FULL_PERIODS_NATIVE_OUTPUT_LEDGERS_AND_PUBLIC_TRANSACTIONS_PASS',source=SOURCE,artifact_sha256=digest,artifact_bytes=len(body),artifact_member_inventory=inventory,applications=result,compiler_executions=0,model_executions=0,whole_scientific_equivalence='NOT_QUALIFIED',general_release_admission=False)

def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--artifact',type=Path,required=True);parser.add_argument('--artifact-sha256',required=True)
 parser.add_argument('--optimization',choices=('O0','O2'),required=True);parser.add_argument('--report',type=Path,required=True)
 args=parser.parse_args();q=verify(args.artifact,args.artifact_sha256,args.optimization)
 args.report.write_text(json.dumps(q,indent=2)+'\n');print(q['status'],len(q['applications']))
if __name__=='__main__':main()
