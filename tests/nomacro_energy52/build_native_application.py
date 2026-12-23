"""Current E51 native adapter; exact accepted original numerical products remain old."""
import argparse,hashlib,json,os,pathlib,shutil,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'app/hybrid_water'))
import daily_host as host,experimental_project as inputs
from tests.nomacro_energy52.source import check,git
H=lambda b:hashlib.sha256(b).hexdigest();N=lambda b:b.replace(b'\r\n',b'\n')
def reconcile_runtime(old):
    changes=set();newline_only={};originals={}
    for path,sha in old['runtime_sources'].items():
        b=git('cat-file','blob',old['actual_source']+':'+path);originals[path]=b;assert sha in[H(b),H(b.replace(b'\n',b'\r\n'))];current=(ROOT/path).read_bytes()
        if N(current)!=b:changes.add(path)
        elif H(current)!=sha:newline_only[path]=dict(original_retained_sha256=sha,actual_current_sha256=H(current),canonical_source_sha256=H(b),complete_normalized_source_literal=True)
    assert changes=={'app/hybrid_water/fortran_build.py','app/hybrid_water/macro_project.py'}
    seams={}
    for path in changes:
        b=originals[path];rows=b.decode().splitlines(keepends=True);rows.insert(1,'from source_identity import source_commit\n');expected=''.join(rows)
        if path.endswith('fortran_build.py'):edits=[("source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,env=env).decode().strip()",'source_head=source_commit(ROOT)')]
        else:edits=[("('macro_project.py','native_inventory.py'","('macro_project.py','source_identity.py','native_inventory.py'"),("host_source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()",'host_source_head=source_commit(ROOT)')]
        for a,c in edits:assert expected.count(a)==1;expected=expected.replace(a,c)
        assert expected.encode()==N((ROOT/path).read_bytes()),('Unreviewed source seam',path)
        seams[path]=dict(original_source=old['actual_source'],original_blob_sha256=H(b),actual_current_sha256=H((ROOT/path).read_bytes()),exact_source_identity_only_transform=True,numerical_body_changed=False,build_helper_executed=False)
    current={p:H((ROOT/p).read_bytes())for p in old['runtime_sources']};current['app/hybrid_water/source_identity.py']=H((ROOT/'app/hybrid_water/source_identity.py').read_bytes());return current,seams,newline_only
def build(previous,owned,provider,prepared,output,opt,view):
    scope=check();old=json.loads((previous/'BUILD.json').read_bytes());om=json.loads((owned/'BUILD.json').read_bytes());prep=json.loads((prepared/'PREPARED52.json').read_bytes());compiler=pathlib.Path(shutil.which('gfortran'));pin=H(compiler.read_bytes())
    assert pin==old['compiler_sha256']==om['compiler_sha256']and old['optimization']==om['optimization']==opt
    assert H((provider/'PREPARED.json').read_bytes())==old['generation_provider_prepared_sha256'];runtime_sources,seams,newline_only=reconcile_runtime(old)
    assert dict(inputs.inventory(prepared/'case'))==prep['input_inventory'];output.mkdir(exist_ok=False);mods={};objects={};reused={}
    for p in previous.glob('*.mod'):
        b=p.read_bytes();assert H(b)==view['files']['application/'+p.name]['sha256'];(output/p.name).write_bytes(b);mods[p.name]=H(b)
    for p in owned.glob('*.mod'):
        if p.name not in['mod_partial_phase_soil51.mod','mod_terminal_explicit_soil52.mod','mod_transition52_owner.mod','mod_transition52_codec.mod','mod_owner_words48.mod','mod_open_phase43_observer.mod']:continue
        b=p.read_bytes();assert H(b)==om['produced_interfaces'].get(p.name,om['retained_interfaces'].get(p.name))
        if(output/p.name).exists():assert(output/p.name).read_bytes()==b
        (output/p.name).write_bytes(b);mods[p.name]=H(b)
    excluded={'runtime47.o','macropore.o','swap.o','swap_main.o','original_temperature47.o'};assert excluded<=set(old['objects'])and len(old['objects'])==95
    for name,sha in old['objects'].items():
        b=(previous/name).read_bytes();assert H(b)==sha
        if name in excluded:continue
        p=output/name;p.write_bytes(b);objects[name]=p;reused[name]=dict(sha256=sha,actual_container_source=old['actual_source'],original_BUILD_sha256=H((previous/'BUILD.json').read_bytes()),original_product_record=old['reused_objects'].get(name))
    for name,unit in [('partial51.o','src/process/mod_partial_phase_soil51.f90'),('terminal52.o','src/process/mod_terminal_explicit_soil52.f90'),('owner52.o','app/soil_energy52/owner.f90'),('codec52.o','app/soil_energy52/codec.f90'),('words48.o','app/soil_energy48/words.f90'),('observer.o','tests/nomacro_energy43/observer.f90')]:
        b=(owned/name).read_bytes();assert H(b)==om['objects'][name]and git('cat-file','blob',om['actual_source']+':'+unit)==git('cat-file','blob','HEAD:'+unit);p=output/name;p.write_bytes(b);objects[name]=p;reused[name]=dict(sha256=H(b),unit=unit,actual_container_source=om['actual_source'],original_BUILD_sha256=H((owned/'BUILD.json').read_bytes()))
    for name,sha in prep['generated'].items():
        b=(prepared/'emitted'/name).read_bytes();assert H(b)==sha;(output/name).write_bytes(b)
    shutil.copytree(prepared/'case',output/'producer-case')
    sources=['src/process/mod_partial_phase_soil51.f90','src/process/mod_terminal_explicit_soil52.f90','app/soil_energy52/owner.f90','app/soil_energy52/codec.f90','app/soil_energy52/runtime.f90']+['tests/nomacro_energy52/'+n for n in ['build_native_application.py','prepare_native_application.py','ORIGINAL_WATER_PROSPECTIVE_V1.json','OWNED_STATE_PROSPECTIVE_V1.json','RUNTIME_DERIVATION_V1.json']]
    flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-fno-fast-math','-ffpe-trap=zero,overflow'];donor=[('-'+opt)if f in['-O0','-O2']else f for f in old['actual_donor_flags']]
    meta=dict(status='BEFORE_NATIVE_E52_ORIGINAL_WATER_COMPILE',actual_source=scope['actual_source'],compiler_sha256=pin,optimization=opt,retained_water_optimization=old['optimization'],retained_numeric_optimization=old.get('retained_numeric_optimization'),sources={p:H((ROOT/p).read_bytes())for p in sources},input_inventory=prep['input_inventory'],prepared52=prep,generated={n:H((output/n).read_bytes())for n in prep['generated']},retained_interfaces=mods,reused_objects=reused,original_BUILD=old,original_owned_BUILD=om,restart_publisher=old['restart_publisher'],runtime_sources=runtime_sources,original_runtime_source_identity_seams=seams,original_runtime_newline_only_variants=newline_only,generation_provider_prepared_sha256=H((provider/'PREPARED.json').read_bytes()),generation_provider_path=str(provider.resolve()),new_owner_flags=flags,actual_donor_flags=donor,old_numerical_bodies_recompiled=False,original_B1_body_recompiled=False,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
    (output/'BEFORE_COMPILE.json').write_text(json.dumps(meta,indent=2)+chr(10));calls=[];produced={}
    def invoke(argv,label):
        before={p.name:H(p.read_bytes())for p in output.glob('*.mod')};q=subprocess.run(list(map(str,argv)),cwd=output,capture_output=True,timeout=60,env={**os.environ,'PATH':str(compiler.parent)+os.pathsep+os.environ.get('PATH','')});(output/(label+'.stdout')).write_bytes(q.stdout);(output/(label+'.stderr')).write_bytes(q.stderr)
        changed={p.name:H(p.read_bytes())for p in output.glob('*.mod')if before.get(p.name)!=H(p.read_bytes())}
        for name,sha in changed.items():produced[name]=dict(sha256=sha,actual_compilation_source=scope['actual_source'],unit=label,previous_actual_interface_sha256=before.get(name));meta['retained_interfaces'].pop(name,None)
        calls.append(dict(argv=list(map(str,argv)),returncode=q.returncode,stdout_sha256=H(q.stdout),stderr_sha256=H(q.stderr),actual_produced_or_changed_interfaces=changed));meta.update(status='NATIVE_E52_BUILD_PROGRESS'if q.returncode==0 else'NATIVE_E52_BUILD_REFUSAL_UNQUALIFIED',actual_produced_interfaces=produced,invocations=calls,compiler_executions=len(calls));(output/'BUILD.json').write_text(json.dumps(meta,indent=2)+chr(10));assert q.returncode==0,(label,q.stderr.decode(errors='replace'))
    inc=['-I',str(output),'-I',str(provider/'build/swap-obj'),'-I',str(provider/'build/ttutil-obj'),'-J',str(output)]
    p=output/'runtime52.o';invoke([compiler,*flags,*inc,'-c',ROOT/'app/soil_energy52/runtime.f90','-o',p],'runtime52');objects[p.name]=p
    for name in['macropore.f90','swap.f90','swap_main.f90','original_temperature52.f90']:
        p=output/(pathlib.Path(name).stem+'.o');invoke([compiler,*donor,*inc,'-c',output/name,'-o',p],p.stem);objects[p.name]=p
    exe=host.executable(output,'energy52-donor');invoke([compiler,'-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature','-o',exe,*objects.values(),provider/'build/ttutil-obj/libttutil.a'],'link')
    kernel=host.executable(previous,'day_kernel');shutil.copyfile(kernel,output/kernel.name)
    if sys.platform!='win32':(output/kernel.name).chmod((output/kernel.name).stat().st_mode|0o111)
    publisher=previous/('restart_publish.dll'if sys.platform=='win32'else'restart_publish.so');shutil.copyfile(publisher,output/publisher.name);assert H(kernel.read_bytes())==old['kernel_sha256']
    assert git('rev-parse','HEAD').decode().strip()==meta['actual_source']and len(objects)==101 and len(calls)==6
    meta.update(status='NATIVE_E52_ORIGINAL_WATER_LINKED_NOT_MODEL_QUALIFIED',objects={name:H(p.read_bytes())for name,p in objects.items()},donor_sha256=H(exe.read_bytes()),kernel_sha256=H(kernel.read_bytes()));(output/'BUILD.json').write_text(json.dumps(meta,indent=2)+chr(10));return meta
