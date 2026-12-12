"""A changed active TGS boundary cannot reuse an accepted forcing identity."""
from pathlib import Path
import argparse,copy,json,subprocess,sys
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from app.soil_energy08 import original_project as model
from app.soil_energy09.transactions import EnergyColumn


def check(bundle,case,forcing,origin,output):
    column=EnergyColumn(bundle,case,forcing,output,origin=origin,day=2)
    table=case/'energy10.tgs';before=table.read_bytes();assert before.count(b'GC = 1.25')==1
    origin_hash=model.H(origin.read_bytes());accepted=copy.deepcopy(column.ledger)
    try:
        table.write_bytes(before.replace(b'GC = 1.25',b'GC = 1.26'))
        try:column.prepare()
        except (ValueError,AssertionError) as ex:assert 'Original input changed' in str(ex);reason=str(ex)
        else:raise AssertionError('Changed active heat-flux table reused the accepted origin')
    finally:table.write_bytes(before)
    assert column.attempt==0 and column.pending is None and column.ledger==accepted and model.H(origin.read_bytes())==origin_hash
    assert table.read_bytes()==before and not list(column.output.glob('trial-*'))
    result=dict(status='ACTIVE_TGS_CHANGED_INPUT_REFUSED_BEFORE_WORKER_PASS',actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),refusal=reason,original_table_sha256=model.H(before),original_origin_sha256=origin_hash,model_executions=0,compiler_executions=0,excluded_tillage_bottom9_model_and_negative_selections=0)
    (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--bundle',type=Path,required=True);p.add_argument('--case',type=Path,required=True);p.add_argument('--forcing',type=Path,required=True);p.add_argument('--origin',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();print(json.dumps(check(a.bundle,a.case,a.forcing,a.origin,a.output)))
