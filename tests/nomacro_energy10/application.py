"""Actual top-flux table/cache/energy/cold/publication interaction."""
from pathlib import Path
from datetime import date
from decimal import Decimal as D,localcontext
import argparse,copy,json,sys,subprocess,zipfile
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'tests/nomacro_energy08'))
from app.soil_energy08 import original_project as model
from app.soil_energy08.protocol import frames
from app.soil_energy09.transactions import EnergyColumn
from audit import audit


def native(path):
    with zipfile.ZipFile(path) as z:return {k:z.read(k) for k in model.host.CHECKPOINT_FILES}


def boundary_audit(trace,boundary,roles):
    actual=list(frames(trace));rows=[line.split() for line in boundary.read_text().splitlines()]
    assert len(actual)==len(rows)>0
    times=[D(37256)+(date.fromisoformat(d)-date(2002,1,1)).days for d in roles['dates']]
    values=[D(v)*D(str(roles['GC'])) for v in roles['raw_table_W_m2']]
    error=cache_error=D(0);signs=set();cursors=set()
    with localcontext() as ctx:
        ctx.prec=100
        exact=lambda x:D.from_float(float(x))
        for (t,dt,c,r),row in zip(actual,rows):
            assert len(row)==9 and row[0]=='ENERGY10_BOUNDARY'
            time,duration,flux,conductivity,dz,temp,cache=map(float,row[1:-1]);cursor=int(row[-1])
            assert (time,duration)==(t,dt) and temp==r['temperature'][0] and dz==c['dz'][0] and c['contact'][0]==0
            x=exact(time)
            if x<=times[0]:q=values[0];position=1
            elif x>times[-1]:q=values[-1];position=2*len(times)-1
            else:
                i=next(i for i in range(1,len(times)) if times[i]>=x)
                q=values[i-1]+(x-times[i-1])*(values[i]-values[i-1])/(times[i]-times[i-1]);position=2*(i-1)+1
            expected=q*exact(8.64)
            assert abs(exact(flux)-expected)<=D('1e-10') and cursor==position
            discrepancy=abs(exact(c['heat_into'][0])-expected*exact(dt))
            assert discrepancy<=D('1e-10'),'Original table/GC/unit/start-time heat amount differs'
            expected_cache=exact(temp)+exact(flux)*D('.5')*exact(dz)/exact(conductivity)
            cache_discrepancy=abs(exact(cache)-expected_cache);assert cache_discrepancy<=D('1e-10')
            error=max(error,discrepancy);cache_error=max(cache_error,cache_discrepancy);signs.add(flux>0);cursors.add(cursor)
    assert signs=={True,False} and len(cursors)>1
    return dict(status='INDEPENDENT_ORIGINAL_TABLE_GC_UNITS_CURSOR_AND_ACCEPTED_CACHE_PASS',frames=len(rows),max_heat_amount_error_J_cm2=str(error),max_cache_error_K=str(cache_error),positive_and_negative_flux=True,original_positions=sorted(cursors))


def run(bundle,case,forcing,output):
    output.mkdir(exist_ok=False);events=[];roles=json.loads((case.parent/'INPUT_ROLES.json').read_text())
    result=dict(status='RUNNING',actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),events=events,unique_primary_days=3,original_B1_changed=False,whole_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_tillage_bottom9_model_and_negative_selections=0)
    def save():(output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n')
    def passed(name,details=True):events.append(dict(name=name,result=details));save();print(name,'PASS',flush=True)
    save();model.run(bundle,case,forcing,output/'full',3)
    passed('independent_full_energy',audit(output/'full/original/energy08-trace.txt'))
    passed('actual_original_top_flux_cache',boundary_audit(output/'full/original/energy08-trace.txt',output/'full/original/energy10-boundary.txt',roles))
    original=output/'full/accepted-column-1-day-1.zip';before=model.H(original.read_bytes())
    model.run(bundle,case,forcing,output/'cold',3,restart=original,restart_day=1)
    all_frames=list(frames(output/'full/original/energy08-trace.txt'));cut=all_frames[0][0]+1
    assert [f for f in all_frames if f[0]>=cut-1e-8]==list(frames(output/'cold/original/energy08-trace.txt'))
    warm_rows=[line for line in (output/'full/original/energy10-boundary.txt').read_text().splitlines() if float(line.split()[1])>=cut-1e-8]
    assert warm_rows==(output/'cold/original/energy10-boundary.txt').read_text().splitlines()
    assert native(output/'full/accepted-column-1-day-3.zip')==native(output/'cold/accepted-column-1-day-3.zip') and model.H(original.read_bytes())==before
    passed('full_native_every_frame_and_boundary_cache_cold_exact',audit(output/'cold/original/energy08-trace.txt'))
    column=EnergyColumn(bundle,case,forcing,output/'transaction');proposal=column.prepare();payload=native(column.pending[1]);ledger=copy.deepcopy(column.pending[4]['energy09']['ledger'])
    assert column.day==0 and column.ledger is None;column.discard(proposal)
    retry=column.prepare();assert native(column.pending[1])==payload and column.pending[4]['energy09']['ledger']==ledger
    accepted=column.accept(retry);assert native(accepted)==native(original)
    restored=EnergyColumn(bundle,case,forcing,output/'transaction-cold',origin=accepted,day=1)
    warm=column.prepare();cold=restored.prepare()
    assert native(column.pending[1])==native(restored.pending[1])==native(output/'full/accepted-column-1-day-2.zip')
    assert column.pending[4]['energy09']['ledger']==restored.pending[4]['energy09']['ledger']
    a=column.accept(warm);b=restored.accept(cold);assert native(a)==native(b) and column.ledger==restored.ledger
    passed('guarded_discard_retry_accept_and_native_cold_exact')
    conflict=output/'conflicting-reservoir.dat';conflict.write_text('ENERGY08_LOCAL_DISPLACEMENT_V1\n1\n20 12 15 10 14 8\n18 12\n')
    try:model.preflight(case,conflict)
    except ValueError as ex:assert 'mode0' in str(ex);reason=str(ex)
    else:raise AssertionError('Conflicting flux/reservoir forcing accepted')
    passed('conflicting_reservoir_refused_before_process',reason)
    result['status']='REAL_TOP_FLUX_FULL_ENERGY_CACHE_NATIVE_AND_CUMULATIVE_ACCEPTANCE_PASS';result['final_guarded_ledger']=column.ledger;save();return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--bundle',type=Path,required=True);p.add_argument('--case',type=Path,required=True);p.add_argument('--forcing',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();run(a.bundle.resolve(),a.case.resolve(),a.forcing.resolve(),a.output.resolve())
