"""Three new compile/link calls; actual retained G16 E08/E33 products stay exact."""
import argparse,hashlib,json,os,pathlib,shutil,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy52.source import check,git
H=lambda b:hashlib.sha256(b).hexdigest()
UNITS={'0.o':'src/process/mod_linear_mixture_sensible_storage.f90','1.o':'src/solver/mod_reference_linear_solver.f90','2.o':'src/process/mod_soil_energy08.f90','3.o':'app/soil_energy08/packet.f90','mod_phase_energy13.o':'src/process/mod_phase_energy13.f90','pure_water31.o':'src/process/mod_pure_water_phase31.f90','open_water33.o':'src/process/mod_open_water_phase33.f90','atmosphere39.o':'src/process/mod_atmosphere_phase_soil39.f90','observer.o':'tests/nomacro_energy43/observer.f90'}
MODS=['mod_linear_mixture_sensible_storage.mod','mod_reference_linear_solver.mod','mod_soil_energy08.mod','mod_soil_energy08_packet.mod','mod_phase_energy13.mod','mod_pure_water_phase31.mod','mod_open_water_phase33.mod','mod_atmosphere_phase_soil39.mod','mod_open_phase43_observer.mod']
def build(previous,output,component=None,optimization="O0"):
    scope=check();original=(previous/'BUILD.json').read_bytes();prior=json.loads(original)
    compiler=pathlib.Path(shutil.which('gfortran') or 'C:/msys64/ucrt64/bin/gfortran.exe');pin=H(compiler.read_bytes())
    assert prior['compiler_sha256']==pin and prior['optimization']=='O0'
    for source in UNITS.values():
        assert git('cat-file','blob','HEAD:'+source)==git('cat-file','blob',prior['actual_source']+':'+source)
    flags=['-'+optimization,'-std=f2008','-ffree-line-length-none','-fno-fast-math','-ffp-contract=off','-J'+str(output),'-I'+str(output),'-g','-fcheck=all','-ffpe-trap=invalid,zero,overflow']
    normal=lambda a:[s for s in a if not s.startswith(('-J','-I'))]
    assert normal([('-O0'if x in ['-O0','-O2']else x)for x in flags])==normal(prior['flags'])
    output.mkdir(exist_ok=False);mods={};objects={}
    for name in MODS:
        body=(previous/name).read_bytes();assert H(body)==prior['retained_interfaces'][name];(output/name).write_bytes(body);mods[name]=H(body)
    for name,source in UNITS.items():
        body=(previous/name).read_bytes();assert H(body)==prior['objects'][name];(output/name).write_bytes(body);objects[name]=dict(source=source,sha256=H(body),actual_retained_build_source=prior['actual_source'])
    (output/'RETAINED_BUILD.json').write_bytes(original)
    sources=['src/process/mod_terminal_explicit_soil52.f90','tests/nomacro_energy52/driver.f90']
    meta=dict(status='BEFORE_E52_COMPONENT_COMPILE',actual_source=scope['actual_source'],scope=scope,compiler_sha256=pin,optimization=optimization,retained_numeric_optimization='O0',whole_numeric_O2_qualified=False,flags=flags,sources={p:H((ROOT/p).read_bytes())for p in sources},retained_products=objects,retained_interfaces=mods,original_retained_BUILD_sha256=H(original),accepted_retained_data='7d15093707601d83708bb5d9d6fbcb7973863e58',original_numerical_bodies_recompiled=False,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
    (output/'BEFORE_COMPILE.json').write_text(json.dumps(meta,indent=2)+chr(10));calls=[]
    def command(args,label):
        q=subprocess.run(list(map(str,args)),cwd=output,env={**os.environ,'PATH':str(compiler.parent)+os.pathsep+os.environ.get('PATH','')},capture_output=True,timeout=60)
        (output/(label+'.stdout')).write_bytes(q.stdout);(output/(label+'.stderr')).write_bytes(q.stderr)
        calls.append(dict(argv=list(map(str,args)),returncode=q.returncode,stdout_sha256=H(q.stdout),stderr_sha256=H(q.stderr)))
        meta.update(status='E52_COMPONENT_COMPILE_IN_PROGRESS'if q.returncode==0 else'E52_COMPONENT_BUILD_REFUSAL_UNQUALIFIED',invocations=calls,compiler_executions=len(calls));(output/'BUILD.json').write_text(json.dumps(meta,indent=2)+chr(10));assert q.returncode==0,q.stderr.decode(errors='replace')
    if component is None:
        command([compiler,*flags,'-c',ROOT/sources[0],'-o',output/'terminal52.o'],'component')
    else:
        old=json.loads((component/'BUILD.json').read_bytes())
        assert old['compiler_sha256']==pin and normal(old['flags'])==normal(flags)
        assert git('cat-file','blob','HEAD:'+sources[0])==git('cat-file','blob',old['actual_source']+':'+sources[0])
        for name,key in [('terminal52.o','objects'),('mod_terminal_explicit_soil52.mod','produced_interfaces')]:
            body=(component/name).read_bytes();assert H(body)==old[key][name];(output/name).write_bytes(body)
        meta['reused_new_component']=dict(actual_build_source=old['actual_source'],original_BUILD_sha256=H((component/'BUILD.json').read_bytes()),object_sha256=H((output/'terminal52.o').read_bytes()))
    command([compiler,*flags,'-c',ROOT/sources[1],'-o',output/'driver52.o'],'driver')
    names=[*UNITS,'terminal52.o','driver52.o'];exe=output/('terminal52.exe'if sys.platform=='win32'else'terminal52')
    command([compiler,*flags,*[output/n for n in names],'-o',exe],'link')
    assert git('rev-parse','HEAD').decode().strip()==meta['actual_source']
    meta.update(status='E52_COMPONENT_LINKED_NOT_QUALIFIED',objects={n:H((output/n).read_bytes())for n in names},produced_interfaces={'mod_terminal_explicit_soil52.mod':H((output/'mod_terminal_explicit_soil52.mod').read_bytes())},executable_sha256=H(exe.read_bytes()))
    (output/'BUILD.json').write_text(json.dumps(meta,indent=2)+chr(10));print(meta['status']);return meta
def run(bundle,output):
    scope=check();meta=json.loads((bundle/'BUILD.json').read_bytes());assert meta['actual_source']==scope['actual_source'];exe=bundle/('terminal52.exe'if sys.platform=='win32'else'terminal52')
    assert H(exe.read_bytes())==meta['executable_sha256']
    for path,sha in meta['objects'].items():assert H((bundle/path).read_bytes())==sha
    raw=(ROOT/'tests/nomacro_energy52/CASES_PROSPECTIVE_V1.json').read_bytes();cases=json.loads(raw)['cases'];request=(str(len(cases))+chr(10)+chr(10).join(str(c['mode'])for c in cases)+chr(10)).encode()
    output.mkdir(exist_ok=False);(output/'SCENARIOS.json').write_bytes(raw);(output/'REQUEST.txt').write_bytes(request)
    q=subprocess.run([exe],cwd=output,input=request,capture_output=True,timeout=60,env={**os.environ,'PATH':'C:/msys64/ucrt64/bin'+os.pathsep+os.environ.get('PATH','')})
    (output/'STDOUT.txt').write_bytes(q.stdout);(output/'STDERR.txt').write_bytes(q.stderr)
    result=dict(status='E52_NEW_COMPONENT_EXECUTED_INDEPENDENT_QUALIFICATION_PENDING'if q.returncode==0 else'E52_ACTUAL_COMPONENT_EXECUTION_FAILURE_UNQUALIFIED',actual_build_source=meta['actual_source'],actual_execution_source=scope['actual_source'],compiler_sha256=meta['compiler_sha256'],returncode=q.returncode,executable_sha256=H(exe.read_bytes()),scenario_sha256=H(raw),request_sha256=H(request),cases=len(cases),actual_reported_cases=sum(s.startswith(b'CASE52 ')for s in q.stdout.splitlines()),new_scalar_probe_processes=1,old_original_periods_executed=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
    (output/'EXECUTION.json').write_text(json.dumps(result,indent=2)+chr(10));print(result);assert q.returncode==0,q.stderr.decode(errors='replace');return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['build','run']);p.add_argument('--optimization',choices=['O0','O2'],default='O0');p.add_argument('--previous',type=pathlib.Path);p.add_argument('--component',type=pathlib.Path);p.add_argument('--bundle',type=pathlib.Path);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args()
    if a.action=='build':build(a.previous.resolve(),a.output.resolve(),a.component.resolve()if a.component else None,a.optimization)
    else:run(a.bundle.resolve(),a.output.resolve())
