"""One preselected material-to-existing-runtime handoff using verified production objects."""
import argparse,hashlib,json,math,os,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'app/hybrid_water'))
from macro_inventory_general07 import material_from_source_packet,read_inventory
from macro_material_general07 import verify_prepared_material
H=lambda b:hashlib.sha256(b).hexdigest()
p=argparse.ArgumentParser();p.add_argument('--public-build',type=Path,required=True);p.add_argument('--material',type=Path,required=True);p.add_argument('--build',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--observe-refusal',action='store_true');p.add_argument('--trace-preflight',action='store_true');a=p.parse_args();a.build=a.build.resolve();a.output=a.output.resolve();a.build.mkdir();a.output.mkdir()
prior=json.loads(a.public_build.read_text());assert prior['build_complete'];rows=[r for r in prior['compile']if r['source']!='app/hybrid_water/project_window.f90']
for row in rows:
 assert H((ROOT/row['source']).read_bytes())==row['source_sha256']and H(Path(row['object']).read_bytes())==row['object_sha256']
fc=prior['link']['argv'][0];assert H(Path(fc).read_bytes())==prior['compiler_sha256'];roots=list(dict.fromkeys(Path(row['object']).parent for row in reversed(rows)))
flags=[f for f in prior['flags']if not f.startswith(('-I','-J'))]+['-I'+str(a.build),*['-I'+str(root)for root in roots],'-J'+str(a.build)]
r=dict(scope='One manufactured dimensioned input handoff and own cold through the unchanged production bootstrap; not field validation',source_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),optimization=prior['optimization'],compiler_sha256=prior['compiler_sha256'],objects=rows,commands=[],complete=False)
def persist():(a.output/'RESULT.json').write_text(json.dumps(r,indent=2)+'\n')
def command(label,argv):
 start=time.monotonic()
 try:
  q=subprocess.run(list(map(str,argv)),cwd=a.build,env={**os.environ,'PATH':str(Path(fc).parent)+os.pathsep+os.environ.get('PATH','')},capture_output=True,timeout=20);c=dict(returncode=q.returncode,stdout=q.stdout.decode(errors='replace'),stderr=q.stderr.decode(errors='replace'),censored=False)
 except subprocess.TimeoutExpired as e:c=dict(returncode=None,stdout=(e.stdout or b'').decode(errors='replace'),stderr=(e.stderr or b'').decode(errors='replace'),censored=True)
 c.update(label=label,argv=list(map(str,argv)),seconds=time.monotonic()-start,limit_seconds=20);r['commands'].append(c);persist();assert (c['returncode']==0 or a.observe_refusal and label=='hot'and c['returncode']==2)and not c['censored']and c['seconds']<=20,c;return c
source=ROOT/'tests/macro_general07/dimensioned_handoff.f90';obj=a.build/'handoff.o';command('compile',[fc,*flags,'-c',source,'-o',obj]);r['caller_source_sha256']=H(source.read_bytes());r['caller_object_sha256']=H(obj.read_bytes())
exe=a.build/('handoff.exe'if os.name=='nt'else'handoff');rsp=a.build/'link.rsp';rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"'for x in[*flags,*[x['object']for x in rows],obj,'-o',exe]));command('link',[fc,'@'+str(rsp)]);r['executable_sha256']=H(exe.read_bytes())
document=json.loads(a.material.with_suffix('.json').read_text());source_receipt=json.loads((a.material.parent/'RESULT.json').read_text())['manufactured']
material=verify_prepared_material(a.material.read_bytes(),document,source_receipt);identity=material.parameter_id
hot=command('hot',[exe,a.material.resolve(),identity,'hot',a.output/'hot',*( ['-','trace']if a.trace_preflight else[])])
if hot['returncode']!=0:
 assert(a.output/'hot-initial.bin').read_bytes()==(a.output/'hot-refused.bin').read_bytes()
 r.update(complete=False,refusal_observation_complete=True,hydraulic_handoff_qualified=False,rollback_native_exact=True,field_qualified=False,files={x.name:H(x.read_bytes())for x in a.output.glob('*.bin')});persist();print(json.dumps({k:v for k,v in r.items()if k not in('objects','commands')}));raise SystemExit(0)
cold=command('cold',[exe,a.material.resolve(),identity,'cold',a.output/'cold',a.output/'hot-checkpoint.bin'])
assert'DIMENSIONED_HANDOFF_PASS'in hot['stdout']and'DIMENSIONED_HANDOFF_PASS'in cold['stdout']
assert(a.output/'cold-initial.bin').read_bytes()==(a.output/'hot-checkpoint.bin').read_bytes()
assert(a.output/'cold-final.bin').read_bytes()==(a.output/'hot-final.bin').read_bytes()
states={name:read_inventory((a.output/name).read_bytes(),material)for name in ['hot-initial.bin','hot-checkpoint.bin','hot-final.bin','cold-initial.bin','cold-final.bin']}
assert all(v['nodes']==5 and v['domains']==2 and v['native_version']==2 and not v['native_geometry_certified']for v in states.values())
for c,intervals in[(hot,[(0.,.001),(.001,.002)]),(cold,[(.001,.002)])]:
 lines=[line for line in c['stdout'].splitlines()if'DIMENSIONED_INTERVAL'in line];assert len(lines)==len(intervals)
 for line,(start,end)in zip(lines,intervals):
  v=list(map(float,line.split()[1:]));assert len(v)==8 and v[:2]==[start,end]
  before='hot-initial.bin'if start==0.0 else'hot-checkpoint.bin';after='hot-checkpoint.bin'if end==.001 else'hot-final.bin'
  assert abs(states[before]['stock_cm']-sum(v[2:4]))<=1e-12 and abs(states[after]['stock_cm']-sum(v[4:6]))<=1e-12
  assert abs(math.fsum([states[after]['stock_cm'],-states[before]['stock_cm'],-v[6],v[7]]))<=1e-9
r.update(complete=True,material_id=identity,material_sha256=H(a.material.read_bytes()),states=states,own_complete_native_cold_exact=True,all_accepted_component_and_total_balances_closed=True,original_default_budgets=True,field_qualified=False);persist();print(json.dumps({k:v for k,v in r.items()if k not in('objects','commands')}))
