"""Regenerate the accepted canonical47 process source from literal archived inputs."""
from pathlib import Path
from contextlib import ExitStack
from types import ModuleType,SimpleNamespace
import hashlib,json,re,subprocess,sys
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from frost_cde_drainage_science import View
M='a49169998b7460cfd72d248b5a450129bad7178f';DATA='4b766e43e8164988397745205494bf07850c6162';SHA=lambda b:hashlib.sha256(b).hexdigest();git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
def audit():
 head=git('rev-parse','HEAD').decode().strip();modules=[]
 for ref in (M,head):
  raw=git('show',ref+':app/hybrid_water/active_tillage43.py');module=ModuleType('literal_source_generator_'+ref);module.__file__='git-object:'+ref+':app/hybrid_water/active_tillage43.py';exec(compile(raw,module.__file__,'exec'),module.__dict__);module.Path=lambda value:value if isinstance(value,View) else Path(value);modules.append(module)
 old,current=modules;contexts=[]
 assert git('show',M+':app/hybrid_water/original_tillage_texture_reference.py')==git('show',head+':app/hybrid_water/original_tillage_texture_reference.py')
 with ExitStack() as stack:
  a=Archive(GitArchiveSource(R,DATA),'TILLAGE47_WINDOWS_O2_HOST_COHORT_RAW_V1',stack);prefix='work/tillage47-inputs-v1/';source=json.loads(a.get(prefix+'SOURCE.json'));batch=json.loads(a.get('evidence/tillage47-host-cohort-O2-v1/BATCH.json'));assert len(source['rows'])==21
  for row in source['rows']:
   case=row['case'];inputs=a.view(prefix+case);text=(inputs/'swap.swp').read_text(encoding='cp1252')
   for name,digest in row['inventory'].items():assert SHA((inputs/name).read_bytes())==digest
   entry=next(v for v in batch['contexts'] if v['case']==case);bundle=str(entry['bundle']).replace('\\','/');bundle='work/'+bundle[bundle.index('/tillage47-')+1:];meta=json.loads(a.get(bundle+'/BUILD.json'));assert meta['inputs']==row['inventory']
   end=re.search(r'(?mi)^\s*TEND\s*=\s*([^!\r\n]+)',text)[1].strip().strip("'\"")
   project=SimpleNamespace(input_directory=inputs,original_output=True,time_step_policy=meta['identity']['time_step_policy'],water_polish_policy=meta['identity']['water_polish_policy'],tillage_reference=old.POLICY,input_inventory=tuple(sorted(meta['inputs'].items())),start_date=meta['project']['start_date'],end_date=end,nodes=meta['project']['nodes'])
   assert old.require_project(project)==current.require_project(project) and old.binding(project)==current.binding(project)==meta['identity']['active_tillage43']['binding'];before=old.source(project).encode('cp1252');after=current.source(project).encode('cp1252');assert before==after and current.magic_for(project)==old.MAGIC
   contexts.append(dict(case=case,actual_input_inventory=meta['inputs'],complete_generated_source_sha256=SHA(before),binding=old.binding(project),native_codec=old.MAGIC.decode(),original_host_producer_kept_separate=entry['actual_binary_producer']))
 return dict(status='ALL21_LITERAL_ARCHIVED_INPUTS_CANONICAL47_AND_CURRENT_PROCESS_SOURCE_BINDING_CODEC_REGENERATED_EXACT_PASS',actual_previous_generator_source=M,actual_current_generator_source=head,actual_retained_inputs=DATA,contexts=contexts,compiler_executions=0,model_executions=0,old_frozen_admission_owner_executed=False,old_pre_guard_host_binary_not_relabelled_as_canonical47_generator=True,original_SOURCE_BUILD_or_native_rebound=False)
