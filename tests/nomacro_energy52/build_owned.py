"""Compile only the new E52 component/physical owner/codec and manufactured caller."""
import argparse,hashlib,json,os,pathlib,shutil,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy52.source import check,git
from tests.nomacro_energy52.build_run import UNITS,MODS
H=lambda b:hashlib.sha256(b).hexdigest()
def build(previous,terminal,output,opt='O0',precompiled=None):
    scope=check();original=(previous/'BUILD.json').read_bytes();prior=json.loads(original)
    compiler=pathlib.Path(shutil.which('gfortran')or'C:/msys64/ucrt64/bin/gfortran.exe');pin=H(compiler.read_bytes())
    assert prior['compiler_sha256']==pin and prior['optimization']=='O0'
    units={**UNITS,'words48.o':'app/soil_energy48/words.f90','partial51.o':'src/process/mod_partial_phase_soil51.f90'}
    for path in units.values():assert git('cat-file','blob','HEAD:'+path)==git('cat-file','blob',prior['actual_source']+':'+path)
    flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-fno-fast-math','-ffp-contract=off','-J'+str(output),'-I'+str(output),'-g','-fcheck=all','-ffpe-trap=invalid,zero,overflow']
    normal=lambda a:[s for s in a if not s.startswith(('-J','-I'))]
    assert normal([('-O0'if f=='-O2'else f)for f in flags])==normal(prior['flags']);output.mkdir(exist_ok=False)
    mods={};products={}
    for name in [*MODS,'mod_owner_words48.mod','mod_partial_phase_soil51.mod']:
        b=(previous/name).read_bytes();assert H(b)=={**prior['retained_interfaces'],**prior['produced_interfaces']}[name];(output/name).write_bytes(b);mods[name]=H(b)
    for name,path in units.items():
        b=(previous/name).read_bytes();assert H(b)==prior['objects'][name];(output/name).write_bytes(b);products[name]=dict(source=path,sha256=H(b),actual_original_build_source=prior['actual_source'])
    (output/'RETAINED_BUILD.json').write_bytes(original)
    tm=json.loads((terminal/'BUILD.json').read_bytes());assert tm['compiler_sha256']==pin and tm['optimization']==opt
    assert git('cat-file','blob','HEAD:src/process/mod_terminal_explicit_soil52.f90')==git('cat-file','blob',tm['actual_source']+':src/process/mod_terminal_explicit_soil52.f90')
    for name,key in [('terminal52.o','objects'),('mod_terminal_explicit_soil52.mod','produced_interfaces')]:
        b=(terminal/name).read_bytes();assert H(b)==tm[key][name];(output/name).write_bytes(b)
    products['terminal52.o']=dict(source='src/process/mod_terminal_explicit_soil52.f90',sha256=H((output/'terminal52.o').read_bytes()),actual_original_build_source=tm['actual_source']);mods['mod_terminal_explicit_soil52.mod']=H((output/'mod_terminal_explicit_soil52.mod').read_bytes())
    sources={'owner52.o':'app/soil_energy52/owner.f90','codec52.o':'app/soil_energy52/codec.f90','owner_driver52.o':'tests/nomacro_energy52/owner_driver.f90'}
    meta=dict(status='BEFORE_E52_PHYSICAL_OWNER_BUILD',actual_source=scope['actual_source'],scope=scope,compiler_sha256=pin,optimization=opt,changed_E52_optimization=opt,retained_numerical_optimization='O0',whole_old_numeric_closure_O2_not_inferred=opt=='O2',retained_partial_E51_optimization='O0',flags=flags,sources={p:H((ROOT/p).read_bytes())for p in sources.values()},retained_products=products,retained_interfaces=mods,original_retained_BUILD_sha256=H(original),accepted_retained_data='7d15093707601d83708bb5d9d6fbcb7973863e58',terminal_component_data='b020eeae86c54185ccd01031b129c2ef24bba1ea',original_numerical_bodies_recompiled=False,compiler_executions=0,model_executions=0,qualified=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
    (output/'BEFORE_COMPILE.json').write_text(json.dumps(meta,indent=2)+chr(10));calls=[]
    def command(argv,label):
        q=subprocess.run(list(map(str,argv)),cwd=output,capture_output=True,timeout=60,env={**os.environ,'PATH':str(compiler.parent)+os.pathsep+os.environ.get('PATH','')})
        (output/(label+'.stdout')).write_bytes(q.stdout);(output/(label+'.stderr')).write_bytes(q.stderr)
        calls.append(dict(argv=list(map(str,argv)),returncode=q.returncode,stdout_sha256=H(q.stdout),stderr_sha256=H(q.stderr)))
        meta.update(status='E52_OWNED_BUILD_PROGRESS'if q.returncode==0 else'E52_OWNED_BUILD_REFUSAL_UNQUALIFIED',invocations=calls,compiler_executions=len(calls));(output/'BUILD.json').write_text(json.dumps(meta,indent=2)+chr(10));assert q.returncode==0,q.stderr.decode(errors='replace')
    if precompiled is not None:
        pm=json.loads((precompiled/'BUILD.json').read_bytes());assert opt=='O0' and pm['compiler_sha256']==pin and normal(pm['flags'])==normal(flags)
        for name,path in list(sources.items())[:2]:
            assert git('cat-file','blob','HEAD:'+path)==git('cat-file','blob',pm['actual_source']+':'+path)
            b=(precompiled/name).read_bytes();assert H(b)==pm['objects'][name];(output/name).write_bytes(b)
        for name,sha in pm['produced_interfaces'].items():
            b=(precompiled/name).read_bytes();assert H(b)==sha;(output/name).write_bytes(b)
        meta['actual_precompiled_owner_source']=pm['actual_source']
    for name,path in sources.items():
        if precompiled is None or name=='owner_driver52.o':command([compiler,*flags,'-c',ROOT/path,'-o',output/name],name[:-2])
    objects=[*units,'terminal52.o',*sources];exe=output/('owner52.exe'if sys.platform=='win32'else'owner52')
    command([compiler,*flags,*[output/n for n in objects],'-o',exe],'link')
    assert git('rev-parse','HEAD').decode().strip()==meta['actual_source']
    meta.update(status='E52_PHYSICAL_OWNER_BUILT_NOT_QUALIFIED',objects={n:H((output/n).read_bytes())for n in objects},produced_interfaces={p.name:H(p.read_bytes())for p in output.glob('*52*.mod')},executable_sha256=H(exe.read_bytes()))
    (output/'BUILD.json').write_text(json.dumps(meta,indent=2)+chr(10));print(meta['status']);return meta
def run(bundle,output):
    scope=check();meta=json.loads((bundle/'BUILD.json').read_bytes());assert meta['actual_source']==scope['actual_source'];exe=bundle/('owner52.exe'if sys.platform=='win32'else'owner52');assert H(exe.read_bytes())==meta['executable_sha256']
    for path,sha in meta['objects'].items():assert H((bundle/path).read_bytes())==sha
    output.mkdir(exist_ok=False)
    contract=(ROOT/'tests/nomacro_energy52/OWNED_STATE_PROSPECTIVE_V1.json').read_bytes();identity=H(contract+bytes.fromhex(meta['executable_sha256']))
    (output/'CONTEXT_BINDING.json').write_text(json.dumps(dict(context_identity=identity,contract_sha256=H(contract),actual_executable_sha256=meta['executable_sha256'],actual_build_source=meta['actual_source']),indent=2)+chr(10))
    rows=[]
    for role in ['hot','cold']:
        path=output/role;path.mkdir()
        if role=='cold':(path/'checkpoint.bin').write_bytes((output/'hot/checkpoint.bin').read_bytes())
        q=subprocess.run([exe,role],cwd=path,input=(identity+chr(10)).encode(),capture_output=True,timeout=60,env={**os.environ,'PATH':'C:/msys64/ucrt64/bin'+os.pathsep+os.environ.get('PATH','')})
        (path/'STDOUT.txt').write_bytes(q.stdout);(path/'STDERR.txt').write_bytes(q.stderr)
        row=dict(role=role,returncode=q.returncode,actual_build_source=meta['actual_source'],actual_execution_source=scope['actual_source'],new_scalar_owner_processes=1,old_original_periods_executed=0,qualified=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
        (path/'EXECUTION.json').write_text(json.dumps(row,indent=2)+chr(10));rows.append(row);assert q.returncode==0,q.stderr.decode(errors='replace')
    result=dict(status='E52_PRIMARY_OWNER_HOT_AND_FRESH_PROCESS_COLD_EXECUTED_INDEPENDENT_QUALIFICATION_PENDING',actual_build_source=meta['actual_source'],actual_execution_source=scope['actual_source'],compiler_sha256=meta['compiler_sha256'],executable_sha256=meta['executable_sha256'],changed_E52_optimization=meta['optimization'],retained_numerical_optimization=meta.get('retained_numerical_optimization','O0'),whole_old_numeric_closure_O2_not_inferred=meta.get('whole_old_numeric_closure_O2_not_inferred',meta['optimization']=='O2'),context_identity=identity,executions=rows,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
    (output/'EXECUTION.json').write_text(json.dumps(result,indent=2)+chr(10));print(result);return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['build','run']);p.add_argument('--previous',type=pathlib.Path);p.add_argument('--terminal',type=pathlib.Path);p.add_argument('--precompiled',type=pathlib.Path);p.add_argument('--bundle',type=pathlib.Path);p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--opt',choices=['O0','O2'],default='O0');a=p.parse_args()
    if a.action=='build':build(a.previous.resolve(),a.terminal.resolve(),a.output.resolve(),a.opt,a.precompiled.resolve()if a.precompiled else None)
    else:run(a.bundle.resolve(),a.output.resolve())
