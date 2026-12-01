"""Original public root distribution vs independent mass/volume units oracle."""
from decimal import Decimal as D, localcontext
from pathlib import Path
import hashlib, json, os, subprocess, sys, time
from retained_spatial_diagnosis import grid_and_tokens

R=Path(__file__).resolve().parents[2]
W=Path('C:/Users/Veldh012/SWAP5-work/01a1e8b4-228b-75f1-8ac4-b07ca1e15713-a9ded600')
E=W/'evidence/audit-response-spatial01/block-E-v2'
B=W/'evidence/audit-response-spatial01/block-B-v2'
P=Path('C:/Users/Veldh012/swap5-coverage-evidence/J_windows_provider')
S=Path('C:/Users/Veldh012/OneDrive - Wageningen University & Research/Documents/ChatGPT/SWAP5-finaliseren')
TASK='01a1e8b4-228b-75f1-8ac4-b07ca1e15713'
SHA=lambda b:hashlib.sha256(b).hexdigest()
DRIVER='''program root_units
use MOD_grid,only:numnod,dz,z,zbotcp,ztopcp
use plant_interface,only:swrd,swrdc,sw_oxygen,sw_drought,fl_start_cropemergence,rd,noddrz,wrt,unit_crp,crpfilnam
use MOD_swap_base,only:unit_err
use MOD_cropdevelopment,only:read_rootdistribution,initialize_rootextension,initialize_rootdistribution,rdm,rdi,srl,wroot_node,wroot_node_top
implicit none
integer::i,g,ngrid
unit_crp=500;unit_err=900;crpfilnam='grass.crp'
open(unit_err,file='component-errors.log',status='new',action='write')
call read_rootdistribution()
read(*,*)ngrid
do g=1,ngrid
  read(*,*)numnod
  read(*,*)dz(1:numnod)
  zbotcp(1)=-dz(1)
  do i=2,numnod
    zbotcp(i)=zbotcp(i-1)-dz(i)
  end do
  ztopcp(1:numnod)=zbotcp(1:numnod)+dz(1:numnod)
  z(1:numnod)=(ztopcp(1:numnod)+zbotcp(1:numnod))*.5d0
  swrd=2;swrdc=0;sw_oxygen=2;sw_drought=1
  fl_start_cropemergence=.true.;rdm=30d0;rdi=20d0;wrt=175d0;srl=383571d0
  call initialize_rootextension()
  call initialize_rootdistribution()
  write(*,'(a,1x,i0,1x,i0,*(1x,es25.17e3))')'E_TOTAL',g,noddrz,rd,wrt,sum(wroot_node(1:noddrz))
  do i=1,noddrz
    write(*,'(a,1x,i0,1x,i0,*(1x,es25.17e3))')'E_NODE',g,i,dz(i),wroot_node(i),wroot_node_top(i)
  end do
end do
close(unit_err)
end program
'''

def main():
    os.environ.update(PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1',OMP_NUM_THREADS='1')
    os.environ['PATH']='C:/msys64/ucrt64/bin;'+os.environ['PATH']
    assert not E.exists();E.mkdir(parents=True)
    head=subprocess.check_output(['git','-c','gc.auto=0','-c','maintenance.auto=false','rev-parse','HEAD'],cwd=R).decode().strip()
    result=dict(source=head,protocol_commit='6476fafbe4',scope='FROZEN_COMPONENT_UNITS_ORACLE_NOT_INTEGRATED_QUALIFICATION',events=[],profiles={},status='RUNNING',advancing_model_executions=0)
    def save():(E/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n')
    def call(label,cmd,cwd,timeout,stdin=None):
        event=dict(label=label,command=list(map(str,cmd)),cwd=str(cwd));result['events'].append(event);save();start=time.perf_counter()
        p=subprocess.run(event['command'],cwd=cwd,input=stdin,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout)
        (E/(label+'.stdout')).write_bytes(p.stdout);(E/(label+'.stderr')).write_bytes(p.stderr)
        event.update(returncode=p.returncode,seconds=time.perf_counter()-start,stdout_sha256=SHA(p.stdout),stderr_sha256=SHA(p.stderr));save()
        assert p.returncode==0,(label,p.stderr[-1500:]);return p.stdout
    try:
        lines=['3'];geometry=[]
        for f in [1,2,4]:
            raw=(B/f'grass-g{f}-input/swap.swp').read_bytes();_,cells,_,_,_=grid_and_tokens(raw)
            lines += [str(len(cells)),' '.join(str(float(b-a)) for a,b,soil in cells)]
            geometry.append(dict(factor=f,input_sha256=SHA(raw),nodes=len(cells)))
        data=('\n'.join(lines)+'\n').encode();(E/'actual-grass-geometries.txt').write_bytes(data)
        crp=(B/'grass-g1-input/grass.crp').read_bytes();(E/'grass.crp').write_bytes(crp)
        (E/'root_units.f90').write_text(DRIVER)
        original=(P/'build/swap-selected/MOD_cropdevelopment.f90').read_bytes()
        old1=b'wroot_node(1) / dz(1) - wroot_node_top(2) / dz(2)'
        new1=b'wroot_node(1) / dz(1) - wroot_node_top(2)'
        old2=b'wroot_node_top(1:noddrz) * 1.0d-4 / (1.0d-2 * dz(1:noddrz))'
        new2=b'wroot_node_top(1:noddrz) * 1.0d-4 / 1.0d-2'
        assert original.count(old1)==original.count(old2)==1
        corrected=original.replace(old1,new1).replace(old2,new2)
        assert corrected.replace(new2,old2).replace(new1,old1)==original
        (E/'original-selected-MOD_cropdevelopment.f90').write_bytes(original)
        (E/'corrected-reference-MOD_cropdevelopment.f90').write_bytes(corrected)
        obj=P/'build/swap-obj';tt=P/'build/ttutil-obj/libttutil.a'
        objects=[p for p in sorted(obj.glob('*.o')) if p.name.lower() not in ['swap_main.o','mod_cropdevelopment.o']]
        result.update(geometry=geometry,driver_sha256=SHA(DRIVER.encode()),actual_crp_sha256=SHA(crp),actual_geometry_input_sha256=SHA(data),
            original_module_sha256=SHA(original),corrected_research_reference_module_sha256=SHA(corrected),
            unchanged_objects={p.name:SHA(p.read_bytes()) for p in objects},ttutil_sha256=SHA(tt.read_bytes()),
            compiler_sha256=SHA(Path('C:/msys64/ucrt64/bin/gfortran.exe').read_bytes()),changes=[dict(old=old1.decode(),new=new1.decode()),dict(old=old2.decode(),new=new2.decode())]);save()
        for mode in ['original','corrected-reference']:
            for opt in ['O0','O2']:
                label=mode+'-'+opt
                allocation=subprocess.check_output([sys.executable,'-B',S/'tools/storage/cleanup.py','allocate','--task',TASK,'--kind','build','--name','spatialE-'+label+'-v2','--variant',opt,'--source-ref',head,'--recipe','Frozen original public root distribution with independent mass-volume oracle; exact source and commands at protected block-E-v2'],cwd=S)
                (E/(label+'-allocation.json')).write_bytes(allocation);build=Path(json.loads(allocation)['path'])
                (build/'grass.crp').write_bytes(crp)
                flags=['gfortran','-'+opt,'-ffree-line-length-none','-fcheck=all','-ffp-contract=off','-march=x86-64','-mtune=generic','-I'+str(build),'-I'+str(obj),'-I'+str(P/'build/ttutil-obj')]
                source=E/('original-selected-MOD_cropdevelopment.f90' if mode=='original' else 'corrected-reference-MOD_cropdevelopment.f90')
                call(label+'-module',flags+['-c',source,'-o',build/'crop.o'],build,120)
                call(label+'-driver',flags+['-c',E/'root_units.f90','-o',build/'driver.o'],build,120)
                exe=build/'root_units.exe';call(label+'-link',['gfortran','-o',exe,build/'driver.o',build/'crop.o',*objects,tt],build,120)
                output=call(label+'-component',[exe],build,30,data)
                node_records={};totals={}
                for line in output.decode('cp1252').splitlines():
                    if line.startswith('E_NODE '):
                        _,g,node,dz,mass,rho=line.split();node_records.setdefault(int(g),[]).append((int(node),D(dz),D(mass),D(rho)))
                    elif line.startswith('E_TOTAL '):
                        _,g,n,rd,wrt,total=line.split();totals[int(g)]=dict(nodes=int(n),RD=rd,WRT=wrt,total=total)
                assert len(node_records)==len(totals)==3
                profiles=[];all_details=[]
                with localcontext() as ctx:
                    ctx.prec=80
                    for g,nodes in node_records.items():
                        assert len(nodes)==totals[g]['nodes'] and abs(D(totals[g]['total'])-D(175))<=D('1e-10')
                        assert D(totals[g]['RD'])==20
                        densities=[mass/dz for node,dz,mass,rho in nodes]
                        oracle=[max(D(0),D('1.5')*densities[0]-D('.5')*densities[1])]+[(densities[i-1]+densities[i])/2 for i in range(1,len(nodes))]
                        errors=[];ratios=[];fail=[]
                        for (node,dz,mass,observed),expected in zip(nodes,oracle):
                            expected*=D('.01');error=abs(observed-expected);passed=error<=D('1e-10')*max(D(1),abs(expected))
                            errors.append(error);ratios.append(observed/expected if expected else None)
                            if not passed:fail.append(node)
                            all_details.append(dict(grid_factor=geometry[g-1]['factor'],node=node,dz_cm=str(dz),mass_kg_ha=str(mass),
                                observed_kg_m3=str(observed),independent_units_oracle_kg_m3=str(expected),absolute_error=str(error),units_oracle_pass=passed))
                        profiles.append(dict(grid_factor=geometry[g-1]['factor'],nodes=len(nodes),failed_units_oracle_nodes=fail,
                            surface_observed_over_oracle=str(ratios[0]),interior_min_ratio=str(min(v for v in ratios[1:] if v is not None)),
                            interior_max_ratio=str(max(v for v in ratios[1:] if v is not None)),max_absolute_density_error_kg_m3=str(max(errors)),
                            role='LITERAL_ORIGINAL_OBSERVATION' if mode=='original' else 'CORRECTED_PHYSICAL_UNITS_REFERENCE_NOT_PRODUCTION'))
                (E/(label+'-units-oracle-details.json')).write_text(json.dumps(all_details,indent=2)+'\n')
                result['profiles'][label]=profiles;save()
                if mode=='corrected-reference':assert all(not p['failed_units_oracle_nodes'] for p in profiles)
                else:assert all(p['failed_units_oracle_nodes'] for p in profiles if p['grid_factor'] in [2,4])
        result['original_O0_O2_components_identical']=(E/'original-O0-component.stdout').read_bytes()==(E/'original-O2-component.stdout').read_bytes()
        result['corrected_O0_O2_components_identical']=(E/'corrected-reference-O0-component.stdout').read_bytes()==(E/'corrected-reference-O2-component.stdout').read_bytes()
        assert result['original_O0_O2_components_identical'] and result['corrected_O0_O2_components_identical']
        result['status']='LOCALIZED_ORIGINAL_ROOT_DENSITY_UNITS_DEFECT_COMPONENT_CONFIRMED_CORRECTED_REFERENCE_PASSES_ONLY_COMPONENT'
    except Exception as exc:result.update(status='FAILED_EXPERIMENT_NOT_PROMOTED',error=repr(exc));raise
    finally:save()
    print(result['status'])
    print(json.dumps({k:[{key:v for key,v in p.items() if key not in ['failed_units_oracle_nodes']}|{'failed_node_count':len(p['failed_units_oracle_nodes'])} for p in ps] for k,ps in result['profiles'].items()},indent=2))

if __name__=='__main__':main()
