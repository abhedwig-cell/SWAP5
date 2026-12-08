"""Independent original Gash HTTP reader; no compiler or model executions."""
import argparse,copy,hashlib,io,json,re,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));H=lambda b:hashlib.sha256(b).hexdigest();SCI='cec9c66d859771f24ac7ba6f6a5c07952bad676e'
from tests.nomacro_energy23.run import original,validate_sources,HOSTS
from tests.nomacro_energy22.native import observe
from app.soil_energy08.protocol import frames
def read(body,artifact_id,sha,inspection):
 assert H(body)==sha;inspection.mkdir(exist_ok=False)
 frozen=subprocess.check_output(['git','cat-file','blob',SCI+':tests/nomacro_energy23/run.py'],cwd=ROOT);assert (ROOT/'tests/nomacro_energy23/run.py').read_bytes().replace(b'\r\n',b'\n')==frozen.replace(b'\r\n',b'\n')
 with zipfile.ZipFile(io.BytesIO(body)) as z:
  assert z.testzip() is None;inventory={n:dict(bytes=z.getinfo(n).file_size,sha256=H(z.read(n))) for n in z.namelist() if not n.endswith('/')};report=json.loads(z.read('RESULT.json'));source=json.loads(z.read('SOURCE.json'));association=json.loads(z.read('native/GASH_ASSOCIATION.json'));binding=json.loads(z.read('native/GASH_BINDING.json'));build_bytes=z.read('native/producer/BUILD.json');meta=json.loads(build_bytes)
  assert report['status']=='ACTUAL_RETAINED_E22_BINARY_ORIGINAL_GASH_COMPLETE_ENERGY_AND_COLD_PASS' and report['actual_source']==source['actual_head']==association['consumer_source']==SCI
  compiler=report['compiler_sha256'];opt=report['optimization'];assert HOSTS[compiler] in ('Windows','Ubuntu') and meta['compiler_sha256']==compiler and meta['optimization']==opt
  old,prefix,provenance=original(opt,compiler);assert association['original_archive']==provenance and build_bytes==old.read(prefix+'energy/BUILD.json') and meta['actual_source']==report['actual_physical_binary_producer']==association['actual_compiled_producer']=='15243a18e8e653907068ecd36c6ac343b697fb23'
  assert association['physical_source_validation']==validate_sources(meta)
  original_binding_bytes=old.read(prefix+'full/BINDING.json');old_binding=json.loads(original_binding_bytes);assert z.read('native/PRODUCER_BINDING.json')==original_binding_bytes and association['original_producer_binding_sha256']==H(original_binding_bytes) and association['original_producer_BUILD_sha256']==H(build_bytes)
  suffix='.exe' if HOSTS[compiler]=='Windows' else ''
  for filename,pin in association['original_compiled_runtime_bytes'].items():assert H(z.read('native/producer/'+filename))==pin and z.read('native/producer/'+filename)==old.read(prefix+'energy/'+filename)
  assert association['original_compiled_runtime_bytes']['energy22-donor'+suffix]==meta['donor_sha256'] and association['original_compiled_runtime_bytes']['day_kernel'+suffix]==meta['kernel_sha256']
  before=association['original_inputs'];after=association['new_runtime_inputs'];assert before==old_binding['inputs'] and {n for n in before if before[n]!=after[n]}=={'maize.crp'}
  for name,pin in after.items():
   actual=z.read('native/case/'+name);previous=old.read(prefix+'case/'+name);assert H(actual)==pin and H(previous)==before[name]
   if name=='maize.crp':
    expected,count=re.subn(rb'(?mi)^([ \t]*SWINTER[ \t]*=[ \t]*)1(?=[ \t!\r\n])',rb'\g<1>2',previous);assert count==1 and actual==expected
   else:assert actual==previous
  expected=copy.deepcopy(old_binding);expected['case']=association['new_runtime_case'];expected['inputs']=after;expected['case_association']=association;assert binding==expected and association['original_producer_case']==old_binding['case'] and binding['case']!=old_binding['case']
  assert z.read('native/energy22.dat')==old.read(prefix+'energy22.dat') and H(z.read('native/energy22.dat'))==binding['energy_model']['forcing_sha256']
  for r in (report,association):assert r['compiler_executions']==r['production_source_compiles']==r['original_legacy_compiles']==r['excluded_pair_actual_selections']==0
  assert report['old_Braden_model_periods_repeated']==0 and not report['whole_SWAP_energy_qualified'] and not report['canonical_Gash_admitted'] and report['original_Gash_table_literal']
  observations={}
  for kind in ('full','cold'):
   target=inspection/kind;target.mkdir()
   for name in ('energy08-trace.txt','energy22-surface.txt','energy22-original-input.txt'):(target/name).write_bytes(z.read('native/'+kind+'/original/'+name))
   observations[kind]=observe(target);assert observations[kind]['actual_wet_frames']>0
   lines=iter((target/'energy22-original-input.txt').read_text().splitlines())
   for line in lines:
    h=line.split();next(lines);next(lines);next(lines)
    if h[-1]=='T':assert int(h[5])==2
  assert observations==report['observations']
  full=list(frames(inspection/'full/energy08-trace.txt'));cold=list(frames(inspection/'cold/energy08-trace.txt'));cut=full[0][0]+1;assert [r for r in full if r[0]>=cut-1e-8]==cold and cold
  def surface(kind):
   rows=iter((inspection/kind/'energy22-surface.txt').read_text().splitlines())
   for line in rows:
    h=line.split();yield (list(map(float,h[1:3])),int(h[3]),list(map(float,next(rows).split())),list(map(float,next(rows).split())),list(map(float,next(rows).split())))
  assert [r for r in surface('full') if r[0][0]>=cut-1e-8]==list(surface('cold'))
  def endpoint(kind,day):
   with zipfile.ZipFile(io.BytesIO(z.read('native/'+kind+'/accepted-column-1-day-'+str(day)+'.zip'))) as c:
    assert c.testzip() is None;manifest=json.loads(c.read('checkpoint.json'));files={n:c.read(n) for n in ('result.end','macro.bin')};assert manifest['binding']==binding and manifest['receipt']['committed'] and manifest['receipt']['day']==day and manifest['files']=={n:H(b) for n,b in files.items()};return files
  assert endpoint('full',3)==endpoint('cold',3);endpoint('full',1)
  assert z.read('native/original-Braden-day1.zip')==old.read(prefix+'full/accepted-column-1-day-1.zip')
  with zipfile.ZipFile(io.BytesIO(z.read('native/original-Braden-day1.zip'))) as c:assert json.loads(c.read('checkpoint.json'))['binding']==old_binding!=binding
  assert report['complete_original_native_endpoint_bytes_exact'] and report['exact_energy_surface_root_leaf_cold_suffix'] and len(report['foreign_Braden_Gash_case_associations_refused'])==2 and all(report['foreign_Braden_Gash_case_associations_refused'])
  from decimal import Decimal as D
  maximum=max(D(r['maximum_absolute_residuals']['whole']) for r in observations.values())
  return dict(status='INDEPENDENT_ORIGINAL_RETAINED_BINARY_GASH_ENERGY_AND_NATIVE_COLD_HTTP_PASS',artifact_id=artifact_id,sha256=sha,bytes=len(body),actual_scientific_consumer=SCI,actual_physical_binary_producer=meta['actual_source'],original_E22_archive=provenance,host=HOSTS[compiler],optimization=opt,compiler_sha256=compiler,exact_compiled_runtime_bytes=association['original_compiled_runtime_bytes'],original_Gash_table_literal=True,actual_original_emerged_SW_INTER=2,observations=observations,largest_independent_complete_external_residual_J_cm2=str(maximum),complete_original_native_endpoint_bytes_exact=True,exact_energy_surface_root_leaf_cold_suffix=True,foreign_case_associations_refused_in_both_directions=True,old_Braden_model_periods_repeated=0,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_Gash_admitted=False,excluded_pair_actual_selections=0,files=inventory)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--zip',type=Path,required=True);p.add_argument('--id',type=int,required=True);p.add_argument('--sha256',required=True);p.add_argument('--inspection',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();q=read(a.zip.read_bytes(),a.id,a.sha256,a.inspection);a.output.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items() if k not in ('files','observations','exact_compiled_runtime_bytes')}))
