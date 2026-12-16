"""Read420 retained original hosts; original sources and metadata stay literal."""
from contextlib import ExitStack
from pathlib import Path
import hashlib,json,subprocess
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from frost_cde_drainage_science import View
from active_tillage48_host_science import observe
from active_tillage48_materialize import SOURCES
from active_tillage47_control_science import source_identity
R=Path(__file__).resolve().parents[2]
DATA='f61667cefbb814c1ff91da037c9be78ce0b4e765'
SHA=lambda b:hashlib.sha256(b).hexdigest()
SEEDS=('MODEL1_REDIST1','MODEL1_REDIST2','MODEL2_REDIST1','MODEL2_REDIST2','MODEL3_REDIST1','MODEL3_REDIST2','MODEL3_REDIST2_FUTURE')
PREVIOUS=('TILLAGE48_DISCOVERY_AND_REFERENCE_COMPONENT_RAW_V1','TILLAGE48_FIRST_BOUNDARY_COHORT_REFUSAL_AND_PUBLIC_RAW_V1','TILLAGE48_REMAINING_BOUNDARY_COHORT_AND_DIAGNOSTICS_RAW_V1','TILLAGE48_TARGETED_CACHE_SUCCESS_TIGHT_CENSORS_AND_POND_DIAGNOSTICS_RAW_V1','TILLAGE48_POND_V2_SUCCESS_SHALLOW_CAUCHY_PREFIX_REFUSAL_AND_DIAGNOSTICS_RAW_V3','TILLAGE48_CAUCHY3_SELECTED_SOURCE_REFUSAL_AND_ORIGINAL_CRITICAL_ORACLE_DISCOVERY_RAW_V1','TILLAGE48_CORRECTED_ORIGINAL_SCIENCE_TABLE4_SUCCESS_AND_CURRENT_PUBLIC_CONTROLS_RAW_V1')
normal=lambda p:str(p).replace('\\','/').rstrip('/')

class Layers:
 def __init__(self,stores):
  self.stores=stores;self.names={n:m for s in stores for n,m in s.names.items()}
 def get(self,name):
  available=[s for s in self.stores if name in s.names];assert available,('Missing retained literal path',name)
  raw=available[0].get(name)
  for s in available[1:]:assert s.get(name)==raw,('Conflicting original bytes at path',name)
  return raw
 def view(self,name):return View(self,name)

def host_cohorts(proof=None,selected=('Windows','Ubuntu'),seeds=SEEDS):
 proof=proof or GitArchiveSource(R,DATA);assert selected and set(selected)<=set(('Windows','Ubuntu')) and len(selected)==len(set(selected));records=[]
 with ExitStack() as retained:
  old=[Archive(proof,stem,retained) for stem in PREVIOUS] if 'Windows' in selected else []
  originals={kind:(Archive(GitArchiveSource(R,rev),stem,retained),prefix) for kind,rev,stem,prefix in SOURCES} if 'Windows' in selected else {}
  for platform in selected:
   for seed in seeds:
    for opt in ('O0','O2'):
     stem=(f'TILLAGE48_WINDOWS_{opt}_{seed}_COHERENT_HOSTS_RAW_V1' if platform=='Windows' else f'TILLAGE48_UBUNTU_{opt}_{seed}_ORIGINAL_ARTIFACT_V1')
     with ExitStack() as stack:
      store=Archive(proof,stem,stack)
      if platform=='Windows':
       roots=sorted([(normal(k),v) for k,v in store.record['origins'].items()],key=lambda v:len(v[0]),reverse=True);w=next(k for k,v in roots if v=='work');layers=Layers([store,*old]);base=seed.lower().replace('_','-');label=('tillage48-coherent-' if seed in ('MODEL1_REDIST2','MODEL2_REDIST2') else 'tillage48-remaining-')+base+'-'+opt+'-v1';batch=json.loads(store.get('evidence/'+label+'/RESULT.json'))
       def resolve(path):
        value=normal(path);material=w+'/tillage48-coherent-retained-inputs-v1/'
        if value.startswith(material):
         kind,relative=value[len(material):].split('/',1);arc,prefix=originals[kind];return arc.view(prefix+relative)
        for origin,prefix in roots:
         if value==origin or value.startswith(origin+'/'):return layers.view(prefix+value[len(origin):])
        raise ValueError('Unmapped original Windows path: '+value)
      else:
       batch=json.loads(store.get('observations/RESULT.json'))
       def resolve(path):
        value=str(path);prefix='/home/runner/work/_temp/tillage48/';assert value.startswith(prefix),value;return store.view(value[len(prefix):])
      assert batch['status']=='COMPLETED_COHERENT48_CONTEXTS_WITH_EXPLICIT_INDIVIDUAL_VERDICTS_NOT_ADMITTED' and batch['passed']==15 and batch['refused_or_censored']==0 and len(batch['contexts'])==15
      cases=[]
      for c in batch['contexts']:
       assert c['status']=='COHERENT48_ACTUAL_SHORT_FULL_NATIVE_COLD_AND_INDEPENDENT_LAWS_PASS_NOT_ADMITTED';samples=[]
       for item in c['profiles']:
        profile=resolve(item['actual_profile']);runtime_raw=(profile/'RESULT.json').read_bytes();assert SHA(runtime_raw)==item['actual_RESULT_sha256'];q=json.loads(runtime_raw);bundle=resolve(q['build_root']);meta=json.loads((bundle/'BUILD.json').read_bytes());source_identity(meta,q['actual_binary_producer_source'])
        if c.get('qualified_original_profiles_reused_without_model_or_compiler_execution'):assert c['accepted_data']=='9dc6b48d00d7df8835423d81d9213ad479d2d01a' and item['full_period_reexecuted']==0
        else:assert q['actual_binary_producer_source']==batch['actual_source']
        expected_compiler=('d818d364c3f0a422fc195f80539554d4ea38fdcd719046771233dbac294bc371' if platform=='Windows' else '3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e');assert meta['identity']['compiler_sha256']==expected_compiler
        for key in ('donor_flags','kernel_flags'):assert all(f in meta['identity'][key] for f in ['-'+opt,'-ffp-contract=off','-march=x86-64','-mtune=generic'])
        for role,digest in meta['executable_sha256'].items():assert SHA((bundle/('day_'+role+('.exe' if platform=='Windows' else ''))).read_bytes())==digest
        sample=observe(profile,bundle,resolve(q['input_root']),resolve);assert sample['days']==item['days'];samples.append(sample)
       assert sorted(v['days'] for v in samples)==[2,35]
       cases.append(dict(case=c['case'],actual_original_producers=[v['actual_binary_producer'] for v in samples],independent_original_laws=samples))
      records.append(dict(platform=platform,optimization=opt,seed=seed,archive=stem,archive_sha256=store.record['sha256'],contexts=cases));print('RETAINED420_COHORT_INDEPENDENT_PASS',platform,opt,seed,flush=True)
 contexts=[c for r in records for c in r['contexts']];full=[v for c in contexts for v in c['independent_original_laws'] if v['days']==35];assert len(full)==30*len(seeds)*len(selected)
 return dict(status='SELECTED_RETAINED_ORIGINAL_BOUNDARY48_HOSTS_INDEPENDENT_SOURCE_EXECUTABLE_LAWS_NATIVE_AND_COLD_PASS',actual_data_commit=proof.revision,selected=list(selected),cohorts=records,contexts=len(full),primary_days=sum(v['days'] for v in full),exact_cold_windows=sum(len(v['cold']) for v in full),original_source_BUILD_or_paths_rewritten=False,model_executions=0,compiler_executions=0)
