"""Local-first production phase ledger qualification; no legacy model periods."""
import argparse,copy,hashlib,json,os,shutil,subprocess,time
from decimal import Decimal as D, localcontext
from pathlib import Path
from driver import FIELDS,source
from oracle import observe

ROOT=Path(__file__).resolve().parents[2]
def sha(b):return hashlib.sha256(b).hexdigest()
def packet(n=1,phases=(1,2,3,4)):
    p=len(phases)
    def a(value,shape):return [a(value,shape[1:]) for _ in range(shape[0])] if shape else value
    c=dict(phase=list(phases),cp=[{1:4180.,2:1819.,3:2100.,4:1010.}[x] for x in phases],
      href=[{1:0.,2:2501000.,3:-333580.,4:0.}[x] for x in phases],tref=0.,tmin=-50.,tmax=50.,
      properties_available=True,conduction_role=1,solid_role=1,
      phase_owner='LABELLED_CALORIC_CONTROL_NOT_HISTORICAL_PHASE_MODEL',conduction_owner='EXPLICIT_CONTROL_PURE_CONDUCTION',
      t0=[0.]*n,t1=[0.]*n,solid=[10000.]*n)
    shapes=dict(m0=(p,n),m1=(p,n),face=(p,n+1),source_in=(p,n),source_out=(p,n),source_t=(p,n),
      boundary_t=(p,2),transfer=(p,p,n),conduction=(n+1,),heat=(n,),inventory_known=(p,2),
      source_t_known=(p,n),boundary_t_known=(p,2),solid_known=(n,),conduction_known=(n+1,),heat_known=(n,),transfer_known=(n,))
    for k,s in shapes.items():c[k]=a(True if k.endswith('_known') else 0.,s)
    for i,phase in enumerate(phases):c['m0'][i]=[{1:10.,2:.05,3:1.,4:.01}[phase]]*n
    c['m1']=copy.deepcopy(c['m0']);return c

def scenarios():
    cases={}
    for name,i,k,amount in [('evaporation',0,1,.003),('condensation',1,0,.003),
      ('melting',2,0,.03),('freezing',0,2,.03),('sublimation',2,1,.003),('deposition',1,2,.003)]:
        for temp in (-20.,0.,20.):
            c=packet();c['t0']=[temp];c['transfer'][i][k][0]=amount
            c['m1'][i][0]-=amount;c['m1'][k][0]+=amount
            # Analytic closed calorimeter, independently solving a scalar
            # inventory identity. Freeze/melt controls do not assert equilibrium.
            with localcontext() as ctx:
                ctx.prec=100;ex=D.from_float
                energy=ex(c['solid'][0])*ex(temp)+sum(ex(c['m0'][q][0])*(ex(c['href'][q])+ex(c['cp'][q])*ex(temp)) for q in range(4))
                capacity=ex(c['solid'][0])+sum(ex(c['m1'][q][0])*ex(c['cp'][q]) for q in range(4))
                c['t1']=[float((energy-sum(ex(c['m1'][q][0])*ex(c['href'][q]) for q in range(4)))/capacity)]
            cases[f'adiabatic-{name}-{temp}']=c
    for name,i,k in [('melt',2,0),('freeze',0,2),('sublime',2,1),('condense',1,0)]:
        c=packet();amount=.01;c['transfer'][i][k][0]=amount
        c['m1'][i][0]-=amount;c['m1'][k][0]+=amount
        c['heat'][0]=amount*(c['href'][k]-c['href'][i]);cases['isothermal-'+name]=c
    c=packet(3);c['t0']=c['t1']=[12.]*3
    c['face']=[[.03,.02,.04,.01],[-.001,-.003,.002,-.001],[-.01,.01,0.,-.01],[-.0001,.0002,-.0002,.0001]]
    c['boundary_t']=[[12.,12.]]*4
    c['source_t']=[[12.]*3 for _ in range(4)]
    for i in range(4):
        for j in range(3):c['m1'][i][j]=c['m0'][i][j]+c['face'][i][j]-c['face'][i][j+1]
    c['conduction']=[123.]*4;cases['isothermal-all-phase-counterflow']=c
    c=packet(phases=(1,4));c['conduction_role']=2
    c['t0']=[10.];c['source_in'][0][0]=.2;c['source_out'][0][0]=.1;c['source_t'][0][0]=25.
    c['m1'][0][0]=10.1
    with localcontext() as ctx:
        ctx.prec=100;ex=D.from_float
        c0=ex(c['solid'][0])+sum(ex(c['m0'][q][0])*ex(c['cp'][q]) for q in range(2))
        c1=ex(c['solid'][0])+sum(ex(c['m1'][q][0])*ex(c['cp'][q]) for q in range(2))
        c['t1']=[float((c0*D(10)+ex(.2)*D(4180)*D(25))/(c1+ex(.1)*D(4180)))]
    cases['legacy-liquid-gas-source-mixing']=c
    # Gauge offset is shared across all water phases; energy balance must close
    # through actual conserved water mass, not through a zero-href assumption.
    for name in ('adiabatic-evaporation-20.0','isothermal-all-phase-counterflow'):
        c=copy.deepcopy(cases[name]);c['href']=[h+(1.e6 if p!=4 else 0) for h,p in zip(c['href'],c['phase'])]
        cases['water-gauge-'+name]=c
    c=packet(3);c['t0']=[-10.,5.,20.];c['t1']=c['t0'][:];c['conduction']=[17.]*4
    cases['nonuniform-static-conduction']=c
    return cases

def flatten_f(a,rank):
    if rank==1:return a
    if rank==2:return [a[i][j] for j in range(len(a[0])) for i in range(len(a))]
    return [a[i][j][k] for k in range(len(a[0][0])) for j in range(len(a[0])) for i in range(len(a))]

def write_packet(path,c):
    def fmt(x):return ('T' if x else 'F') if isinstance(x,bool) else repr(x)
    lines=[f"{len(c['phase'])} {len(c['t0'])}",' '.join(fmt(c[k]) for k in ('tref','tmin','tmax','properties_available','conduction_role','solid_role')),c['phase_owner'],c['conduction_owner']]
    for k,kind in FIELDS.items():lines.append(' '.join(map(fmt,flatten_f(c[k],int(kind[1])))))
    path.write_text('\n'.join(lines)+'\n')

def parse(path):
    lines=path.read_text().splitlines();words=lines[0].split()
    result=dict(status=int(words[0]),evaluated=words[1]=='T',admissible=words[2]=='T',phase_equilibrium=words[3]=='T',whole_swap=words[4]=='T')
    keys=['columns','mass_residual','phase_column','u0','u1','phase_energy_face','net_energy','energy_residual']
    for k,line in zip(keys,lines[1:]):result[k]=[float(x) for x in line.split()]
    return result

def qualify(output,opt):
    start=time.monotonic();output.mkdir(parents=True,exist_ok=True)
    generated=source();(output/'driver.f90').write_text(generated)
    compiler=os.environ.get('FC','gfortran');exe=output/('driver.exe' if os.name=='nt' else 'driver')
    production=ROOT/'src/process/mod_phase_energy13.f90'
    command=[compiler,'-'+opt,'-std=f2008','-Wall','-Wextra','-fcheck=all','-ffree-line-length-none',str(production),str(output/'driver.f90'),'-o',str(exe)]
    compile_result=subprocess.run(command,cwd=output,capture_output=True,text=True)
    (output/'compile.log').write_text(compile_result.stdout+compile_result.stderr)
    assert compile_result.returncode==0,compile_result.stderr
    identity=dict(source_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
      production_sha256=sha(production.read_bytes()),driver_sha256=sha(generated.encode()),command=command,
      executable_sha256=sha(exe.read_bytes()),compiler_sha256=sha(Path(shutil.which(compiler)).read_bytes()),
      compiler_version=subprocess.check_output([compiler,'--version'],text=True).splitlines()[0],
      compile_link_closure=['mod_phase_energy13.f90','generated driver.f90'])
    (output/'BUILD.json').write_text(json.dumps(identity,indent=2)+'\n')
    cases=scenarios();control=output/'control.txt';write_packet(control,cases['isothermal-melt'])
    successes={};failures={}
    def execute(name,c,status=0,attack='',physical=True):
        d=output/name;d.mkdir();write_packet(d/'request.txt',c);(d/'request.json').write_text(json.dumps(c,indent=2)+'\n')
        run=subprocess.run([str(exe),str(control),str(d/'request.txt'),attack],cwd=d,capture_output=True,text=True)
        (d/'stdout.txt').write_text(run.stdout);(d/'stderr.txt').write_text(run.stderr)
        assert run.returncode==0,(name,run.stderr)
        assert (d/'request-before.bin').read_bytes()==(d/'request-after.bin').read_bytes(),name
        assert (d/'control-before.txt').read_bytes()==(d/'control-retry.txt').read_bytes(),name
        q=parse(d/'result.txt');assert q['status']==status,(name,q,status)
        assert not q['phase_equilibrium'] and not q['whole_swap']
        assert q['admissible']==(status==0)
        if physical:
            ref=observe(c);(d/'REFERENCE.json').write_text(json.dumps(ref,indent=2)+'\n')
            assert q['evaluated']
            for k,values in ref.items():
                limit=D('6.25e-14') if k in ('mass_residual','phase_column') else D('6.25e-7')
                if k=='columns':limits=[D('6.25e-14'),D('6.25e-14'),D('6.25e-7')]
                else:limits=[limit]*len(values)
                assert len(q[k])==len(values)
                assert all(abs(D.from_float(v)-D(x))<=tol for v,x,tol in zip(q[k],values,limits)),(name,k)
            mass=max(abs(D(x)) for k in ('mass_residual','phase_column') for x in ref[k])
            energy=max(abs(D(x)) for x in ref['energy_residual']+[ref['columns'][2]])
            expected=4 if mass>D.from_float(1.e-12) or max(abs(D(x)) for x in ref['columns'][:2])>D.from_float(1.e-12) else (5 if energy>D.from_float(1.e-5) else 0)
            assert expected==status,(name,expected,status)
            q['independent_max_mass_residual']=str(mass);q['independent_max_energy_residual']=str(energy)
        else:assert not q['evaluated']
        return q
    for name,c in cases.items():successes[name]=execute(name,c)
    base=cases['isothermal-all-phase-counterflow']
    def refuse(name,change,status=1,attack='',physical=False):
        c=copy.deepcopy(base);change(c);failures[name]=execute('refuse-'+name,c,status,attack,physical)
    refuse('missing-inventory',lambda c:c['inventory_known'][3].__setitem__(1,False))
    refuse('missing-donor',lambda c:c['boundary_t_known'][0].__setitem__(0,False))
    def missing_source(c):
        c['source_in'][0][1]=.001;c['source_t_known'][0][1]=False
    refuse('missing-source-donor',missing_source)
    refuse('missing-heat',lambda c:c['heat_known'].__setitem__(2,False))
    refuse('missing-conduction',lambda c:c['conduction_known'].__setitem__(3,False))
    refuse('missing-solid',lambda c:c['solid_known'].__setitem__(2,False))
    refuse('missing-transfer',lambda c:c['transfer_known'].__setitem__(2,False))
    refuse('unknown-phase',lambda c:c['phase'].__setitem__(3,5))
    refuse('duplicate-phase',lambda c:c['phase'].__setitem__(3,3))
    refuse('uninitialized',lambda c:c.__setitem__('properties_available',False))
    refuse('wrong-latent-sign',lambda c:c['href'].__setitem__(1,-1.e6))
    refuse('zero-cp',lambda c:c['cp'].__setitem__(3,0.))
    refuse('water-to-air',lambda c:c['transfer'][0][3].__setitem__(2,.001))
    refuse('diagonal-transfer',lambda c:c['transfer'][1][1].__setitem__(0,.001))
    refuse('negative-mass',lambda c:c['m1'][2].__setitem__(2,-1.))
    refuse('temperature-domain',lambda c:c['t1'].__setitem__(2,60.))
    refuse('apparent-latent-overlap',lambda c:c.__setitem__('conduction_role',2),2)
    refuse('unknown-conduction-role',lambda c:c.__setitem__('conduction_role',0),2)
    refuse('unknown-solid-role',lambda c:c.__setitem__('solid_role',0),2)
    refuse('missing-phase-owner',lambda c:c.__setitem__('phase_owner',''),2)
    for attack in ('missing-face','short-m1','missing-availability','nan-last'):
        refuse(attack,lambda c:None,attack=attack)
    refuse('late-phase-imbalance',lambda c:c['m1'][0].__setitem__(2,c['m1'][0][2]+.01),4,physical=True)
    refuse('late-energy-imbalance',lambda c:c['heat'].__setitem__(2,.01),5,physical=True)
    def local_cancel(c):c['heat'].__setitem__(0,.01);c['heat'].__setitem__(2,-.01)
    refuse('local-energy-cancels-in-column',local_cancel,5,physical=True)
    def unreported_phase(c):
        c['m1'][0][2]-=.001;c['m1'][1][2]+=.001
    refuse('unreported-transfer-water-column-closes',unreported_phase,4,physical=True)
    refuse('unrepresentable-inventory',lambda c:c['solid'].__setitem__(2,1.e30),3)
    result=dict(status='LOCAL_COMPONENT_PASS',scope='Explicit caloric trajectory mass and energy residual evaluator; no phase equilibrium or legacy phase enabling',
      build=identity,successes=successes,refusals=failures,all_request_bytes_unchanged=True,same_process_control_retry_exact=True,
      whole_SWAP_inner_rollback_qualified=False,whole_swap_energy_qualified=False,scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,
      excluded_tillage_bottom9_model_and_negative_selections=0,wall_seconds=time.monotonic()-start)
    (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(status=result['status'],positive=len(successes),negative=len(failures),seconds=result['wall_seconds'])))
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True)
    args=p.parse_args();qualify(args.output.resolve(),args.opt)
