"""Local-first caloric/water interface qualification; no model timestepping."""
import argparse,copy,hashlib,json,shutil,subprocess,sys,time
from decimal import Decimal as D,localcontext
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'tests/nomacro_energy13'))
# Pure packet, serialization and independent arithmetic helpers only.
from tests.nomacro_energy13.run import packet,write_packet,parse
from tests.nomacro_energy13.oracle import observe
from tests.nomacro_science56.driver56 import source
H=lambda b:hashlib.sha256(b).hexdigest()


def contexts():
    warm=packet(2)
    warm.update(t0=[10.,10.],t1=[10.,10.],m0=[[10.,20.],[.05,.05],[0.,0.],[.01,.01]],
                m1=[[9.,21.],[.05,.05],[0.,0.],[.01,.01]])
    warm['face'][0]=[0.,1.,0.]
    frozen=packet(2)
    frozen.update(m0=[[10.,20.],[.05,.05],[0.,0.],[.01,.01]],
                  m1=[[5.,12.],[.05,.05],[5.,8.],[.01,.01]],heat=[-333580.*5,-333580.*8])
    frozen['transfer'][0][2]=[5.,8.]
    def binding(c):
        water=lambda key:[sum(c[key][i][j]for i,p in enumerate(c['phase'])if p!=4)for j in range(2)]
        return dict(ready=True,ports_known=True,phase_ready=True,partition_known=True,water_convention=1,
          t0=.125,t1=.25,generation=7,phase_t0=.125,phase_t1=.25,phase_generation=7,
          context='a'*64,phase_context='a'*64,owner='manufactured-water-producer',
          phase_owner='manufactured-explicit-phase-inventory',water0=water('m0'),water1=water('m1'),
          face=[sum(c['face'][i][j]for i,p in enumerate(c['phase'])if p!=4)for j in range(3)],
          source_in=[sum(c['source_in'][i][j]for i,p in enumerate(c['phase'])if p!=4)for j in range(2)],
          source_out=[sum(c['source_out'][i][j]for i,p in enumerate(c['phase'])if p!=4)for j in range(2)])
    rows=[('liquid-redistribution',warm,binding(warm),0),('prescribed-caloric-freezing',frozen,binding(frozen),0)]
    def add(name,mutate,status,base=frozen):
        c=copy.deepcopy(base);h=binding(c);mutate(c,h);rows.append((name,c,h,status))
    def opposite_water(c,h):h['water1'][0]+=1;h['water1'][1]-=1
    add('opposite-local-water-errors',opposite_water,5605)
    add('stale-interval',lambda c,h:h.update(phase_t1=.5),5602)
    add('wrong-context',lambda c,h:h.update(phase_context='b'*64),5602)
    add('wrong-generation',lambda c,h:h.update(phase_generation=8),5602)
    add('unknown-phase-inventory',lambda c,h:h.update(partition_known=False),5601)
    add('liquid-only-water-convention',lambda c,h:h.update(water_convention=2),5603)
    def donor(c,h):
        c['face'][0][0]=1;c['m1'][0][0]+=1;h['water1'][0]+=1;h['face'][0]+=1
        c['boundary_t'][0][0]=10;c['boundary_t_known'][0][0]=False
    add('unknown-active-donor',donor,5604,warm)
    def opposite_heat(c,h):c['heat'][0]+=1;c['heat'][1]-=1
    add('opposite-local-heat-errors',opposite_heat,5604)
    add('extra-throughflow',lambda c,h:h.update(face=[v+1 for v in h['face']]),5606)
    def gross(c,h):h['source_in'][0]+=1;h['source_out'][0]+=1
    add('extra-cancelling-gross-sources',gross,5606)
    add('unknown-hydraulic-ports',lambda c,h:h.update(ports_known=False),5601)
    def stacked(c,h):h['water0'][0]-=6e-13;h['water1'][0]+=6e-13
    add('stacked-endpoint-tolerances',stacked,5607)
    return rows,frozen


def binding_packet(path,h):
    flag=lambda v:'T'if v else'F'
    lines=[f"2 {flag(h['ready'])} {flag(h['ports_known'])} {flag(h['phase_ready'])} {flag(h['partition_known'])} {h['water_convention']}",
      f"{h['t0']} {h['t1']} {h['generation']}",f"{h['phase_t0']} {h['phase_t1']} {h['phase_generation']}",
      h['context'],h['phase_context'],h['owner'],h['phase_owner'],
      ' '.join(map(repr,h['water0'])),' '.join(map(repr,h['water1'])),
      ' '.join(map(repr,h['face'])),' '.join(map(repr,h['source_in'])),' '.join(map(repr,h['source_out']))]
    path.write_text('\n'.join(lines)+'\n')


def qualify(output,opt):
    git=lambda *a:subprocess.check_output(['git',*a],cwd=ROOT)
    assert not git('status','--porcelain');actual=git('rev-parse','HEAD').decode().strip()
    assert output.is_dir()and not list(output.iterdir())
    compiler=Path(shutil.which('gfortran'));assert H(compiler.read_bytes())in('863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e')
    driver=output/'driver56.f90';driver.write_text(source());exe=output/'binding56.exe'
    units=[ROOT/'src/process/mod_phase_energy13.f90',ROOT/'src/process/mod_soil_phase_inventory_binding56.f90',driver]
    command=list(map(str,[compiler,'-'+opt,'-std=f2008','-Wall','-Wextra','-ffree-line-length-none','-fcheck=all',*units,'-o',exe]))
    start=time.monotonic();p=subprocess.run(command,cwd=output,capture_output=True,timeout=60)
    (output/'compile.stdout').write_bytes(p.stdout);(output/'compile.stderr').write_bytes(p.stderr)
    build=dict(actual_source=actual,compiler_sha256=H(compiler.read_bytes()),optimization=opt,
      command=command,exit_code=p.returncode,source_sha256={str(x):H(x.read_bytes())for x in units},
      pure_helper_sha256={n:H((ROOT/n).read_bytes())for n in ('tests/nomacro_energy13/oracle.py','tests/nomacro_energy13/run.py','tests/nomacro_energy13/driver.py')},
      prospective_sha256=H((ROOT/'tests/nomacro_science56/PROSPECTIVE_BINDING_V1.json').read_bytes()),
      port_extension_sha256=H((ROOT/'tests/nomacro_science56/PORT_BINDING_EXTENSION_V1.json').read_bytes()),
      compiler_link_commands=1,model_executions=0)
    (output/'BUILD.json').write_text(json.dumps(build,indent=2));assert p.returncode==0,p.stderr.decode(errors='replace')
    rows,control=contexts();write_packet(output/'control.txt',control);reports=[]
    for name,c,h,expected in rows:
        case=output/name;case.mkdir();write_packet(case/'caloric.txt',c);binding_packet(case/'binding.txt',h)
        (case/'INPUT.json').write_text(json.dumps(dict(caloric=c,hydraulic=h,expected_status=expected),indent=2))
        run=subprocess.run([str(exe),str(output/'control.txt'),str(case/'caloric.txt'),str(case/'binding.txt')],cwd=case,capture_output=True,timeout=10)
        (case/'stdout').write_bytes(run.stdout);(case/'stderr').write_bytes(run.stderr);assert run.returncode==0,(name,run.stderr)
        for prefix in ('phase','binding'):assert(case/(prefix+'-before.bin')).read_bytes()==(case/(prefix+'-after.bin')).read_bytes(),name
        for prefix in ('control','control-binding'):assert(case/(prefix+'-before.txt')).read_bytes()==(case/(prefix+'-retry.txt')).read_bytes(),name
        words=(case/'binding-result.txt').read_text().splitlines();flags=words[0].split()
        assert int(flags[0])==expected and(flags[2]=='T')==(expected==0),(name,flags,expected)
        assert flags[3:]==['F','F'];parent=parse(case/'parent-result.txt')
        ref=observe(c);(case/'INDEPENDENT_CALORIC.json').write_text(json.dumps(ref,indent=2))
        with localcontext()as ctx:
            ctx.prec=100;ex=D.from_float
            mass=[[sum(ex(c[key][i][j])for i,p in enumerate(c['phase'])if p!=4)-ex(h['water'+str(k)][j])for j in range(2)]for k,key in enumerate(('m0','m1'))]
            maximum=max(abs(v)for row in mass for v in row)
            ports={key:[sum(ex(c[key][i][j])for i,p in enumerate(c['phase'])if p!=4)-ex(h[key][j])for j in range(len(h[key]))]for key in ('face','source_in','source_out')}
            hydraulic=[ex(h['water1'][j])-ex(h['water0'][j])-ex(h['face'][j])+ex(h['face'][j+1])-ex(h['source_in'][j])+ex(h['source_out'][j])for j in range(2)]
            max_port=max(abs(v)for row in ports.values()for v in row);max_hydraulic=max(map(abs,hydraulic))
            if int(flags[1])==0:
                assert abs(D(words[1])-maximum)<=D('1e-30')
                assert abs(D(words[2])-max_port)<=D('1e-30')
                assert abs(D(words[3])-max_hydraulic)<=D('1e-30')
            if expected==0:
                assert max(maximum,max_port,max_hydraulic)<=D('1e-12')
                assert parent['admissible']and not parent['phase_equilibrium']and not parent['whole_swap']
                for key,values in ref.items():
                    tolerances=[D('6.25e-14'),D('6.25e-14'),D('6.25e-7')]if key=='columns'else[D('6.25e-14')if key in ('mass_residual','phase_column')else D('6.25e-7')]*len(values)
                    assert len(parent[key])==len(values)
                    assert all(abs(ex(v)-D(r))<=tol for v,r,tol in zip(parent[key],values,tolerances)),(name,key)
                assert max(abs(D(v))for v in ref['mass_residual'])<=D('1e-12')
                assert max(abs(D(v))for v in ref['energy_residual'])<=D('1e-5')
            else:assert not parent['admissible']and not parent['evaluated']
            if name=='opposite-local-water-errors':assert sum(mass[1])==sum(mass[0])and maximum>D('1e-12')
            if name=='stacked-endpoint-tolerances':assert maximum<=D('1e-12')and max_port==0 and max_hydraulic>D('1e-12')
            if name in ('extra-throughflow','extra-cancelling-gross-sources'):assert max_hydraulic==0 and max_port==1
            if name=='opposite-local-heat-errors':assert D(ref['columns'][2])==0 and max(abs(D(v))for v in ref['energy_residual'])==1
        reports.append(dict(name=name,status=expected,parent_status=int(flags[1]),admissible=expected==0,maximum_independent_water_binding_residual_kg_m2=str(maximum),maximum_independent_port_residual_kg_m2=str(max_port),maximum_independent_hydraulic_residual_kg_m2=str(max_hydraulic),input_bytes_unchanged=True,clean_same_process_retry_exact=True))
    result=dict(status='LOCAL_CALORIC_HYDRAULIC_WATER_AND_PORT_BINDING_PASS',actual_source=actual,
      executable_sha256=H(exe.read_bytes()),contexts=reports,optimization=opt,
      reused_unmodified_caloric_kernel=True,independent_100_digit_caloric_and_binding_read=True,
      component_processes=len(rows),binding_calls_per_process=3,compiler_link_commands=1,
      original_model_periods=0,model_executions=0,soil_freezing_curve_qualified=False,
      actual_soil_phase_state_producer_qualified=False,whole_SWAP_energy_qualified=False,
      historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,
      excluded_pair_actual_selections=0,wall_seconds=time.monotonic()-start)
    (output/'RESULT.json').write_text(json.dumps(result,indent=2));print(json.dumps({k:v for k,v in result.items()if k!='contexts'}))
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True)
    a=p.parse_args();qualify(a.output,a.opt)
