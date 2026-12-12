"""Bounded real E08 worker/publication interaction for the new acceptance owner."""
from pathlib import Path
import argparse,copy,json,os,subprocess,sys,zipfile
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from app.soil_energy08 import original_project as model
from app.soil_energy09.transactions import EnergyColumn


def native(path):
    with zipfile.ZipFile(path) as z:return {n:z.read(n) for n in model.host.CHECKPOINT_FILES}


def run(output,opt):
    output.mkdir(exist_ok=False)
    def call(script,*args):
        subprocess.run([sys.executable,'-B',str(ROOT/script),*map(str,args)],cwd=ROOT,check=True,timeout=900)
    call('tools/solute/run_water.py','--no-macro-release','--prepare-sources','--reference-work',output/'provider')
    case=ROOT/'reference/swap-4.3.1/projects/1.hupselbrook';forcing=ROOT/'tests/nomacro_energy08/fixtures/warm_reservoir.dat'
    call('tools/solute/run_original_project.py','--project',case,'--reference-work',output/'provider','--build-only','--kernel-opt',opt,'--donor-opt',opt,'--output',output/'parent')
    model.build(output/'parent',output/'provider/build',output/'energy',opt,case)
    events=[]
    def refused(call):
        try:call()
        except ValueError as ex:return str(ex)
        raise AssertionError('Invalid proposal accepted')
    column=EnergyColumn(output/'energy',case,forcing,output/'warm')
    first=column.prepare();payload=native(column.pending[1]);ledger=copy.deepcopy(column.pending[4]['energy09']['ledger'])
    unguarded=column.pending[1]
    events.append(dict(old_checkpoint_refusal=refused(lambda:EnergyColumn(output/'energy',case,forcing,output/'unguarded-control',origin=unguarded,day=1))))
    assert column.day==0 and column.ledger is None and column.origin is None
    column.discard(first);assert column.ledger is None
    retry=column.prepare();assert native(column.pending[1])==payload and column.pending[4]['energy09']['ledger']==ledger
    origin=column.accept(retry);assert native(origin)==payload and column.ledger==ledger
    digest=model.H(origin.read_bytes());events.append('REAL_PREPARE_DISCARD_DIRECT_RETRY_ACCEPT_EXACT')
    cold=EnergyColumn(output/'energy',case,forcing,output/'cold',origin=origin,day=1)
    assert cold.ledger==column.ledger
    trial=column.prepare();physical=native(column.pending[1]);next_ledger=copy.deepcopy(column.pending[4]['energy09']['ledger'])
    trace=column._ledger_proposal[1];original_trace=trace.read_bytes();trace.write_bytes(original_trace+b'\n')
    events.append(dict(trace_mutation_refusal=refused(lambda:column.accept(trial))))
    assert model.H(origin.read_bytes())==digest and column.day==1 and column.ledger==ledger
    trace.write_bytes(original_trace)
    receipt=copy.deepcopy(column.pending[4]);column.pending[4]['energy09']['ledger']['body']['external_energy']='0'
    events.append(dict(receipt_mutation_refusal=refused(lambda:column.accept(trial))))
    column.pending=(*column.pending[:4],receipt)
    accepted=column.accept(trial);assert native(accepted)==physical and column.ledger==next_ledger
    restored=cold.prepare();assert native(cold.pending[1])==physical and cold.pending[4]['energy09']['ledger']==next_ledger
    end=cold.accept(restored);assert native(end)==native(accepted) and cold.ledger==column.ledger
    assert model.H(origin.read_bytes())==digest
    events.append('REAL_NATIVE_COLD_PUBLICATION_AND_CUMULATIVE_LEDGER_EXACT')
    with zipfile.ZipFile(end) as z:
        manifest=json.loads(z.read('checkpoint.json'));assert manifest['receipt']['energy09']['ledger']==next_ledger
    result=dict(status='REAL_GUARDED_ENERGY_PROCESS_AND_DURABLE_NATIVE_PASS',opt=opt,actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),events=events,final_ledger=column.ledger,unique_primary_days=2,new_short_worker_attempts=column.attempt+cold.attempt,whole_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_tillage_bottom9_model_and_negative_selections=0)
    (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output.resolve(),a.opt)
