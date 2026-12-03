"""Current explicit user scope owner; genuine51 custody, no frozen51 execution."""
import ast,hashlib,json,re,subprocess
from pathlib import Path
from frost_boundary_git_archive import GitArchiveSource
from closed_default_calendar_source_custody import tree,actual_eol_inventory
from explicit_bottom9_analytical_inherited_custody import tracked_working_files
from ci_checkout_scope07_inherited_custody import original_git_payload
from implicit_ria12_source_text import attributes as source_attributes,indexed_text
from ria12_active_mean_limits_working_files import observe as working_metadata
from user_scope52_parent_admission import parent_admission
from user_scope52_inputs import audit as input_checks
R=Path(__file__).resolve().parents[2]
PARENT='f1274848b797eeccede0df9cac6a3a404be8d080'
REVIEWED='1066359c3f76e9f99840ed248651b38356189c08'
SELF='tests/nomacro_drainage/user_scope52_verify.py'
SEALED='53d447125fe10294ec713d2d3fb95543299ba2e7'
PREFIX='integration/f-ci/nomacro-complete01/'
SHA=lambda raw:hashlib.sha256(raw).hexdigest()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)

def inherited_tree():
 previous,current=tree(PARENT),tree('HEAD');assert previous.keys()<=current.keys()
 allowed={'app/hybrid_water/active_tillage43.py','tests/nomacro_drainage/initial_profile_age_groundwater_verify.py',PREFIX+'STATUS.json',PREFIX+'GAP_MATRIX.json','docs/status-a/CURRENT_STATUS.md','docs/status-a/CURRENT_ARCHITECTURE.md','docs/status-a/TRACEABILITY.md','docs/science/NOMACRO_TILLAGE_TEMPERATURE51.md'}
 for path in previous:
  if path not in allowed:assert previous[path]==current[path],'Changed inherited canonical dependency: '+path
 return True

def source_inverse():
 path='app/hybrid_water/active_tillage43.py'
 changed=git('diff','--name-only',PARENT,'HEAD','--','app','src','tools','reference').decode().splitlines();assert changed==[path]
 old=git('show',PARENT+':'+path);current=git('show','HEAD:'+path);assert current==git('show',REVIEWED+':'+path),'Changed reviewed user restriction source'
 functions=lambda raw:{n.name:ast.dump(n,include_attributes=False) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
 a,b=functions(old),functions(current);assert a.keys()==b.keys() and {k for k in a if a[k]!=b[k]}=={'describe'}
 return dict(changed_program_files=changed,changed_functions=['describe'],physical_equations_changed=False,native_format_changed=False,old_owner_executed=False)

def source():
 head=git('rev-parse','HEAD');assert not git('status','--porcelain=v1','--untracked-files=all')
 assert SEALED!='0'*40 and re.fullmatch('[0-9a-f]{40}',SEALED),'Final actual current source not sealed'
 current,frozen=tree('HEAD'),tree(SEALED);assert current.keys()==frozen.keys()
 inherited_tree();physical=source_inverse()
 tracked=tracked_working_files();pending=[];observed=0
 present,actual_metadata=working_metadata(R,tracked)
 for path,(mode,kind,digest) in current.items():
  assert mode!='120000' and kind=='blob' and tracked[path][1:]==(mode,digest)
  if path!=SELF:assert current[path]==frozen[path],'Changed actual frozen dependency: '+path
  if not present[path]:continue
  raw=(R/path).read_bytes()
  if hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()!=digest:pending.append((path,digest,SHA(raw)))
  observed+=1
 pattern=br"(?m)^SEALED='[0-9a-f]{40}'$"
 after,n=re.subn(pattern,b"SEALED='ACTUAL_ANCHOR'",git('show','HEAD:'+SELF));before,m=re.subn(pattern,b"SEALED='ACTUAL_ANCHOR'",git('show',SEALED+':'+SELF))
 assert n==m==1 and after==before,'Changed current source-owner body'
 attrs,attribute_commands=source_attributes(R,[p for p,_,_ in pending]);unusual=[]
 for path,digest,original in pending:
  raw=(R/path).read_bytes();assert SHA(raw)==original
  if not indexed_text(raw,path,digest,attrs[path]):unusual.append((path,digest,original))
 eols,commands=actual_eol_inventory([p for p,_,_ in unusual])
 for path,digest,original in unusual:
  raw=(R/path).read_bytes();assert SHA(raw)==original;original_git_payload(raw,path,digest,eols)
 route='tests/nomacro_drainage/initial_profile_age_groundwater_verify.py';actual=git('show','HEAD:'+route);prior=git('show',PARENT+':'+route)
 new=b' import user_scope52_verify as closed_owner\n';old=b' import active_tillage51_verify as closed_owner\n'
 assert actual.count(new)==4 and actual.replace(new,old)==prior
 status=json.loads((R/(PREFIX+'STATUS.json')).read_bytes());assert status['functional_completeness']=='PARTIAL' and status['scientific_equivalence']=='NOT_QUALIFIED' and status['release_readiness']=='RC3_QUALIFIED_FIXED_NAMED_PROFILES_ONLY'
 assert git('rev-parse','HEAD')==head and tracked_working_files()==tracked
 return dict(actual_head=head.decode().strip(),source_anchor=SEALED,materialized_files_checked=observed,actual_working_metadata=actual_metadata,actual_eol_batch_commands=commands,actual_git_attribute_commands=attribute_commands,physical_source_inverse=physical,source_or_HEAD_projected=False)

def verify():
 current=source();head=git('rev-parse','HEAD').decode().strip()
 parent=parent_admission(head);inputs=input_checks(GitArchiveSource(R,head))
 return dict(status='EXPLICIT_USER_SCOPE52_REFUSAL_AND_GENUINE51_INHERITANCE_PASS',actual_current_source=current,inherited_actual_canonical=parent,input_only_checks=inputs,excluded_combination='SWTILL=1 with SWBOTB=9',classification='EXCLUDED_BY_USER_SCOPE_NOT_A_REMAINING_MIGRATION_GAP',whole_functional_completion='PARTIAL_DENOMINATOR_UNKNOWN',whole_scientific_equivalence='NOT_QUALIFIED',named_release_readiness='QUALIFIED_TECHNICAL_ONLY_FIXED_RC3',canonical_admission='REQUIRES_ACTUAL_CURRENT_MERGE_RECEIPT',compiler_executions=0,model_executions=0)

def guard_previous_source():
 verify();return True

def publication_dependencies_unchanged():
 guard_previous_source()
 assert not git('diff','--name-only',PARENT,'HEAD','--','src','tests/publication','docs/publication','docs/publications','docs/verification','docs/performance/evidence','tools/vq','tests/fsi/fsi04_real_headcalc_stubs.f90')
 return True

def strip_current_evidence(text):
 from active_tillage48_verify import strip_current_evidence as previous_strip
 return previous_strip(text)

if __name__=='__main__':print(json.dumps(verify(),indent=2,default=str))
