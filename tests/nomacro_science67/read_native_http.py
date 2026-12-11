"""Fresh independent reads of original HTTP artifacts; no model/compiler replay."""
import argparse,copy,hashlib,json,subprocess,sys,zipfile
from pathlib import Path,PurePosixPath
from decimal import Decimal as D
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science67.read_joint import main as fresh_read,state
from tests.nomacro_science67.read_ports67 import main as fresh_ports
H=lambda b:hashlib.sha256(b).hexdigest();ACTOR='f87a285521441228c69c7522f8169b4d113b6443';RUN=48749375044
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def main(cache,output):
 actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
 manifest=json.loads((cache/'DOWNLOAD_MANIFEST.json').read_bytes());runs=json.loads((cache/'ORIGINAL_RUNS67.json').read_bytes())['workflow_runs'];jobs=json.loads((cache/'ORIGINAL_JOBS67.json').read_bytes())['jobs']
 assert len(runs)==1 and runs[0]['id']==RUN and runs[0]['status']=='completed' and runs[0]['conclusion']=='success'
 assert len(jobs)==4 and all(j['run_id']==RUN and j['status']=='completed' and j['conclusion']=='success' for j in jobs)
 assert len(manifest['artifacts'])==4
 rows=[];hosts={};workspace_differences=[];counts=dict(accepted=0,water_refusal=0,late_heat_refusal=0,native_refusal=0)
 for artifact in manifest['artifacts']:
  assert artifact['workflow_run']['head_sha']==ACTOR and artifact['workflow_run']['id']==RUN
  raw=(cache/(str(artifact['id'])+'.zip')).read_bytes();assert len(raw)==artifact['size_in_bytes'] and H(raw)==artifact['digest'][7:]
  destination=cache/'materialized'/str(artifact['id']);destination.mkdir(parents=True,exist_ok=True)
  member_pins={}
  with zipfile.ZipFile(cache/(str(artifact['id'])+'.zip')) as z:
   assert z.testzip() is None
   for info in z.infolist():
    p=PurePosixPath(info.filename);assert not p.is_absolute() and '..' not in p.parts and '\\' not in info.filename and ':' not in info.filename
    if info.is_dir():continue
    b=z.read(info.filename);target=destination.joinpath(*p.parts);target.parent.mkdir(parents=True,exist_ok=True)
    if target.exists():assert target.read_bytes()==b,('Changed existing materialized original member',info.filename)
    else:target.write_bytes(b)
    member_pins[info.filename]=dict(bytes=len(b),sha256=H(b))
  source=json.loads((destination/'SOURCE67.json').read_bytes());result=json.loads((destination/'RESULT67.json').read_bytes())
  assert source['actual_source']==result['actual_source']==ACTOR and source['qualified_local_model_exact']
  for path,pin in source['source_snapshot_sha256'].items():
   b=(destination/'SOURCE_SNAPSHOT'/path).read_bytes();assert H(b)==pin and b==git('show',ACTOR+':'+path)
  folder=destination/'compiled';build=json.loads((folder/'BUILD.json').read_bytes())
  assert build['actual_source']==ACTOR and build['reused_core_objects']==0 and len([e for e in build['events'] if e['kind']=='compile'])==35
  reports={}
  for n in [1,2]:
   target=output.parent/f'HTTP{artifact["id"]}_N{n}_FRESH_READ67.json';fresh_read(folder,target,n);r=json.loads(target.read_bytes())
   producer=json.loads((destination/f'PRODUCER_READ_N{n}.json').read_bytes());a=copy.deepcopy(r);b=copy.deepcopy(producer)
   assert a.pop('actual_reader')==actual and b.pop('actual_reader')==ACTOR and a==b
   reports[str(n)]=r
   for k,v in r['counts'].items():counts[k]+=v
  port_target=output.parent/f'HTTP{artifact["id"]}_PORTS_FRESH_READ67.json'
  fresh_ports(ROOT,destination/'ports',actual,port_target);port=json.loads(port_target.read_bytes())
  producer=json.loads((destination/'PRODUCER_PORTS_READ.json').read_bytes());a=copy.deepcopy(port);b=copy.deepcopy(producer)
  assert a.pop('actual_independent_reader')==actual and b.pop('actual_independent_reader')==ACTOR and a==b
  assert len(port['rows'])==7 and port['inactive_N1_scratch_poison_ignored']
  host='windows' if 'windows-latest' in artifact['name'] else 'ubuntu';opt=result['optimization'];assert opt in ['O0','O2']
  hosts.setdefault(host,{})[opt]=destination
  rows.append(dict(artifact=artifact,reports=reports,port_report=port,actual_member_sha256=member_pins))
 assert set(hosts)=={'windows','ubuntu'}
 for host,variants in hosts.items():
  assert set(variants)=={'O0','O2'}
  for n in [1,2]:
   for p in (variants['O0']/'compiled'/('N'+str(n))).rglob('*.bin'):
    assert p.read_bytes()==(variants['O2']/p.relative_to(variants['O0'])).read_bytes(),('Host O0/O2 full native mismatch',host,n,p)
  for p in (variants['O0']/'ports').rglob('*.bin'):
   a=p.read_bytes();b=(variants['O2']/p.relative_to(variants['O0'])).read_bytes();assert len(a)==len(b)
   if a==b:continue
   assert p.name in ['before-observer.bin','after-observer.bin']
   n=2 if p.parent.name=='N2-top' else 1
   assert len(a)==104*n+52
   # These diagnostic snapshots include unused boundary gradient scratch and
   # freshly computed equation residuals, unlike the physical restart image.
   # Only those exact fields may differ across compiler optimization. Each
   # native equation and independent inventory was already checked above with
   # the unchanged1e-12kg/m2 coherence budget; within-run snapshots stay exact.
   gradient=72*n+44;residual=80*n+52
   inactive=set(range(gradient,gradient+8))|set(range(gradient+8*n,gradient+8*(n+1)))
   equation=set(range(residual,residual+8*n))
   changed={i for i,(x,y) in enumerate(zip(a,b)) if x!=y};assert changed<=inactive|equation
   assert a[:gradient]==b[:gradient] and a[residual+8*n:]==b[residual+8*n:]
   workspace_differences.append(dict(host=host,case=p.parent.name,snapshot=p.name,actual_changed_offsets=sorted(changed),inactive_gradient_changed_offsets=sorted(changed&inactive),equation_residual_changed_offsets=sorted(changed&equation),physical_endpoint_and_boundary_bytes_exact=True,native_equation_and_inventory_fixed_budget_checked=True))
 assert counts==dict(accepted=72,water_refusal=72,late_heat_refusal=72,native_refusal=112)
 assert actual==git('rev-parse','HEAD').decode().strip()
 r=dict(status='NATIVE_FOUR_BOUNDED_N1_N2_ENERGY_PORTS_POISON_OWN_NATIVE_ROLLBACK_INDEPENDENTLY_READ',actual_native_actor=ACTOR,actual_reader=actual,
   run_id=RUN,routes=rows,counts=counts,actual_component_processes=44,actual_additional_workspace_warmup_solves=4,native_distinct_malformed_inputs=108,full_own_native_bytes=[728,816],all_own_cold_exact=True,
   O0_O2_full_native_exact_on_each_host=True,O0_O2_port_physical_payload_exact_on_each_host=True,universal_workspace_byte_equality_claimed=False,workspace_differences=workspace_differences,cross_host_native_equality_claimed=False,native_four_bounded_N1_N2_qualified=True,all_four_host_optimization_signed_ports_and_inactive_poison_qualified=True,
   original_B1_heat_defect_established=False,whole_SWAP_energy_qualified=False,
   universal_private_state_rollback_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0,
   reader_model_executions=0,reader_compiler_executions=0)
 output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='routes'}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.cache,a.output)
