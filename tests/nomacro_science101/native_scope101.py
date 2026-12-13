"""Explicit new seam selection; all admitted source bytes and old owners stay literal."""
import builtins,dis,json,os,subprocess,types
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
R=Path(__file__).resolve().parents[2];BASE='8acaedad2ddcb977d4b7ed7cd05769e586700c14';SELECT='tests/nomacro_science101/SELECT_NATIVE101.json'
def tree(ref):return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
def scope():
 actor=git('rev-parse','HEAD').decode().strip();s=json.loads((R/SELECT).read_bytes());assert s['baseline']==BASE and not git('status','--porcelain') and not git('for-each-ref','--format=%(refname)','refs/replace')
 needed=[BASE,s['qualified_parent'],s['local101_custody']['data'],s['original95_custody']['data'],s['native99_custody']['data'],'20ceb67b57c3a37603d55e86490bfce40c3b9fd2','56d633c3fbaf78b7ca2c353476cf0fdb9558a465','be0a63b77e9af7627a8bac069a978e339e34f579','010f96c7763d654fa014345c7726663edd35e9c7']
 if os.environ.get('GITHUB_ACTIONS')=='true':
  missing=[x for x in needed if subprocess.run(['git','cat-file','-e',x+'^{commit}'],cwd=R,capture_output=True,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'}).returncode]
  if missing:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*missing],cwd=R,check=True)
 assert git('show','-s','--format=%P',actor).decode().split()==[s['qualified_parent']] and git('diff','--name-only',s['qualified_parent'],actor).decode().splitlines()==[SELECT]
 current,before=tree(actor),tree(BASE)
 for path,entry in before.items():assert current.get(path)==entry,('Changed admitted source/input/evidence/closed owner',path)
 assert set(current)-set(before)==set(s['source_sha256'])|{SELECT}
 for path,body in blobs(actor,sorted(s['source_sha256'])).items():assert H(body)==s['source_sha256'][path]
 from tests.nomacro_science101.build_heat101 import execute
 def check_globals(code):
  for op in dis.get_instructions(code):
   if op.opname=='LOAD_GLOBAL':assert op.argval in execute.__globals__ or hasattr(builtins,op.argval),('Undefined shared build global before compiler/model',op.argval)
  for child in code.co_consts:
   if isinstance(child,types.CodeType):check_globals(child)
 check_globals(execute.__code__)
 a=RetainedArchive(s['local101_custody']);q=a.manifest['status'];assert q['local_qualified'] and q['physical_controls_refused']==216 and q['actual_model_processes']==12 and q['actual_compiles']==q['actual_links']==2 and q['real_missing_heat_refusals']==12 and q['whole_original_native_endpoint_bytes_exact']
 for path in ['tests/nomacro_science101/read_heat101.py','tests/nomacro_science101/energy_math101.py']:assert git('show','HEAD:'+path)==git('show',q['actual_independent_reader_source']+':'+path),('Changed independent local energy contract',path)
 assert git('show','HEAD:tests/nomacro_science101/original_heat_callback101.f90')==git('show',q['actual_model_source']+':tests/nomacro_science101/original_heat_callback101.f90')
 assert s['new_native_compiles_per_context']==s['new_native_links_per_context']==1 and s['new_native_model_processes_per_context']==6 and s['whole_SWAP_energy_qualified'] is False and s['excluded_pair_actual_selections']==0
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');return actor,s
