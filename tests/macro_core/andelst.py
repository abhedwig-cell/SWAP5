"""One original initial hydraulic request, coherent cache + exact original grid.

Each native route has a hard20s wall-clock limit; no period/campaign runner.
"""
import argparse,importlib.util,json,re,struct,subprocess,os
from pathlib import Path
from run import ROOT,FC,command,sha

def main():
    p=argparse.ArgumentParser()
    for key in ('cache','initial','request','build-dir','result-dir'):p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--opt',choices=['O0','O2'],required=True)
    p.add_argument('--diagnose',action='store_true')
    p.add_argument('--original-criteria',action='store_true',help='Separate original input-policy comparison; strict failure remains retained')
    p.add_argument('--root-context',type=Path,help='Exact source-backed root packet; use existing committed/substep root owner')
    p.add_argument('--surface-context',type=Path,help='Exact original demand packet; compound Rutter/Boesten/macro owner')
    p.add_argument('--original-case',type=Path)
    a=p.parse_args();build=a.build_dir.resolve();out=a.result_dir.resolve()
    if a.diagnose:os.environ['SWAP5_DIAG_MACRO_TEMPORAL']='1'
    for x in (build,out):assert x!=ROOT and ROOT not in x.parents
    build.mkdir(parents=True,exist_ok=False);out.mkdir(parents=True,exist_ok=False)
    prior=json.loads(a.cache.read_text());initial=json.loads(a.initial.read_text());request=json.loads(a.request.read_text())
    # A recorded coherent build may precede a rejected native route. Build
    # reuse does not promote that route to PASS; every source/object is checked.
    assert prior.get('build_complete',prior['complete']) and initial['complete'] and request['complete']
    assert prior['compiler_sha256']==sha(FC) and '-'+a.opt in prior['flags']
    packet=a.initial.parent/'initial-context.bin';rhs=a.request.parent/'first-request.bin'
    assert sha(packet)==initial['payload_sha256']
    # Actual source-backed packet schema; no textual rounding of original values.
    raw=packet.read_bytes();data={}
    for x in initial['schema']:
        data[x['name']]=struct.unpack('<'+str(x['bytes']//8)+('q' if x['type']=='i8' else 'd'),raw[x['offset']:x['offset']+x['bytes']])
    assert data['header'][:4]==(112,5,8,42)
    decl=[];reads=[]
    for x in initial['schema']:
        decl.append(('integer(int64)' if x['type']=='i8' else 'real(real64)')+'::o_'+x['name']+'('+','.join(map(str,x['shape']))+')')
        reads.append('read(u)o_'+x['name'])
    (build/'original_packet_declarations.inc').write_text('\n'.join(decl)+'\n')
    (build/'original_packet_reads.inc').write_text('\n'.join(reads)+'\n')
    includes=[Path(x[2:]) for x in prior['flags'] if x.startswith('-I')]
    flags=[f for f in prior['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(build),*['-I'+str(x) for x in includes],'-J'+str(build)]
    spec=importlib.util.spec_from_file_location('deps',ROOT/'tests/support/augment_bartholomeus_backend_sources.py')
    dep=importlib.util.module_from_spec(spec);spec.loader.exec_module(dep)
    dep.USE_RE=re.compile(dep.USE_RE.pattern.replace(r'use\s*',r'use\b\s*'),dep.USE_RE.flags)
    result=dict(scope='Original initial112cell5domain hydraulic request; not integral weather/crop/Andelst equivalence',criteria='original-input' if a.original_criteria else 'strict-core-fixture1e-12',diagnostic_instrumentation=a.diagnose,optimization=a.opt,compiler_sha256=sha(FC),source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),initial_receipt_sha256=sha(a.initial),request_receipt_sha256=sha(a.request),packet_sha256=sha(packet),request_sha256=sha(rhs),cache_sha256=sha(a.cache),objects=[],runs={},complete=False)
    def persist():(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    changed=set()
    rows=list(prior['objects'])
    probe='tests/macro_core/andelst_initial_case.f90';stub='tests/macro_core/science03_fmr_material_stubs.f90'
    ordered,_=dep.strict_closure(ROOT,['src/runtime/mod_fmr_root_uptake_process_binding.f90',
        'src/adapter/mod_fmr_macropore_surface_restart_file.f90','src/adapter/mod_swap_detailed_rain_file_adapter.f90'],[stub])
    cache={x['source'].replace('tests/macro_complete01/','tests/macro_core/'):x for x in rows[:-1]}
    labels=[x.relative_to(ROOT).as_posix() for x in ordered]
    # Reorder the verified pool topologically, inserting new codec/input owners
    # before their importers. Unchanged unused objects stay explicitly verified.
    rows=[cache.get(label,dict(source=label)) for label in labels]+[x for label,x in cache.items() if label not in labels]+rows[-1:]
    for i,old in enumerate(rows):
        label=old['source'].replace('tests/macro_complete01/','tests/macro_core/')
        if label.endswith('priority04_core_case.f90'):label='tests/macro_core/andelst_initial_case.f90'
        source=ROOT/label;body=source.read_text()
        if 'object' in old:assert sha(old['object'])==old['object_sha256']
        if a.diagnose and label.endswith('/headcalc.f90'):
            marker='!     save sump voor next iteration'
            assert body.count(marker)==1
            body=body.replace(marker,"""
      block
        integer::iw
        iw=maxloc(abs(fsi_ws%residual(1:NN)),dim=1)
        if(solver_numbit<=5.or.solver_numbit==MaxIt1)then
          write(*,*)'ANDELST_NEWTON ',dt,solver_numbit,iw,Fmax,sum1, &
            state%h(iw),state%h(iw)-fsi_ws%old_head(iw),fsi_ws%source(iw),fsi_ws%sink(iw), &
            root_sink_term(iw),fsi_ws%provider_water_content_increment(iw)*matrix_fraction(iw)*grid_dz(iw)/dt
        endif
      end block
"""+marker)
            source=build/'headcalc.f90';source.write_text(body)
        if label.endswith('science03_fmr_material_stubs.f90'):
            body=body.replace('integer, parameter :: numnod = 2','integer, parameter :: numnod = 112').replace('integer, parameter :: macp = 4','integer, parameter :: macp = 112')
            for name,key in [('z','z'),('dz','dz'),('disnod','distance')]:
                body=re.sub(r'(real\(8\), parameter :: '+name+r'\([^\n]*?\) = )[^\n]+',lambda m:m[1]+'['+','.join(format(v,'.17e').replace('e','d') for v in data[key])+']',body)
            source=build/Path(label).name;source.write_text(body)
        modules=[x.lower() for x in dep.MODULE_RE.findall(body)];imports={x.lower() for x in dep.USE_RE.findall(body)}
        if sha(source)!=old.get('source_sha256') or imports&changed:
            snapshot=build/Path(label).name
            if source!=snapshot:snapshot.write_bytes(source.read_bytes())
            obj=build/(str(i).zfill(3)+'-'+source.stem+'.o')
            c=command([FC,*flags,'-c',snapshot,'-o',obj],build,60 if 'serialized_reference_backend' in label else 20)
            row=dict(source=label,source_sha256=sha(snapshot),compiled_snapshot=str(snapshot),compile=c,recompiled=True)
            result['objects'].append(row);persist();assert c['returncode']==0,c
            row.update(object=str(obj),object_sha256=sha(obj),modules={})
            for name in modules:
                before=next((x/(name+'.mod') for x in includes if (x/(name+'.mod')).exists()),None);after=build/(name+'.mod')
                row['modules'][name]=dict(before=sha(before) if before else None,after=sha(after),exact=before is not None and sha(before)==sha(after))
                if before is None or sha(before)!=sha(after):changed.add(name)
        else:result['objects'].append(dict(old,recompiled=False))
    exe=build/'andelst.exe';rsp=build/'link.rsp'
    rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"' for x in [*flags,*[x['object'] for x in result['objects']],'-o',exe]))
    c=command([FC,'@'+str(rsp)],build);result['link']=c;persist();assert c['returncode']==0,c
    result.update(build_complete=True,flags=flags,executable=str(exe),executable_sha256=sha(exe),changed_public_modules=sorted(changed));persist()
    modes=('mapping','original-direct','original-cold','original-small','original-retry','original-split-write','original-split-read') if a.original_criteria else ('mapping','direct','cold')
    if a.root_context:
        assert sha(a.root_context)==request['root_context']['sha256']
        result['root_context_sha256']=sha(a.root_context)
    if a.surface_context:
        assert a.root_context and a.original_case
        assert sha(a.surface_context)==request['demand_context']['sha256']
        result['surface_context_sha256']=sha(a.surface_context)
        result['application_input_hashes']={str(a.original_case/name):sha(a.original_case/name) for name in ('swap.swp','andelst_rain.998','andelst_rain.999')}
    for mode in modes:
        capsule=out/('split-checkpoint.bin' if 'split-' in mode else ('initial-native.bin' if mode in ('direct','cold','original-direct','original-cold') else mode+'-initial.bin'))
        extra=[a.root_context] if a.root_context else []
        if a.surface_context:extra+=[a.surface_context,a.original_case/'andelst_rain.998',a.original_case/'andelst_rain.999']
        try:c=command([exe,packet,rhs,mode,out/(mode+'-final.bin'),capsule,*extra],out,20)
        except subprocess.TimeoutExpired as e:
            c=dict(returncode=None,censored=True,limit_seconds=20,stdout=str(e.stdout),stderr=str(e.stderr))
        result['runs'][mode]=c;persist();print(a.opt,mode,c['returncode'],c.get('stdout','')[-2200:],c.get('stderr','')[-2200:],flush=True)
        if c['returncode']!=0:return
    prefix='original-' if a.original_criteria else ''
    assert (out/(prefix+'direct-final.bin')).read_bytes()==(out/(prefix+'cold-final.bin')).read_bytes()
    if a.original_criteria:
        assert (out/'original-small-final.bin').read_bytes()==(out/'original-retry-final.bin').read_bytes()
        assert (out/'original-split-write-final.bin').read_bytes()==(out/'original-split-read-final.bin').read_bytes()
    result.update(complete=True,files={x.name:dict(bytes=x.stat().st_size,sha256=sha(x)) for x in out.glob('*.bin')});persist()
    (build/'build.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()
