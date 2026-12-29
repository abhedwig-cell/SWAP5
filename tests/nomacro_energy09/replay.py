"""Read actual retained four-host E08 HTTP artifacts; never run the model."""
from pathlib import Path
import argparse,copy,hashlib,io,json,subprocess,sys,zipfile
from decimal import Decimal as D, localcontext
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from app.soil_energy08.protocol import frames
from app.soil_energy09.ledger import advance,restore,seal
DATA='a77f85171066d75ca53c90da80a26b83e829ffc1'


def run(output):
    output.mkdir(exist_ok=False)
    qualification=json.loads((ROOT/'integration/nomacro-energy08/QUALIFICATION.json').read_text())
    contexts=[]
    def refused(call):
        try:call()
        except ValueError as ex:return str(ex)
        raise AssertionError('Invalid physical trajectory accepted')
    for context in qualification['contexts']:
        artifact=context['artifact'];name=str(artifact['id'])
        raw=subprocess.check_output(['git','cat-file','blob',DATA+':integration/nomacro-energy08/RAW/http-final/'+name+'.zip'],cwd=ROOT)
        assert hashlib.sha256(raw).hexdigest()==artifact['digest']
        directory=output/name;directory.mkdir()
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            assert z.testzip() is None
            trace=directory/'energy08-trace.txt';trace.write_bytes(z.read('application/full/original/energy08-trace.txt'))
            cold=directory/'cold-trace.txt';cold.write_bytes(z.read('application/cold/original/energy08-trace.txt'))
            for day in (3,6):
                (directory/f'native-{day}.zip').write_bytes(z.read(f'application/full/accepted-column-1-day-{day}.zip'))
        actual=list(frames(trace));assert len(actual)==409
        state=None;at_cut=None;cut=actual[0][0]+3
        for i,frame in enumerate(actual):
            if frame[0]>=cut-1e-8 and at_cut is None:at_cut=json.loads(json.dumps(state));split=i
            before=copy.deepcopy(state);next_state=advance(state,*frame);assert state==before;state=next_state
        suffix=list(frames(cold));assert suffix==actual[split:]
        restart=at_cut
        for frame in suffix:restart=advance(restart,*frame)
        assert restart==state,'Guarded warm/cold budgets differ'
        expected=context['independent_energy']['full']
        with localcontext() as ctx:
            ctx.prec=100
            final=D(state['body']['final_stock'])-D(state['body']['initial_stock'])-D(state['body']['external_energy'])
            assert abs(final-D(expected['final_cumulative_J_cm2']))<D('1e-80')
            assert abs(D(state['body']['max_prefix'])-D(expected['max_cumulative_J_cm2']))<D('1e-80')
        first=actual[0];second=actual[1];one=advance(None,*first);negatives={}
        def altered_first(key,change):
            time,duration,c,r=copy.deepcopy(first);change(c,r);return advance(None,time,duration,c,r)
        negatives['compensating_node_errors']=refused(lambda:altered_first('temperature',lambda c,r:r['temperature'].__setitem__(slice(0,2),[r['temperature'][0]+1e-5,r['temperature'][1]-1e-5])))
        # Changing a shared interior face changes adjacent local balances by
        # equal/opposite amounts while leaving the column energy unchanged.
        assert abs(first[2]['conductance'][0]*(first[3]['temperature'][0]-first[3]['temperature'][1]))>1e-8
        negatives['equal_opposite_local_face_errors']=refused(lambda:altered_first('conductance',lambda c,r:c['conductance'].__setitem__(0,2*c['conductance'][0])))
        negatives['reported_residual']=refused(lambda:altered_first('residual',lambda c,r:r['residual'].__setitem__(0,1e-5)))
        negatives['phase_volume']=refused(lambda:altered_first('water_face',lambda c,r:c['water_face'].__setitem__(0,c['water_face'][0]+1e-4)))
        negatives['domain']=refused(lambda:altered_first('vapor',lambda c,r:c.__setitem__('vapor_active',True)))
        negatives['missing_boundary_heat']=refused(lambda:altered_first('heat',lambda c,r:c['heat_available'].__setitem__(0,False)))
        negatives['clock_gap']=refused(lambda:advance(one,second[0]+1,*second[1:]))
        bad=copy.deepcopy(one);bad['body']['external_energy']='12345'
        negatives['state_mutation']=refused(lambda:advance(bad,*second))
        time,duration,c,r=copy.deepcopy(second);c['temperature0'][0]+=1e-6
        negatives['thermal_discontinuity']=refused(lambda:advance(one,time,duration,c,r))
        time,duration,c,r=copy.deepcopy(second);c['solid'][0]+=1e-6
        negatives['material_discontinuity']=refused(lambda:advance(one,time,duration,c,r))
        # A valid accepted origin just within the absolute cumulative limit must
        # still refuse the next locally valid step when its prefix crosses it.
        two=advance(one,*second)
        with localcontext() as ctx:
            ctx.prec=100
            def residual(s):
                b=s['body'];return D(b['final_stock'])-D(b['initial_stock'])-D(b['external_energy'])
            delta=residual(two)-residual(one);assert delta
            chosen=(D('1e-9')-abs(delta)/2)*(1 if delta>0 else -1)
            body=copy.deepcopy(one['body']);body['initial_stock']=str(D(body['final_stock'])-D(body['external_energy'])-chosen);body['max_prefix']=str(abs(chosen));near=seal(body);restore(near)
        negatives['cumulative_only_crossing']=refused(lambda:advance(near,*second))
        assert 'Cumulative energy imbalance' in negatives['cumulative_only_crossing']
        # Incoming gas is genuinely active in this physical application.
        donor_frame=next(f for f in actual if any(f[2]['gas_in']))
        time,duration,c,r=copy.deepcopy(donor_frame);i=next(i for i,v in enumerate(c['gas_in']) if v>0);c['gas_source_available'][i]=False
        negatives['actual_missing_gas_donor']=refused(lambda:advance(None,time,duration,c,r))
        result=dict(artifact=artifact,actual_original_source=context['actual_source'],frames=len(actual),max_prefix_J_cm2=state['body']['max_prefix'],final_ledger=state,
                    exact_cold_ledger=True,exact_independent_reference_residual=True,negatives=negatives,model_executions=0,compiler_executions=0)
        (directory/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');contexts.append(result)
    result=dict(status='FOUR_ORIGINAL_HOST_TRACE_CUMULATIVE_GUARD_PASS',actual_guard_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),contexts=contexts,model_executions=0,compiler_executions=0,canonical_admitted=False,whole_scientific_equivalence='NOT_QUALIFIED',excluded_tillage_bottom9_model_and_negative_selections=0)
    (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status']);return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();run(a.output)
