"""Actual paid native reference curve in the existing selected source proposal.

The immutable high-precision support/config/contour and max-partition driver
is retained. No Python coefficients or real reference windows are computed;
one native source-bound session prepares and evaluates those values. This
remains a hybrid potential/accurate-reference gate, not a fully native flux.
"""
import json,sys,hashlib
from pathlib import Path
import mpmath as mp
import derive_science03_potential_reference as driver
import derive_science03_native_prefix_packet as packet
from science03_current_group_series import CurrentGroupSeries
from science03_native_curve_session import NativeCurveSession
from audit_science03_pooled_stock_native import parse
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'native-curve-packet'

def run(opt='O0',cap=20000):
    cap=int(cap);raw=RAW/opt;raw.mkdir(parents=True,exist_ok=True)
    snapshot=raw/('source-'+sha(__file__)+'.py');snapshot.write_bytes(Path(__file__).read_bytes())
    instances=[];bridge=PREVIOUS.parent/'current-curve-native'/f'{opt}-bridge.json'
    class NativeSeries(CurrentGroupSeries):
        def _coefficients(self,a,c,g,alpha):return []
        def __init__(self,data,text,limit=20000):
            self.native=None;instances.append(self)
            super().__init__(data,text,limit)
            for d in self.new:
                # Metadata only; a Python coefficient/primitive path is not
                # exposed by this owner. Native preparation is paid below.
                del d['p'];del d['tail_rate']
            actual=parse(data)
            for source,frame in zip(actual['frames'],self.o.frames,strict=True):
                assert source['node']==frame['node']
                for ep in (0,1):
                    # Preserve the existing two original source-vector
                    # visits per endpoint (capacity and actual stock).
                    self.o.pay();self.o.pay();suffix='begin' if ep==0 else 'end'
                    for field,key in (('capacity','c'),('water','w')):
                        assert list(map(mp.mpf,source[field+'_'+suffix]))==frame[key+str(ep)]
                    assert mp.mpf(source['time'][ep])==frame['t'+str(ep)]
                    assert mp.mpf(source['time'][2+ep])==frame['th'+str(ep)]
            expected=(.405,.055,2.129973435840454,.7873493975544719,1.,10.,.5,.5,.98)
            for a,b in zip(self.cfg,expected,strict=True):self.o.pay();assert a==mp.mpf(b)
            build=json.loads(bridge.read_text());assert hashlib.sha256(data).hexdigest()==build['basis_unit']['input_sha256']
            self.native=NativeCurveSession(build,limit-self.o.work)
            for _ in range(self.native.creation['work']):self.o.pay()
            if self.native.creation['status']!=1:raise driver.Unsupported('native curve preparation refusal')
            self.preparation_work=self.o.work
        def _evaluate_delta(self,delta):
            r=self.native.query(delta,cap-self.o.work)
            for _ in range(r['work']):self.o.pay()
            if r['status']!=1:raise driver.Unsupported('native curve query refusal')
            return mp.mpf(r['value']),mp.mpf(r['allowance'])
    driver.CurrentGroupRecurrence=NativeSeries;packet.RAW=RAW
    try:packet.run(opt,cap)
    finally:
        for s in instances:
            if s.native is not None:s.native.close()
    out=sorted(raw.glob('combined-*.json'))[-1];r=json.loads(out.read_text())
    r.update(native_curve_sessions=[dict(creation=s.native.creation,trace=s.native.trace,native_work=s.native.spent,whole_work=s.o.work) for s in instances],
        native_curve_bridge=dict(record=str(bridge),record_sha256=sha(bridge),build=json.loads(bridge.read_text())),
        native_curve_wrapper=dict(source=str(snapshot),source_sha256=sha(__file__)),
        native_curve_session_source=dict(source=str(Path(__file__).with_name('science03_native_curve_session.py')),source_sha256=sha(Path(__file__).with_name('science03_native_curve_session.py'))),
        real_reference_curve_computed_in_native=True,python_coefficient_generation_omitted=True,complete_native_potential=False,
        native_reference_published=False,whole_coupled_source_qualified=False,full_macro_goal_achieved=False)
    out.write_text(json.dumps(r,indent=2)+'\n')
if __name__=='__main__':run(*sys.argv[1:])
