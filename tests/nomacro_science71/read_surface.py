"""Independent exact-binary mass and enthalpy read; never solve temperature."""
import argparse,hashlib,json,math,struct,subprocess
from decimal import Decimal
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()
ML=F(1,10**12);EL=F(1,10**5)

def values(line,label):
    words=line.split();assert words.pop(0)==label
    return [struct.unpack('>d',bytes.fromhex(s))[0] for s in words]

def main(directory,output):
    actual=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    assert not subprocess.check_output(['git','status','--porcelain'],cwd=ROOT)
    build=json.loads((directory/'BUILD.json').read_bytes())
    assert build['status']=='REAL_SURFACE_PORT_DRIVER_EXECUTED_INDEPENDENT_READ_PENDING'
    assert build['compiled_closure_files']==5 and build['compiler_executions']==6 and build['model_executions']==1
    assert all(v['returncode']==0 for v in build['events'])
    for path,pin in build['model_source_sha256'].items():
        assert H(subprocess.check_output(['git','show',build['actual_source']+':'+path],cwd=ROOT))==pin
        assert H(subprocess.check_output(['git','show',actual+':'+path],cwd=ROOT))==pin
    lines=iter((directory/'model.stdout').read_text().splitlines());rows=[];energy=F(0);water=F(0)
    for _ in range(9):
        words=next(lines).split();assert len(words)==2 and words[0]=='CASE';name=words[1]
        status=next(lines).split();assert status[:3]==['STATUS','0','T']
        inp=values(next(lines),'INPUT');out=values(next(lines),'OUTPUT');assert len(inp)==8 and len(out)==6
        m0,t0,rain,tr,heat,liquid,vapor,m1=inp
        assert all(math.isfinite(v) for i,v in enumerate(inp) if i!=3) and all(math.isfinite(v) for v in out)
        assert min(m0,rain,liquid,vapor,m1)>=0 and out[0]==m1 and out[1]==0 and out[4:]==[liquid,vapor]
        if rain>0:assert math.isfinite(tr) and 0<tr<=50
        else:assert math.isnan(tr), 'Explicit unused donor negative-control witness'
        used=out[3]
        if m1>0:assert out[2]==used and status[3]=='T'
        else:assert out[2]==0 and status[3]=='F'
        if m1+liquid+vapor>0:assert 0<used<=50 and status[4]=='T'
        else:assert used==0 and status[4]=='F'
        dm=F(m1)-F(m0)-F(rain)+F(liquid)+F(vapor)
        # Check the measured candidate and outgoing donors; no caloric inverse.
        incoming=F(rain)*4180*F(tr) if rain else F(0)
        de=F(m1)*4180*F(out[2])-F(m0)*4180*F(t0)-incoming-F(heat)
        de+=F(liquid)*4180*F(used)+F(vapor)*(2501000+1819*F(used))
        assert abs(dm)<=ML and abs(de)<=EL,(name,float(dm),float(de))
        reported=next(lines).split();assert reported[0]=='RESIDUAL' and len(reported)==3
        assert abs(F(Decimal(reported[1]))-dm)<F(1,10**28)
        assert abs(F(Decimal(reported[2]))-de)<F(1,10**18)
        vapor_energy=F(vapor)*(2501000+1819*F(used))
        if vapor:assert abs(de-vapor_energy)>EL
        rows.append(dict(case=name,input_bits=[struct.pack('>d',v).hex() for v in inp],output_bits=[struct.pack('>d',v).hex() for v in out],mass_residual_exact=str(dm),energy_residual_exact=str(de),vapor_enthalpy_omission_actually_refused=bool(vapor)))
        water=max(water,abs(dm));energy=max(energy,abs(de))
    expected=[7101]*6+[7105,7104,7104,7104,7103,7103,7106,7102,7101,7101,7103,7101,7106]
    for i,code in enumerate(expected,1):assert next(lines).split()==['NEGATIVE',str(i),str(code)]
    assert next(lines).split()==['COMPLETE','9','19'] and next(lines,None) is None
    assert actual==subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    r=dict(status='STANDALONE_WARM_ACTUAL_ENDPOINT_LIQUID_VAPOR_PORT_ENERGY_INDEPENDENTLY_READ',actual_producer=build['actual_source'],actual_reader=actual,positive_cases=9,actual_input_refusals=19,rows=rows,max_energy_residual_J_m2=float(energy),max_water_residual_kg_m2=float(water),full_empty_liquid_and_vapor_export_cases_read=True,unused_unknown_donor_ignored_only_when_rain_zero=True,input_physical_bits_unchanged_in_actual_driver=True,standalone_warm_surface_port_qualified=True,actual_Richards_surface_composition_qualified=False,native_four_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',reader_compiler_executions=0,reader_model_executions=0,excluded_pair_actual_selections=0)
    output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='rows'}))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.directory,a.output)
