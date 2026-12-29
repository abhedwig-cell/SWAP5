"""Read actual donor observations against the original independent temperature law."""
from datetime import date
from pathlib import Path
import hashlib,json,math,re

def observe(profile,inputs,resolve_path=Path):
    profile=Path(profile) if isinstance(profile,str) else profile
    inputs=Path(inputs) if isinstance(inputs,str) else inputs
    q=json.loads((profile/'RESULT.json').read_bytes())
    text=(inputs/'swap.swp').read_text(encoding='cp1252')
    def parameter(name):
        values=re.findall(r'(?mi)^\s*'+name+r'\s*=\s*([^!\r\n]+)',text)
        assert len(values)==1,name
        return float(values[0].strip().replace('D','e').replace('d','e'))
    constant=parameter('SWHEA')==0
    if not constant:
        assert parameter('SWCALT')==1
        amplitude,mean,reference,damping=[parameter(v) for v in ('TAMPLI','TMEAN','TIMREF','DDAMP')]
    records=[]
    def read(root):
        raw=(root/'original/donor.stdout').read_bytes()
        result=[]
        for line in raw.decode('utf8').splitlines():
            if not line.startswith('HYBRID_TILLAGE_TEMPERATURE '):continue
            values=list(map(float,line.split()[1:]));assert (len(values)-2)%2==0
            clock,daynr=values[:2];n=(len(values)-2)//2
            z,actual=values[2:2+n],values[2+n:]
            assert n>0 and all(math.isfinite(v) for v in values)
            assert all(v<0 for v in z) and all(a>b for a,b in zip(z,z[1:]))
            expected=[12.0]*n if constant else [mean+amplitude*math.sin(math.pi/2+2*math.pi/365*(daynr-reference)+depth/damping)*math.exp(depth/damping) for depth in z]
            error=max(abs(a-b) for a,b in zip(actual,expected))
            assert error<=1e-12,(clock,daynr,error,actual[:3],expected[:3])
            result.append(dict(clock=clock,daynr=daynr,z=z,temperature=actual,maximum_error=error))
        assert result,'Missing actual thermal observations'
        records.append(dict(path=str(root),stdout_sha256=hashlib.sha256(raw).hexdigest(),observations=len(result),maximum_temperature_error=max(v['maximum_error'] for v in result)))
        return result
    warm=read(profile/'trajectory')
    assert len(warm)==q['days']+1
    start_clock=warm[0]['clock'];start=date.fromisoformat(re.search(r'(?mi)^\s*TSTART\s*=\s*(\d{4}-\d{2}-\d{2})',text)[1])
    for day,row in enumerate(warm):
        assert row['clock']==start_clock+day
        # Original TimeControl initializes daynr=nint(tstart-timjan1),
        # then increments at day start: Jan-1 initial receipt is day zero.
        assert row['daynr']==start.timetuple().tm_yday-1+day
    for cold in q['cold']:
        root=resolve_path(cold['actual_output']);actual=read(root)
        low,high=cold['start'],cold['end']
        assert len(actual)==high-low+1
        # The restored initial field and every completed cold day are exact.
        assert actual==warm[low:high+1]
    return dict(status='INDEPENDENT_ORIGINAL_TILLAGE_TEMPERATURE_LAW_AND_COLD_ENDPOINTS_PASS',constant=constant,actual_binary_producer=q['actual_binary_producer_source'],observations=records,model_executions=0,compiler_executions=0,canonical_admission=False)
