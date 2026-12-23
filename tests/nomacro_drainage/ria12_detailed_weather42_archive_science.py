"""Independent archived detailed-weather RIA input, source, mass, native and public audit."""
from pathlib import Path
from contextlib import ExitStack
import argparse,hashlib,io,json,re,subprocess,sys,zipfile
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage')]
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from explicit_bottom9_archive_science import ReadView
from ria12_detailed_weather42_science import observe
from ria12_detailed_weather42_layout import layout,original_reader
from implicit_ria12_archive_science import transactions
from frost_boundary_convergence import require_convergence
SHA=lambda b:hashlib.sha256(b).hexdigest()
SOURCE='11866f49d13ec7d93138f7d5ea89ecb49816b195'
BASE='be576dd85e48e7d61366231c1bc5743c7238d0d7'

def native(store,prefix,profile,build,item,nodes):
    q=json.loads(store.get(prefix+'/RESULT.json'));build_digest=SHA(store.get(build+'/BUILD.json'))
    assert q['status']=='ACTUAL_ACTIVE_RIA_NATIVE_OWN_POSITIVE_ORIGINAL_READER_AND_REFUSALS_PASS_ZERO_MODEL_DAYS'
    assert q['model_days']==q['compiler_executions']==0 and q['actual_BUILD_sha256']==build_digest
    primary=store.get(profile+'/trajectory/accepted-column-1-day-15.zip')
    assert SHA(primary)==q['original_checkpoint_sha256']
    with zipfile.ZipFile(io.BytesIO(primary)) as z:raw=z.read('macro.bin')
    value=layout(raw,item,nodes)
    dump=store.get(prefix+'/original-reader/original-parameters-and-fixed-cache.bin')
    assert SHA(dump)==q['original_reader_dump_sha256']
    parameters,fixed=original_reader(dump,item)
    assert parameters==value['parameter_bits'] and fixed==value['fixed_cache']
    assert q['original_reader_parameters_and_fixed_cache_exact'] and q['genuine_own_positive_ready']
    assert store.get(prefix+'/genuine-own-positive/origin/macro.bin')==raw
    stdout=store.get(prefix+'/genuine-own-positive/donor.stdout');stderr=store.get(prefix+'/genuine-own-positive/donor.stderr')
    assert b'HYBRID_READY' in stdout and b'HYBRID_DAY_RETURN' not in stdout and not stderr
    attacks=[v['attack'] for v in q['refusals']]
    expected={'foreign-magic','truncated','trailing',*(f'paired-domain-{i}' for i in range(16)),'immutable-parameter-paired-bit','immutable-parameter-paired-nan','immutable-parameter-witness','immutable-input-temperature-paired-bit','immutable-input-temperature-paired-nan','immutable-input-temperature-witness','cache-definedness-pair','cache-definedness-witness'}
    expected|={*(f'weather-paired-domain-{i}' for i in range(8)),'weather-clock','weather-wet-nan','weather-dry-negative','weather-wet-witness','weather-dry-witness'}
    if item['VaporCond'] and not item['HeatOn']:expected|={'immutable-fixed-cache-paired-bit','immutable-fixed-cache-paired-nan','immutable-fixed-cache-witness'}
    if value['dynamic_cache_bytes']:expected|={'paired-cache-nan','cache-witness','paired-negative-cache-temperature'}
    assert len(attacks)==len(set(attacks)) and set(attacks)==expected
    for record in q['refusals']:
        root=prefix+'/'+record['attack'];mutant=store.get(root+'/origin/macro.bin')
        assert SHA(mutant)==record['mutant_sha256'] and mutant!=raw
        stdout=store.get(root+'/donor.stdout');stderr=store.get(root+'/donor.stderr')
        assert record['returncode'] not in (0,100) and SHA(stderr)==record['stderr_sha256']
        assert b'ERROR STOP' in stderr and b'HYBRID_READY' not in stdout and b'HYBRID_DAY_RETURN' not in stdout
    return dict(own_positive_ready=True,compiled_native_refusals=len(attacks),original_reader_parameters_and_fixed_cache_exact=True,original_reader_dump_sha256=SHA(dump),actual_binary_producer=q['actual_binary_producer_source'],model_days=0)


class ReferencedEvidence:
 def __init__(self,proof,stem,stack):
  self.actual=Archive(proof,stem,stack);self.record=self.actual.record
  self.prior=Archive(proof,'RIA12_DETAILED_WEATHER42_FIRST_WINDOWS_CONTEXT_FAILURES_AND_M40_BRIDGE_RAW_V1',stack)
  assert self.prior.record['sha256']=='ac5b1d96b384aec9eee573f4167339e3fbf0f30a400a83b8b77842f12f0a0356'
  assert self.record['retained_dependency']['sha256']==self.prior.record['sha256']
  self.names=self.record['logical_members'];self.cache={}
 def get(self,name):
  item=self.names[name]
  if 'stored' in item:raw=self.actual.get(item['stored'])
  else:
   ref=item['reference'];assert ref['archive']==self.prior.record['archive'].removesuffix('.zip') and ref['archive_sha256']==self.prior.record['sha256'] and ref['accepted_git']=='c1511e33f0bad2f816a87ddfad76138ab8ca127d'
   assert item['byte_identity_only_no_qualification_role_or_source_adoption']
   if ref['member'] not in self.cache:self.cache[ref['member']]=self.prior.get(ref['member'])
   raw=self.cache[ref['member']]
  assert len(raw)==item['bytes'] and SHA(raw)==item['sha256'];return raw


def input_identity(store,case,item,weather,weather_record,ria_raw):
 prefix='inputs/'+case;actual={}
 original_rows=[line for line in ria_raw.splitlines(keepends=True) if re.match(rb'(?i)^[ \t]*(CASE|IHWCKMODEL|HeatOn|VaporCond|RIA_\w+)[ \t]*=',line)]
 assert len(original_rows)==16 and [v.decode('cp1252') for v in original_rows]==item['literal_original_RIA_rows']
 appended=b'\n'+b''.join(original_rows);appended=appended.replace(b'HeatOn = .FALSE.',b'HeatOn = .TRUE.')
 if item['VaporCond']:appended=appended.replace(b'VaporCond = .FALSE.',b'VaporCond = .TRUE.')
 for name,record in item['files'].items():
  member=record['original_weather_member'];before=weather.read(member);wm=weather_record['members'][member]
  assert SHA(before)==record['original_sha256']==wm['sha256'] and len(before)==wm['bytes']
  raw=store.get(prefix+'/'+name);assert SHA(raw)==record['actual_sha256']
  if name=='swap.swp':
   assert raw.endswith(appended);inverse=raw[:-len(appended)]
   for edit in reversed(item['literal_selector_edits']):
    assert edit['key'] in ['TEND','NPRINTDAY','PERIOD','SWMONTH','SWODAT','SWRES']
    at=edit['offset'];old=bytes.fromhex(edit['before_hex']);new=bytes.fromhex(edit['after_hex']);assert inverse[at:at+len(new)]==new
    match=re.findall(rb'(?mi)^[ \t]*'+edit['key'].encode()+rb'[ \t]*=[ \t]*([^\s!]+)',ria_raw);assert match==[new]
    inverse=inverse[:at]+old+inverse[at+len(new):]
   assert inverse==before
  else:assert raw==before
  actual[name]=SHA(raw)
 return actual


def audit(proof,opt,output,platform='Ubuntu'):
 git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 reports=[];states={}
 with ExitStack() as stack:
  if platform=='Ubuntu':
   raw=Archive(proof,'RIA12_DETAILED_WEATHER42_UBUNTU_'+opt+'_ORIGINAL_V1',stack)
   assert raw.record['actual_source']==SOURCE and raw.record['official_artifact_id']=={'O0':15583978634,'O2':15583703786}[opt]
   assert raw.record['sha256']=={'O0':'a83b77108be795776a70aed83837e9c93482ef8e68764a351ecfb1c9149c38ca','O2':'f0056c4cb8113d3b76c3ec4636346e873fc78e80e2df78883a8eedae4acf6896'}[opt]
   source_store=raw
  else:
   assert platform=='Windows';raw=ReferencedEvidence(proof,'RIA12_DETAILED_WEATHER42_WINDOWS_'+opt+'_COHORT_RAW_V1',stack)
   source_store=Archive(proof,'RIA12_DETAILED_WEATHER42_UBUNTU_O0_ORIGINAL_V1',stack)
  source=stack.enter_context(zipfile.ZipFile(io.BytesIO(source_store.get('source/actual-producer-source.zip'))));objects={line.split('\t',1)[1]:line.split('\t',1)[0].split()[2] for line in git('ls-tree','-r',SOURCE).decode().splitlines()}
  for name in source.namelist():
   if name.endswith('/'):continue
   b=source.read(name);assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==objects[name]
  trees={SOURCE:objects}
  def source_identity(digest,path,producer):
   if producer not in trees:trees[producer]={line.split('\t',1)[1]:line.split('\t',1)[0].split()[2] for line in git('ls-tree','-r',producer).decode().splitlines()}
   assert trees[producer][path]==objects[path]
   body=source.read(path);assert digest in (SHA(body),SHA(body.replace(b'\n',b'\r\n'))),path
  accepted=GitArchiveSource(R,BASE);wm=json.loads((accepted/'WEATHER_TERMINAL_WINDOWS_O0_RAW_ARCHIVE.json').read_bytes());wb=(accepted/wm['archive']).read_bytes()
  assert len(wb)==wm['bytes'] and SHA(wb)==wm['sha256']=='0dee6f4d698f37fc411e0585691f9acaba77a8c570c98333902d26bfe7e4ed9f'
  weather=stack.enter_context(zipfile.ZipFile(io.BytesIO(wb)));ria=Archive(accepted,'RIA12_CORRECTED_KSAT_INPUTS_V1',stack);assert ria.record['sha256']=='4a1ffad231cf2421ba13d57bbc3b99110f84af31cb166414d8636e537726db57';ria_raw=ria.get('water-d1-b6/swap.swp')
  inputs=json.loads(raw.get('inputs/SOURCE.json'));batch=json.loads(raw.get('observations/BATCH.json'));assert batch['actual_source']==SOURCE and batch['optimization']==opt
  assert batch['status']=='SIX_ACTUAL_DETAILED_WEATHER_RIA_FULL35_NATIVE_COLD_PUBLIC_CONTEXTS_PASS_NOT_ADMITTED'
  for item in inputs['records']:
   case=item['case'];profile='observations/'+case+'-runtime';compiled='builds/'+case+'/bundle';tx='observations/'+case+'-transactions';np='observations/'+case+'-native'
   inventory=input_identity(raw,case,item,weather,wm,ria_raw)
   runtime=json.loads(raw.get(profile+'/RESULT.json'));producer=runtime['actual_binary_producer_source'];assert runtime['actual_source']==producer and runtime['case']==case
   assert producer==(SOURCE if platform=='Ubuntu' else raw.record['actual_primary_sources'][case])
   build=json.loads(raw.get(compiled+'/BUILD.json'));assert build['inputs']==inventory==dict(runtime['input_inventory'])
   identity=build['identity'];assert identity['compiler_sha256']==('3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e' if platform=='Ubuntu' else 'd818d364c3f0a422fc195f80539554d4ea38fdcd719046771233dbac294bc371')
   assert identity['time_step_policy']=='configured-dtmax-physical-growth-v2'
   for flags in ['donor_flags','kernel_flags']:assert all(v in identity[flags] for v in ['-'+opt,'-ffp-contract=off','-march=x86-64','-mtune=generic'])
   for key,name in [('host','daily_host.py'),('driver','main.f90'),('adapter','donor_adapter.f90')]:source_identity(identity[key],'app/hybrid_water/'+name,producer)
   source_identity(identity['ria12_detailed_weather']['source_sha256'],'app/hybrid_water/ria12_detailed_weather.py',producer)
   for name,digest in identity['kernel_sources']:source_identity(digest,name,producer)
   for role,digest in build['executable_sha256'].items():assert SHA(raw.get(compiled+'/day_'+role+('.exe' if platform=='Windows' else '')))==digest
   rows,science=observe(ReadView(raw,profile),ReadView(raw,compiled),ReadView(raw,'inputs/'+case));nv=native(raw,np,profile,compiled,runtime['selected'],34)
   public=transactions(raw,tx,raw,profile);convergence=[require_convergence(ReadView(raw,p)) for p in [profile,tx]]
   assert len(nv and json.loads(raw.get(np+'/RESULT.json'))['refusals']) in (40,43)
   reports.append(dict(case=case,science=science,native=nv,public=public,original_convergence=convergence))
   print('ARCHIVED_ACTUAL_WEATHER_RIA_INDEPENDENT_PASS',platform,opt,case,flush=True)
 result=dict(status='SIX_ORIGINAL_'+platform.upper()+'_DETAILED_WEATHER_RIA_INPUT_SOURCE_NATIVE_BUDGET_COLD_PUBLIC_ARCHIVES_INDEPENDENT_PASS',platform=platform,optimization=opt,actual_binary_producers=sorted({v['science']['actual_binary_producer'] for v in reports}),actual_independent_observer=head,actual_independent_controller_sha256=SHA(Path(__file__).read_bytes()),primary_days=210,exact_cold_windows=18,compiled_native_refusals=sum(v['native']['compiled_native_refusals'] for v in reports),complete_public_native_endpoints=24,contexts=reports,model_executions=0,compiler_executions=0,canonical_admission=False)
 if output is not None:
  assert not output.exists();output.write_text(json.dumps(result,indent=2)+'\n')
 return result

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--platform',choices=['Windows','Ubuntu'],default='Ubuntu');p.add_argument('--proof-directory',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();print(audit(a.proof_directory,a.optimization,a.output,a.platform)['status'])
