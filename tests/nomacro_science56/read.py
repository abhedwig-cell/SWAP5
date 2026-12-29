"""Fresh independent 100-digit read of actual local binding artifacts."""
import argparse,hashlib,json,subprocess,sys
from decimal import Decimal as D,localcontext
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'tests/nomacro_energy13'))
from tests.nomacro_energy13.oracle import observe
from tests.nomacro_energy13.run import parse,write_packet
from tests.nomacro_science56.run import binding_packet
from tests.nomacro_science56.driver56 import source as actual_driver_source
H=lambda b:hashlib.sha256(b).hexdigest()
EXPECTED={'liquid-redistribution':0,'prescribed-caloric-freezing':0,
 'opposite-local-water-errors':5605,'stale-interval':5602,'wrong-context':5602,
 'wrong-generation':5602,'unknown-phase-inventory':5601,
 'liquid-only-water-convention':5603,'unknown-active-donor':5604,
 'opposite-local-heat-errors':5604,'extra-throughflow':5606,
 'extra-cancelling-gross-sources':5606,'unknown-hydraulic-ports':5601,
 'stacked-endpoint-tolerances':5607}


def read(directory,output):
    build=json.loads((directory/'BUILD.json').read_bytes())
    producer=json.loads((directory/'RESULT.json').read_bytes())
    assert build['actual_source']==producer['actual_source']=='299e11d991e646b6264ba42e8ba87d0b1cfe8abf'
    assert H((directory/'binding56.exe').read_bytes())==producer['executable_sha256']
    assert build['exit_code']==0 and producer['component_processes']==14
    assert (directory/'driver56.f90').read_text()==actual_driver_source()
    assert producer['model_executions']==producer['original_model_periods']==producer['excluded_pair_actual_selections']==0
    assert not producer['actual_soil_phase_state_producer_qualified']and not producer['whole_SWAP_energy_qualified']
    assert not producer['soil_freezing_curve_qualified']and not producer['canonical_admitted']
    for name,pin in build['source_sha256'].items():
        path=Path(name)
        assert path.is_file()and H(path.read_bytes())==pin
        if path.is_relative_to(ROOT):
            relative=path.relative_to(ROOT).as_posix()
            b=subprocess.check_output(['git','show',build['actual_source']+':'+relative],cwd=ROOT)
            assert pin in (H(b),H(b.replace(b'\n',b'\r\n')))
    for name,pin in build['pure_helper_sha256'].items():assert H((ROOT/name).read_bytes())==pin
    assert {p.name for p in directory.iterdir()if p.is_dir()}==set(EXPECTED)
    rows=[]
    for name,status in EXPECTED.items():
        case=directory/name;inputs=json.loads((case/'INPUT.json').read_bytes());c=inputs['caloric'];h=inputs['hydraulic']
        assert inputs['expected_status']==status
        packet=output/(build['optimization']+'-'+name+'.caloric.txt');write_packet(packet,c)
        assert packet.read_bytes()==(case/'caloric.txt').read_bytes()
        binding_packet(packet,h);assert packet.read_bytes()==(case/'binding.txt').read_bytes()
        for prefix in ('phase','binding'):
            assert(case/(prefix+'-before.bin')).read_bytes()==(case/(prefix+'-after.bin')).read_bytes()
        for prefix in ('control','control-binding'):
            assert(case/(prefix+'-before.txt')).read_bytes()==(case/(prefix+'-retry.txt')).read_bytes()
        lines=(case/'binding-result.txt').read_text().splitlines();flags=lines[0].split()
        assert int(flags[0])==status and(flags[2]=='T')==(status==0)and flags[3:]==['F','F']
        parent=parse(case/'parent-result.txt');reference=observe(c)
        assert reference==json.loads((case/'INDEPENDENT_CALORIC.json').read_bytes())
        with localcontext()as ctx:
            ctx.prec=100;ex=D.from_float
            masses=[[sum(ex(c[key][i][j])for i,p in enumerate(c['phase'])if p in (1,2,3))-ex(h['water'+str(k)][j])for j in range(len(h['water0']))]for k,key in enumerate(('m0','m1'))]
            maximum=max(abs(v)for row in masses for v in row)
            ports={key:[sum(ex(c[key][i][j])for i,p in enumerate(c['phase'])if p in (1,2,3))-ex(h[key][j])for j in range(len(h[key]))]for key in ('face','source_in','source_out')}
            hydraulic=[ex(h['water1'][j])-ex(h['water0'][j])-ex(h['face'][j])+ex(h['face'][j+1])-ex(h['source_in'][j])+ex(h['source_out'][j])for j in range(len(h['water0']))]
            max_port=max(abs(v)for row in ports.values()for v in row);max_hydraulic=max(map(abs,hydraulic))
            if int(flags[1])==0:
                for i,value in enumerate((maximum,max_port,max_hydraulic),1):assert abs(D(lines[i])-value)<=D('1e-30')
                vectors=[*masses,ports['face'],ports['source_in'],ports['source_out'],hydraulic]
                assert len(lines)==10
                for line,vector in zip(lines[4:],vectors):
                    published=list(map(D,line.split()));assert len(published)==len(vector)
                    assert all(abs(a-b)<=D('1e-30')for a,b in zip(published,vector))
            local_mass=max(abs(D(v))for v in reference['mass_residual'])
            local_energy=max(abs(D(v))for v in reference['energy_residual'])
            if status==0:
                assert max(maximum,max_port,max_hydraulic)<=D.from_float(1e-12)
                assert local_mass<=D.from_float(1e-12)and local_energy<=D.from_float(1e-5)
                assert parent['admissible']and not parent['phase_equilibrium']and not parent['whole_swap']
                for key,values in reference.items():
                    tolerances=[D('6.25e-14'),D('6.25e-14'),D('6.25e-7')]if key=='columns'else[D('6.25e-14')if key in ('mass_residual','phase_column')else D('6.25e-7')]*len(values)
                    assert len(parent[key])==len(values)
                    assert all(abs(ex(v)-D(r))<=t for v,r,t in zip(parent[key],values,tolerances))
            else:
                assert not parent['admissible']and not parent['evaluated']
            if name=='opposite-local-water-errors':
                assert sum(masses[1])==sum(masses[0])and maximum>D('1e-12')
                assert local_mass==local_energy==0 and int(flags[1])==0
            elif name=='stale-interval':assert h['t1']!=h['phase_t1']
            elif name=='wrong-context':assert h['context']!=h['phase_context']
            elif name=='wrong-generation':assert h['generation']!=h['phase_generation']
            elif name=='unknown-phase-inventory':assert h['partition_known']is False
            elif name=='liquid-only-water-convention':assert h['water_convention']!=1
            elif name=='unknown-active-donor':assert c['face'][0][0]>0 and c['boundary_t_known'][0][0]is False and int(flags[1])==1
            elif name in ('extra-throughflow','extra-cancelling-gross-sources'):assert max_port==1 and max_hydraulic==0 and maximum<D.from_float(1e-12)and int(flags[1])==0
            elif name=='unknown-hydraulic-ports':assert h['ports_known']is False
            elif name=='stacked-endpoint-tolerances':assert maximum<=D.from_float(1e-12)and max_port==0 and max_hydraulic>D.from_float(1e-12)and int(flags[1])==0
            elif name=='opposite-local-heat-errors':assert D(reference['columns'][2])==0 and local_energy==1 and int(flags[1])==5
        rows.append(dict(name=name,status=status,maximum_independent_water_binding_residual_kg_m2=str(maximum),
          maximum_independent_port_residual_kg_m2=str(max_port),maximum_independent_hydraulic_residual_kg_m2=str(max_hydraulic),
          maximum_independent_caloric_mass_residual_kg_m2=str(local_mass),
          maximum_independent_caloric_energy_residual_J_m2=str(local_energy),
          input_bytes_unchanged=True,clean_same_process_retry_exact=True,
          rejected_result_has_no_admissible_parent_ledger=status!=0))
    return dict(optimization=build['optimization'],actual_binary_source=build['actual_source'],
      executable_sha256=producer['executable_sha256'],contexts=rows,
      two_valid_bound_caloric_observations=True,twelve_actual_coupling_refusals=True,
      model_executions=0,compiler_executions=0)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--O0',type=Path,required=True);p.add_argument('--O2',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();assert not subprocess.check_output(['git','status','--porcelain'],cwd=ROOT)
    assert a.output.is_dir()and not list(a.output.iterdir())
    reports=[read(a.O0,a.output),read(a.O2,a.output)]
    result=dict(status='INDEPENDENT_LOCAL_CALORIC_HYDRAULIC_WATER_AND_PORT_BINDING_READ_PASS',
      actual_reader_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),
      reader_sha256=H(Path(__file__).read_bytes()),variants=reports,
      actual_soil_phase_state_producer_qualified=False,soil_freezing_curve_qualified=False,
      whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',
      canonical_admitted=False,model_executions=0,compiler_executions=0,excluded_pair_actual_selections=0)
    (a.output/'INDEPENDENT_V1.json').write_text(json.dumps(result,indent=2))
    print(result['status'])
