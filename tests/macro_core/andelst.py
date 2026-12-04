"""One original initial hydraulic request, coherent cache + exact original grid.

Each native route has a hard20s wall-clock limit; no period/campaign runner.
"""
import argparse,importlib.util,json,re,struct,subprocess,os,zlib
from pathlib import Path
from run import ROOT,FC,command,sha

def main():
    p=argparse.ArgumentParser()
    for key in ('cache','initial','request','build-dir','result-dir'):p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--opt',choices=['O0','O2'],required=True)
    p.add_argument('--diagnose',action='store_true')
    p.add_argument('--diagnose-admission',action='store_true',help='IO-only snapshots of actual admission predicates')
    p.add_argument('--original-criteria',action='store_true',help='Separate original input-policy comparison; strict failure remains retained')
    p.add_argument('--root-context',type=Path,help='Exact source-backed root packet; use existing committed/substep root owner')
    p.add_argument('--surface-context',type=Path,help='Exact original demand packet; compound Rutter/Boesten/macro owner')
    p.add_argument('--original-case',type=Path)
    p.add_argument('--verify-surface-runtime',choices=['rain','canopy'],help='Documented process verification perturbation; never original historical input')
    p.add_argument('--qualify-first-window',action='store_true',help='Only the first authentic rain/ET source window, with unchanged16substep/4retry budgets')
    p.add_argument('--allocate-interval-mass',action='store_true',help='Allocate the existing1e-9 outer-interval budget across its maximum16transactions; no larger budget')
    p.add_argument('--qualify-rain-transition',action='store_true',help='Actual next rain-window onset, one DTMAX before any day event; compare own accepted cold continuation')
    p.add_argument('--qualify-day-boundary',action='store_true',help='First original daily fixed-crop/weather boundary, full aquifer table, own cold continuation')
    p.add_argument('--bootstrap-reference',type=Path,help='Qualify existing production bootstrap against the already accepted first-day kernel/native result directory')
    p.add_argument('--bootstrap-cold-only',action='store_true',help='Import the accepted production day boundary; one continuation and typed-owner publication refusals')
    p.add_argument('--original-drainage',action='store_true',help='Map actual DRAMET3/SWDIVD1 source input to existing response and trial-local partition owners')
    p.add_argument('--require-groundwater-consistency',action='store_true',help='Independent stored-water-table versus accepted head-profile invariant')
    p.add_argument('--rain-retry-control',choices=['small','reject'],help='One actual rain onset: direct half-DTMAX or deliberate post-solve mass refusal then same smaller retry')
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
    result['admission_diagnostic_instrumentation']=a.diagnose_admission
    result['surface_verification_perturbation']=a.verify_surface_runtime
    result['first_original_forcing_window']=a.qualify_first_window
    result['interval_mass_budget_allocated']=a.allocate_interval_mass
    result['actual_rain_transition']=a.qualify_rain_transition
    result['groundwater_profile_invariant']=a.require_groundwater_consistency
    result['rain_retry_control']=a.rain_retry_control
    if a.rain_retry_control:assert a.qualify_rain_transition and a.require_groundwater_consistency
    if a.qualify_rain_transition:assert a.qualify_first_window and a.allocate_interval_mass
    if a.allocate_interval_mass:assert a.qualify_first_window
    if a.verify_surface_runtime:result['scope']='112cell original soil/grid with documented surface verification perturbation; not original Andelst forcing or trajectory'
    if a.original_drainage:
        from drain_mapping import prepare_original_drainage
        assert a.qualify_first_window and a.allocate_interval_mass and a.original_case
        drainage_packet=out/'drainage-context.bin'
        result['original_drainage']=prepare_original_drainage(a.original_case,drainage_packet)
    if a.qualify_day_boundary:
        assert a.qualify_first_window and a.allocate_interval_mass and a.original_drainage and a.require_groundwater_consistency
        assert not a.qualify_rain_transition and not a.rain_retry_control
        from crop_mapping import prepare_original_fixed_crop,prepare_original_cauchy
        result['original_fixed_crop']=prepare_original_fixed_crop(a.original_case,out/'crop-context.bin')
        result['original_cauchy']=prepare_original_cauchy(a.original_case,out/'cauchy-context.bin')
        result['application_input_hashes_daily']={str(a.original_case/name):sha(a.original_case/name) for name in ('andelst_meteo.998','andelst_meteo.999')}
    if a.bootstrap_reference:
        assert a.qualify_day_boundary
        ref=json.loads((a.bootstrap_reference/'result.json').read_text());assert ref['complete'] and ref['optimization']==a.opt
        for name in ('day-boundary-checkpoint.bin','forcing-window-day-final.bin'):
            assert sha(a.bootstrap_reference/name)==ref['files'][name]['sha256']
        result['bootstrap_reference']=dict(path=str(a.bootstrap_reference),receipt_sha256=sha(a.bootstrap_reference/'result.json'),files={name:sha(a.bootstrap_reference/name) for name in ('day-boundary-checkpoint.bin','forcing-window-day-final.bin')})
    if a.bootstrap_cold_only:assert a.bootstrap_reference
    def persist():(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    changed=set()
    rows=list(prior['objects'])
    probe='tests/macro_core/andelst_initial_case.f90';stub='tests/macro_core/science03_fmr_material_stubs.f90'
    roots=['src/runtime/mod_fmr_root_uptake_process_binding.f90',
        'src/adapter/mod_fmr_macropore_surface_restart_file.f90','src/adapter/mod_swap_detailed_rain_file_adapter.f90',
        'src/process/mod_reference_et_demand_process.f90',
        'tests/macro_core/original_fixed_crop_forcing.f90']
    if a.bootstrap_reference:roots.append('src/runtime/mod_fmr_production_application_bootstrap.f90')
    ordered,_=dep.strict_closure(ROOT,roots,[stub])
    cache={x['source'].replace('tests/macro_complete01/','tests/macro_core/'):x for x in rows[:-1]}
    labels=[x.relative_to(ROOT).as_posix() for x in ordered]
    # Reorder the verified pool topologically, inserting new codec/input owners
    # before their importers. Unchanged unused objects stay explicitly verified.
    rows=[cache.get(label,dict(source=label)) for label in labels]+[x for label,x in cache.items() if label not in labels]+rows[-1:]
    for i,old in enumerate(rows):
        label=old['source'].replace('tests/macro_complete01/','tests/macro_core/')
        if label.endswith('priority04_core_case.f90'):label='tests/macro_core/andelst_initial_case.f90'
        source=ROOT/label;body=source.read_text()
        if a.bootstrap_reference and label==probe:
            for marker in ('OPTIONAL_BOOTSTRAP_IMPORTS','OPTIONAL_BOOTSTRAP_CALL','OPTIONAL_BOOTSTRAP_PROBE'):assert body.count(marker)==1
            body=body.replace('  ! OPTIONAL_BOOTSTRAP_IMPORTS','  use mod_fmr_production_application_bootstrap\n  use mod_fmr_serialized_multiswap_runtime,only:fmr_serialized_column_result_t')
            body=body.replace('  ! OPTIONAL_BOOTSTRAP_CALL',"  if(trim(application_route)=='bootstrap')then\n    call require(day_boundary,'selected production bootstrap scope')\n    call qualify_production_bootstrap()\n    stop\n  endif")
            body=body.replace('  ! OPTIONAL_BOOTSTRAP_PROBE',(ROOT/'tests/macro_core/andelst_bootstrap_probe.inc').read_text())
            source=build/Path(label).name;source.write_text(body)
        if 'object' in old:assert sha(old['object'])==old['object_sha256']
        if a.diagnose_admission and label.endswith('/mod_fmr_serialized_reference_backend.f90'):
            lines=body.splitlines();generated=[];inside=False;pending=False
            for lineno,line in enumerate(lines,1):
                if 'logical function fmr_serialized_execution_admitted(' in line:inside=True
                if 'result%status = KERNEL_STATUS_NOT_ADMITTED' in line:
                    generated.append("    write(*,*)'ANDELST_ADMISSION_RETURN ',"+str(lineno))
                if line.strip().lower().startswith('call reject_backend_trial('):
                    generated.append("    write(*,*)'ANDELST_ADMISSION_CALL ',"+str(lineno))
                generated.append(line)
                if inside:
                    s=line.strip().lower()
                    if s.startswith(('ok =','ok=')):pending=True
                    if pending and not s.endswith('&'):
                        generated.append("    write(*,*)'ANDELST_ADMISSION_PREDICATE ',"+str(lineno)+',ok')
                        pending=False
                if 'end function fmr_serialized_execution_admitted' in line:inside=False
            body='\n'.join(generated)+'\n';source=build/Path(label).name;source.write_text(body)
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
            c=command([FC,*flags,'-c',snapshot,'-o',obj],build,60 if any(x in label for x in ('serialized_reference_backend','production_application_bootstrap')) else 20)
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
    if a.qualify_first_window:
        assert a.surface_context and a.original_criteria and not a.verify_surface_runtime
        modes=('mapping','forcing-window','forcing-window-cold')
        result['scope']='First original detailed rain/ET forcing window only; original initial112cell5domain state; no full day/period qualification'
        if a.qualify_rain_transition:
            modes=('mapping','forcing-window-transition','forcing-window-transition-cold')
            result['scope']='First original dry source window then actual rain onset for one DTMAX, before day event; own accepted cold continuation; ordinary drain still initial explicit zero'
        if a.qualify_day_boundary:
            modes=('mapping','forcing-window-day','forcing-window-day-cold')
            result['scope']='Original water-only first day plus one DTMAX after fixed-crop/weather boundary; own accepted boundary cold continuation; no full thermal/period equivalence'
        if a.bootstrap_reference:
            modes=('mapping','forcing-window-day')
            result['scope']='Existing production bootstrap full first original water-only day and fixed-crop boundary versus exact already-qualified kernel/native outputs; no production native import claim'
        if a.bootstrap_cold_only:
            modes=('forcing-window-day-cold',)
            result['scope']='Own accepted native day-boundary import into existing production bootstrap, preserved revision/process memory and one actual next-day DTMAX; typed-owner mismatches refuse before application publication'
            (out/'day-boundary-checkpoint.bin').write_bytes((a.bootstrap_reference/'day-boundary-checkpoint.bin').read_bytes())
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
        if a.qualify_first_window:capsule=out/'initial-native.bin'
        if a.qualify_rain_transition:capsule=out/'dry-window-checkpoint.bin'
        if a.qualify_day_boundary:capsule=out/'day-boundary-checkpoint.bin'
        extra=[a.root_context] if a.root_context else []
        if a.surface_context:extra+=[a.surface_context,a.original_case/'andelst_rain.998',a.original_case/'andelst_rain.999']
        if a.verify_surface_runtime:extra+=[a.verify_surface_runtime]
        if a.qualify_first_window:
            assert sha(a.original_case/'swap.swp')=='c87ef0f8561f90277a2ae22f74fd12e050e4cafb26cb3b475768a737c76c059b'
            text=(a.original_case/'swap.swp').read_text()
            maximum=float(re.search(r'^\s*DTMAX\s*=\s*([^\s!]+)',text,re.M|re.I)[1])
            extra+=['',format(maximum,'.17g')]
            if a.allocate_interval_mass:extra+=['allocate']
            if a.original_drainage:extra+=[drainage_packet]
            elif a.require_groundwater_consistency:extra+=['']
            if a.require_groundwater_consistency:extra+=['groundwater']
            if a.rain_retry_control:extra+=[a.rain_retry_control]
            if a.qualify_day_boundary:extra+=['',out/'crop-context.bin',a.original_case/'andelst_meteo',out/'cauchy-context.bin']
            if a.bootstrap_reference:extra+=['bootstrap']
            result['original_maximum_outer_step_days']=maximum
        try:c=command([exe,packet,rhs,mode,out/(mode+'-final.bin'),capsule,*extra],out,20)
        except subprocess.TimeoutExpired as e:
            c=dict(returncode=None,censored=True,limit_seconds=20,stdout=str(e.stdout),stderr=str(e.stderr))
        result['runs'][mode]=c;persist();print(a.opt,mode,c['returncode'],c.get('stdout','')[-2200:],c.get('stderr','')[-2200:],flush=True)
        if c['returncode']!=0:return
    if a.qualify_first_window:
        direct='forcing-window-transition' if a.qualify_rain_transition else 'forcing-window'
        if a.qualify_day_boundary:direct='forcing-window-day'
        if a.bootstrap_reference:
            if a.bootstrap_cold_only:
                assert (out/(direct+'-cold-final.bin')).read_bytes()==(a.bootstrap_reference/(direct+'-final.bin')).read_bytes()
                assert (out/(direct+'-cold-final.bin-restored-initial.bin')).read_bytes()==(out/'day-boundary-checkpoint.bin').read_bytes()
                for control in ('wrong-lineage','wrong-clock','wrong-matrix','wrong-matrix-nan','wrong-boesten','wrong-source-history'):
                    output=out/('native-'+control+'.bin')
                    c=command([exe,packet,rhs,direct+'-cold',output,capsule,*extra,control],out,20)
                    result['runs']['native-'+control]=c;persist();assert c['returncode']==0 and 'ANDELST_BOOTSTRAP_NATIVE_REFUSAL_PASS' in c['stdout'],c
                    assert not output.exists()
                    assert Path(str(output)+'-refused-owner.bin').read_bytes()==(out/'day-boundary-checkpoint.bin').read_bytes()
            else:
                for name in ('day-boundary-checkpoint.bin','forcing-window-day-final.bin'):
                    assert (out/name).read_bytes()==(a.bootstrap_reference/name).read_bytes()
        else:assert (out/(direct+'-final.bin')).read_bytes()==(out/(direct+'-cold-final.bin')).read_bytes()
        if a.rain_retry_control=='reject':
            for mode in modes[1:]:
                assert (out/(mode+'-final.bin-rollback-before.bin')).read_bytes()==(out/(mode+'-final.bin-rollback-after.bin')).read_bytes()
        result.update(complete=True,files={x.name:dict(bytes=x.stat().st_size,sha256=sha(x)) for x in out.glob('*.bin')});persist()
        (build/'build.json').write_text(json.dumps(result,indent=2)+'\n');return
    prefix='original-' if a.original_criteria else ''
    assert (out/(prefix+'direct-final.bin')).read_bytes()==(out/(prefix+'cold-final.bin')).read_bytes()
    if a.original_criteria:
        assert (out/'original-small-final.bin').read_bytes()==(out/'original-retry-final.bin').read_bytes()
        assert (out/'original-split-write-final.bin').read_bytes()==(out/'original-split-read-final.bin').read_bytes()
    if a.surface_context:
        original=(out/'split-checkpoint.bin').read_bytes()
        count=(len(original)-4)//8;words=list(struct.unpack('<'+str(count)+'q',original[:-4]));tail=count-18
        def floating(value):return struct.unpack('<q',struct.pack('<d',value))[0]
        changes={
          'wrong-parameter':(3,words[3]+1),'wrong-template':(15,words[15]+1),
          'wrong-forcing':(8,words[8]+1),'wrong-version':(1,2),
          'negative-boesten':(tail,floating(-1.0)),'nan-boesten':(tail,0x7ff0000000000001),
          'bad-bound-flag':(tail+10,2),'bad-irrigation-flag':(tail+17,2),
          'source-clock':(tail+9,floating(1.0)),
          'bad-source-schema':(tail+4,3),'lost-source-history':(tail+2,0),
          'canopy-over-capacity':(tail+3,floating(1.0)),
          'nan-matrix':(26,0x7ff0000000000001),
        }
        payloads={}
        for label,(index,value) in changes.items():
            w=list(words);w[index]=value;body=struct.pack('<'+str(count)+'q',*w)
            payloads[label]=body+struct.pack('<I',zlib.crc32(body))
        body=original[:-12];payloads['truncated-shape']=body+struct.pack('<I',zlib.crc32(body))
        corrupt=bytearray(original);corrupt[30]^=1;payloads['checksum']=bytes(corrupt)
        for label,body in payloads.items():
            path=out/('invalid-'+label+'.bin');path.write_bytes(body)
            c=command([exe,packet,rhs,'native-invalid',out/'must-not-exist.bin',path,*extra],out,20)
            result['runs']['native-'+label]=c;persist();assert c['returncode']==0 and 'ANDELST_NATIVE_REFUSAL_PASS' in c['stdout'],c
            assert path.read_bytes()==body
        for mode in ('native-existing','native-existing-file','native-unsupported'):
            path=out/'split-checkpoint.bin' if mode!='native-unsupported' else out/'unsupported-must-not-exist.bin'
            c=command([exe,packet,rhs,mode,out/'must-not-exist.bin',path,*extra],out,20)
            result['runs'][mode]=c;persist();assert c['returncode']==0,c
        assert (out/'split-checkpoint.bin').read_bytes()==original
        assert not (out/'unsupported-must-not-exist.bin').exists() and not (out/'must-not-exist.bin').exists()
    result.update(complete=True,files={x.name:dict(bytes=x.stat().st_size,sha256=sha(x)) for x in out.glob('*.bin')});persist()
    (build/'build.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()
