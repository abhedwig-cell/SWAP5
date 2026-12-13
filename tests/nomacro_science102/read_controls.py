"""Synthetic attacks on independently read public books; never rerun a model."""
import argparse,copy,json,pathlib,sys
from decimal import Decimal as D,localcontext
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git
from tests.nomacro_science102.application import physical,ref
from tests.nomacro_energy08.audit import audit
from tests.nomacro_energy08.run import write_packet
from app.soil_energy08.protocol import frames

def emit(path,rows):
 chunks=[];request=path.with_suffix('.request.tmp')
 for t,dt,c,r in rows:
  write_packet(c,request);chunks.append(f'ENERGY08_STEP {t:.17g} {dt:.17g}\n'+request.read_text())
  chunks.append('STATUS 0 T T F\nBALANCE '+' '.join(format(v,'.17g') for v in r['balance'])+'\n')
  for i in range(len(c['dz'])):chunks.append('NODE '+str(i+1)+' '+' '.join(format(r[k][i],'.17g') for k in ['temperature','storage','external','residual'])+'\n')
  for i in range(len(c['dz'])+1):chunks.append('FACE '+str(i+1)+' '+' '.join(format(r[k][i],'.17g') for k in ['conductive','water','gas'])+'\n')
 path.write_text(''.join(chunks));assert list(frames(path))==rows

def controls(trace,case,out):
 assert out.is_dir() and not any(out.iterdir());rows=list(frames(trace));assert len(rows)>10;summary=dict(actual_reader_source=git('rev-parse','HEAD').decode().strip(),original_trace_sha256=H(trace.read_bytes()),compiler_executions=0,model_executions=0,synthetic_negative_role_only=True,controls=[],excluded_pair_actual_selections=0)
 sample=copy.deepcopy(max(rows,key=lambda x:sum(x[2]['gas_in'])+sum(x[2]['gas_out'])));original=out/'ORIGINAL_PACKET_ROUNDTRIP.txt';emit(original,[sample]);physical(original,case)
 def attack(name,changed):
  path=out/(name+'.txt');emit(path,changed)
  try:physical(path,case)
  except (AssertionError,ValueError) as e:summary['controls'].append(dict(name=name,status='REFUSED',exception=type(e).__name__,reason=str(e),sha256=H(path.read_bytes())))
  else:raise AssertionError('Accepted forged actual book: '+name)
 for name in ['heat-sign','heat-W-m2-conversion','gas-donor-temperature','omitted-gas-capacity','omitted-water-capacity','forged-storage-book','forged-external-book','stale-thermal-origin','wrong-forcing-clock']:
  row=copy.deepcopy(sample);t,dt,c,r=row
  if name=='heat-sign':c['heat_into'][0]*=-1
  elif name=='heat-W-m2-conversion':c['heat_into'][0]/=8.64
  elif name=='gas-donor-temperature':c['gas_source_t']=[x+10 for x in c['gas_source_t']]
  elif name=='omitted-gas-capacity':c['gas_cp']=0.
  elif name=='omitted-water-capacity':c['water_cp']=0.
  elif name=='forged-storage-book':r['storage'][0]+=1e-5
  elif name=='forged-external-book':r['external'][0]+=1e-5
  elif name=='stale-thermal-origin':c['temperature0'][0]+=1e-4
  else:
   row=copy.deepcopy(rows[0]);row=(row[0]+2,row[1],row[2],row[3])
  attack(name,[row])
 discontinuous=copy.deepcopy(rows[:2]);discontinuous[1][2]['temperature0'][0]+=1e-4;attack('cold-stock-jump',discontinuous)
 with localcontext() as context:
  context.prec=100;first=rows[0][2];capacity=sum(ref.exact(dz)*(ref.exact(s)+ref.exact(first['water_cp'])*ref.exact(w)+ref.exact(first['gas_cp'])*(ref.exact(p)-ref.exact(w))) for dz,s,w,p in zip(first['dz'],first['solid'],first['water0'],first['porosity']));delta=float(D('0.7e-9')/capacity)
  drift=[];previous=None
  for i,(t,dt,c,r) in enumerate(copy.deepcopy(rows[:6])):
   if previous is not None:c['temperature0']=previous
   r['temperature']=[v+(i+1)*delta for v in r['temperature']]
   values=ref.solve(c,r['temperature'])
   for k in ['storage','external','residual','conductive','water','gas']:r[k]=list(map(float,values['ledger'][k]))
   r['balance']=[float(values[k]) for k in ['storage_change','external_energy','column_residual']]
   row=(t,dt,c,r);path=out/('locally-valid-drift-'+str(i)+'.txt');emit(path,[row]);physical(path,case);drift.append(row);previous=r['temperature']
  attack('coherent-fixed-original-origin-drift',drift)
  assert 'cumulative' in summary['controls'][-1]['reason'].lower(),'Drift must be refused by fixed-origin accumulation, not a local test'
 summary.update(status='PUBLIC102_INDEPENDENT_BOOK_FORCING_COLD_AND_ACCUMULATION_CONTROLS_PASS',count=len(summary['controls']),locally_valid_drift_frames=len(drift));(out/'CONTROLS102.json').write_text(json.dumps(summary,indent=2)+'\n');return summary
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--trace',type=pathlib.Path,required=True);p.add_argument('--case',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();r=controls(a.trace.resolve(),a.case.resolve(),a.output.resolve());print(json.dumps({k:r[k] for k in ['status','count','locally_valid_drift_frames','compiler_executions','model_executions']}))
