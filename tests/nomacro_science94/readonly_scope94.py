"""New readonly source actor; original failed publisher and scientific bodies remain literal."""
import json
from tests.nomacro_science71.git_bytes import H,git
MODEL_SOURCE='9469707db73140863f1915f997ab0e22df5c1879';MODEL_RUN=49051369448;SELECT='tests/nomacro_science94/SELECT_READONLY94.json'
def tree(ref):return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
def scope():
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');sel=json.loads(git('show','HEAD:'+SELECT));assert sel['actual_original_model_source']==MODEL_SOURCE and sel['actual_original_run']==MODEL_RUN
 assert git('show','-s','--format=%P',actor).decode().split()==[sel['qualified_parent']] and git('diff','--name-only',sel['qualified_parent'],actor).decode().splitlines()==[SELECT]
 before,now=tree(MODEL_SOURCE),tree(actor);assert set(before)<=set(now)
 for p,entry in before.items():assert now[p]==entry,('Changed original failed owner/numerical/source body',p)
 own=set(now)-set(before)-{SELECT};assert own==set(sel['source_sha256'])
 for p,sha in sel['source_sha256'].items():
  assert p.startswith('tests/nomacro_science94/') or p=='.github/workflows/nomacro-science94-readonly.yml';assert H(git('show','HEAD:'+p))==sha
 assert len(sel['original_artifacts'])==4 and set(sel['original_artifacts'])=={'native-'+host+'-'+opt for host in ['windows','ubuntu'] for opt in ['O0','O2']}
 assert sel['compiler_executions']==sel['model_executions']==sel['original_periods_reexecuted']==0
 return actor,sel,json.loads(git('show',MODEL_SOURCE+':tests/nomacro_science94/SELECT_NATIVE94.json'))
