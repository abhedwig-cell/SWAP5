"""Independent exact caloric/exterior read; no temperature inverse or water replay."""
import argparse,hashlib,json,math,struct,subprocess
from decimal import Decimal
from fractions import Fraction as F
from pathlib import Path
from tests.nomacro_science71.git_bytes import RetainedArchive
from tests.nomacro_science81.build_scalar81 import WATER
ROOT=Path(__file__).resolve().parents[2];EL=F(1,10**5);ML=F(1,10**12)
H=lambda b:hashlib.sha256(b).hexdigest()

def main(directory,output):
    def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
    actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
    b=json.loads((directory/'BUILD.json').read_bytes());assert b['status']=='COLD_SCALAR81_EXECUTED_INDEPENDENT_READ_PENDING'
    assert len(b['source_sha256'])==12 and b['actual_compiles']==3 and b['actual_links']==2 and b['actual_scalar_processes']==2 and b['actual_water_model_processes']==0
    assert all(e['returncode']==0 for e in b['events'])
    for path,pin in b['source_sha256'].items():
        assert H(git('show',b['actual_source']+':'+path))==pin and H(git('show',actual+':'+path))==pin
    custody=json.loads((directory/'COLD_WATER_INPUT_CUSTODY.json').read_bytes())
    assert custody['pin']==WATER and H((directory/'COLD_ACTUAL_WATER_INPUT.txt').read_bytes())==custody['input_sha256']
    water=RetainedArchive(WATER)
    for r in custody['rows']:
        raw=water.read(r['retained_member']);assert H(raw)==r['retained_member_sha256']
        block=raw.decode().split('CASE ')[r['case']];lines=block.splitlines();assert lines[0].split()==[str(r['nodes']),str(r['case'])]
        def values(label):return [struct.unpack('>d',bytes.fromhex(v))[0] for v in next(s for s in lines if s.startswith(label+' ')).split()[1:]]
        assert r['surface_mass']==values('SURFACE_MASS') and r['dt_day']==values('FORCING')[0]
    scalar=RetainedArchive(b['original_scalar71_pin']);prefix='science71-scalar-surface-energy-'+b['optimization']+'-v1/compiled/'
    assert (directory/'warm_scalar.stdout').read_bytes()==scalar.read(prefix+'model.stdout')
    assert (directory/'WARM_ORIGINAL_INPUT.txt').read_bytes()==scalar.read(prefix+'ACTUAL_WATER_INPUT.txt')
    for row in b['reused_objects'].values():assert H(scalar.read(row['member']))==row['sha256']
    for event in b['events']:
        for stream in ['stdout','stderr']:assert H((directory/(event['kind']+'.'+stream)).read_bytes())==event[stream+'_sha256']
        assert not (directory/(event['kind']+'.stderr')).read_bytes()
    for kind,pin in b['executable_sha256'].items():assert H((directory/(kind+'_scalar81.exe')).read_bytes())==pin
    lines=iter((directory/'cold_scalar.stdout').read_text().splitlines())
    assert next(lines)=='SCIENCE81_ACTUAL_FROZEN_WATER_LIQUID_SKIN_SCALAR_ENERGY_V1'
    def bits(label,count):
        words=next(lines).split();assert words.pop(0)==label and len(words)==count
        return [struct.unpack('>d',bytes.fromhex(v))[0] for v in words]
    maxima={k:F(0) for k in ['surface_energy','surface_mass','contact_law','heat_rounding','atmosphere_roundtrip']}
    rows=[];negative=0;runoff_counter=0;vapor_counter=0;calls=0
    for source in custody['rows']:
        assert next(lines).split()==['CLOSED_WARM_SOIL_GUARD_REFUSAL','7111']
        assert next(lines).split()==['CASE',str(source['nodes']),str(source['case'])]
        inp=bits('INPUT',12);atm=list(map(F,bits('ATMOSPHERE',8)));out=list(map(F,bits('OUTPUT',5)))
        assert all(map(math.isfinite,inp[:8]+inp[9:]))
        m0,t0,m1,rain,infil,bare,vapor,runoff=map(F,inp[:8]);donor=F(inp[8]) if rain>0 else F(0)
        dt,soil,conduct=map(F,inp[9:]);t,contact,finalmass,finalt,stageheat=out
        assert inp[0]==source['surface_mass'][0] and inp[2:8]==source['surface_mass'][1:]
        assert inp[9]==source['dt_day'] and soil==F(-.02) and bare==0 and 0<t<=20 and finalmass==m1
        assert finalt==(t if m1>0 else 0)
        sw,lw,duration,albedo,emiss,sigma,aircontact,airtemp=atm
        terms=[(1-albedo)*sw,emiss*lw,emiss*sigma*duration*(t+F('273.15'))**4,aircontact*(airtemp-t)]
        atmosphere=terms[0]+terms[1]-terms[2]+terms[3]
        hl=lambda x:4180*x
        hv=lambda x:2501000+1819*x
        energy=m1*hl(t)+(infil+runoff)*hl(t)+vapor*hv(t)-m0*hl(t0)-rain*hl(donor)-atmosphere+contact
        mass=m1-m0-rain+infil+runoff+vapor
        contact_error=contact-conduct*dt*86400*(t-soil)
        rounding=stageheat+contact-atmosphere
        diagnostics=next(lines).split();assert diagnostics.pop(0)=='DIAGNOSTICS' and len(diagnostics)==8
        measured=list(map(lambda x:F(Decimal(x)),diagnostics))
        assert abs(energy-measured[6])<F(1,10**22)
        assert abs(rounding-measured[5])<F(1,10**22)
        atmosphere_error=max(abs(x-y) for x,y in zip([atmosphere,*terms],measured[:5]))
        assert atmosphere_error<F(1,10**22)
        assert abs(energy)<=EL/1024 and abs(mass)<=ML and abs(contact_error)<=EL/1024 and abs(rounding)<=EL/1024
        costs=next(lines).split();assert costs.pop(0)=='COST' and len(costs)==4
        assert 3<=int(costs[0])<=132 and int(costs[3])==1;calls+=int(costs[0])
        if runoff>0:
            assert abs(energy-runoff*hl(t))>EL;runoff_counter+=1
        if vapor>0:
            assert abs(energy-vapor*hv(t))>EL;vapor_counter+=1
        for j in range(1,11):
            words=next(lines).split();assert words[:2]==['NEGATIVE',str(j)] and int(words[2])!=0;negative+=1
        for name,value in [('surface_energy',energy),('surface_mass',mass),('contact_law',contact_error),('heat_rounding',rounding),('atmosphere_roundtrip',atmosphere_error)]:maxima[name]=max(maxima[name],abs(value))
        rows.append(dict(nodes=source['nodes'],case=source['case'],temperature_C=float(t),energy_residual_exact=str(energy),mass_residual_exact=str(mass),actual_scalar_evaluations=int(costs[0]),actual_phase_calls=int(costs[3])))
    assert next(lines).split()==['COMPLETE','8','80'] and next(lines,None) is None
    assert runoff_counter==2 and vapor_counter==2
    result=dict(status='COLD_RECEIVER_POSITIVE_LIQUID_SKIN_ON_RETAINED_FROZEN_WATER_INDEPENDENTLY_READ',actual_producer=b['actual_source'],actual_reader=actual,positive_cases=8,actual_refusals=negative,actual_scalar_evaluations=calls,runoff_omission_counterexamples=runoff_counter,vapor_omission_counterexamples=vapor_counter,rows=rows,maxima={k:float(v) for k,v in maxima.items()},cold_receiver_scalar_component_locally_qualified=True,optimization=b['optimization'],closed_warm_soil_guard_refusals=8,warm71_original_outputs_exact=True,actual_new_water_model_executions=0,selected_inputs_unchanged_and_temperature_heat_direct_retry_exact=True,full_thermal_surface_composition_qualified=False,whole_SWAP_energy_qualified=False,universal_private_rollback_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',reader_model_executions=0,reader_compiler_executions=0,unchanged_water_model_executions=0,excluded_pair_actual_selections=0)
    assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
    output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='rows'}))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.directory,a.output)
