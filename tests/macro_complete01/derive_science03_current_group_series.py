"""One fixed series proposal versus preserved native/independent references."""
import json,time,traceback
from pathlib import Path
from fractions import Fraction as F
import mpmath as mp
from run_science03 import RECORD,sha
from run_science03_cold_material import PREVIOUS
from qualify_science03_pooled_point_source import rows
from run_science03_pooled_geometry_integral import quad
from science03_current_group_series import CurrentGroupSeries
from science03_hyperbolic_window_context import m
from derive_science03_pooled_window import Window
RAW=PREVIOUS.parent/'current-group-series'
def run():
    mp.mp.dps=75;RAW.mkdir(exist_ok=True);i=1
    while (RAW/f'selected-{i:03d}.json').exists():i+=1
    out=RAW/f'selected-{i:03d}.json';started=time.monotonic()
    native=json.loads((PREVIOUS.parent/'cached-positive-profile/O0-result.json').read_text());input=Path(native['input']);record=PREVIOUS.parent/'pooled-reference/O0-result.json'
    text=json.loads(record.read_text())['runs']['calibrated-8']['stdout'];s=CurrentGroupSeries.__new__(CurrentGroupSeries)
    result=dict(status='PREPARED',input_sha256=sha(input),record_sha256=sha(record),source_sha256=sha(__file__),
        component_sha256=sha(Path(__file__).with_name('science03_current_group_series.py')),context_sha256=sha(Path(__file__).with_name('science03_hyperbolic_window_context.py')),cases=[],fresh_oracle_work=0,
        native_implementation=False,complete_flux_quadrature_qualified=False,original_periods_launched=0,full_macro_goal_achieved=False)
    def persist():
        result.update(work=getattr(getattr(s,'o',None),'work',0),seconds=time.monotonic()-started)
        out.write_text(json.dumps(result,indent=2)+'\n')
    persist()
    try:
        CurrentGroupSeries.__init__(s,input.read_bytes(),text)
        result.update(preparation_work=s.preparation_work,proof=s.proof)
        cases=[]
        for t in rows(native['runs']['phi']['stdout'],'PROFILE_DETAIL')[:28]:
            root=quad(t[4]);cases.append(dict(label='native-root-'+t[1],delta=root*root,truth=quad(t[6]),truth_error=quad(t[7])))
        identity=json.loads((RECORD/'SCIENCE03_POOLED_REFERENCE_WINDOW_QUALIFICATION.json').read_text())['independent_identities']
        for label in ('0p1','0p2'):
            r=identity[label];born=m(F(r['window_begin_exact']))
            cases.append(dict(label='original-'+label,delta=s.q-born,truth=mp.mpf(r['value']),truth_error=mp.mpf('1e-45')))
        cases.extend([dict(label='zero',delta=mp.mpf(0),truth=mp.mpf(0),truth_error=mp.mpf(0)),
            dict(label='tiny-literal-root',delta=mp.mpf('1e-200')**2),dict(label='domain2-entry',delta=s.q-s.new[1]['E'])])
        for case in cases:
            s.o.pay();before=s.o.work;v,e=s.evaluate_delta(case['delta']);r={k:str(x) for k,x in case.items()}
            r.update(value=str(v),allowance=str(e),query_work=s.o.work-before,total_work=s.o.work)
            if 'truth' in case:
                difference=abs(v-case['truth']);r['difference']=str(difference);assert difference<=e+case['truth_error']+mp.mpf('1e-30')
            if case['label']=='tiny-literal-root':
                assert s.q-case['delta']==s.q and v>0 and e<v
                r['rounded_birth_equals_query']=True
            result['cases'].append(r);persist()
        # An actually fresh independent primitive/tanh-sinh entry oracle,
        # charged back to this same route, never given a fresh proposal cap.
        o=Window(text);v,e=o.full_window(s.new[1]['E'],s.q)
        for _ in range(o.work):s.o.pay()
        result['fresh_oracle_work']=o.work
        result['fresh_entry_oracle']=dict(value=str(v),estimated_error=str(e),work=o.work)
        selected=result['cases'][-1];difference=abs(mp.mpf(selected['value'])-v)
        assert difference<=mp.mpf(selected['allowance'])+e
        result['fresh_entry_difference']=str(difference)
        assert s.o.work<=20000 and time.monotonic()-started<20
        result['status']='SELECTED_CURRENT_GROUP_SERIES_AND_STABLE_TINY_WINDOW_PASS';persist()
    except Exception as exc:
        result.update(status='REFUSED',reason=str(exc),traceback=traceback.format_exc());persist()
    for name in ('derive_science03_current_group_series.py','science03_current_group_series.py','science03_hyperbolic_window_context.py'):
        p=Path(__file__).with_name(name);(RAW/('source-'+sha(p)+'.py')).write_bytes(p.read_bytes())
    print(json.dumps({k:result[k] for k in ('status','work','seconds','fresh_oracle_work')}))
    if result['status']=='REFUSED':print(result['traceback'])
if __name__=='__main__':run()
