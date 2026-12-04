"""Bounded real-column cold restart, reusing verified unchanged core objects."""
import json,sys,struct,zlib
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha

def run(opt):
    res=json.loads((REPO/'integration/macro-complete01/PRIORITY04_RESOURCES.json').read_text());raw=Path(res['raw'])
    prior=json.loads((raw/f'{opt}-result.json').read_text());basis=prior['basis'];entries=basis['objects'][:-1]
    changed={'src/adapter/mod_macropore_material_codec.f90','src/adapter/mod_fmr_macropore_material_restart_file.f90'}
    replacements={x['original_source']:x for x in prior['changed_implementations']}
    i=1
    while (raw/f'{opt}-cold-{i:03d}').exists():i+=1
    dest=raw/f'{opt}-cold-{i:03d}';dest.mkdir();worker=Path(res[opt]['path'])/f'cold-{i:03d}';worker.mkdir()
    flags=[f for f in entries[-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-I'+basis['worker'],'-J'+str(worker)]
    result=dict(optimization=opt,worker=str(worker),folder=str(dest),compiler_sha256=sha(COMPILER),compiled=[],runs={})
    def persist():(dest/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    objects=[]
    for src in ['src/adapter/mod_macropore_standard_codec.f90','src/adapter/mod_fmr_macropore_restart_container.f90','src/adapter/mod_fmr_macropore_standard_restart_file.f90']:
        p=REPO/src;snapshot=worker/p.name;snapshot.write_bytes(p.read_bytes());target=worker/(p.stem+'.o')
        c=command([COMPILER,*flags,'-c',snapshot,'-o',target],worker)
        row=dict(source=src,source_sha256=sha(snapshot),compile=c,object=str(target));result['compiled'].append(row);persist();assert c['returncode']==0,c
        row['object_sha256']=sha(target);objects.append(target)
    prefix_objects=objects.copy()
    for e in entries:
        src=e['source']
        if src in changed:
            p=REPO/src;snapshot=worker/p.name;snapshot.write_bytes(p.read_bytes());target=worker/(p.stem+'.o')
            c=command([COMPILER,*flags,'-c',snapshot,'-o',target],worker)
            row=dict(source=src,source_sha256=sha(snapshot),compile=c,object=str(target));result['compiled'].append(row);persist();assert c['returncode']==0,c
            row['object_sha256']=sha(target);objects.append(target)
        elif src in replacements:
            x=replacements[src];assert sha(REPO/src)==x['source_sha256'];assert sha(x['object'])==x['object_sha256'];objects.append(x['object'])
        else:
            assert sha(REPO/src)==e['source_sha256'],src
            assert sha(e['object'])==e['object_sha256'];objects.append(e['object'])
    p=REPO/'tests/macro_complete01/priority04_core_case.f90';snapshot=worker/p.name;snapshot.write_bytes(p.read_bytes());obj=worker/'probe.o'
    result['probe_source_sha256']=sha(snapshot);result['compile']=command([COMPILER,*flags,'-c',snapshot,'-o',obj],worker);persist();assert result['compile']['returncode']==0,result['compile']
    exe=worker/'cold.exe';rsp=worker/'link.rsp';rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"' for x in [*flags,*objects,obj,'-o',exe]))
    result['link']=command([COMPILER,'@'+str(rsp)],worker);persist();assert result['link']['returncode']==0,result['link'];result['executable_sha256']=sha(exe)
    if len(sys.argv)>2 and sys.argv[2]=='off-diagnostic':
        c=command([exe,'matrix-only',dest/'matrix.bin'],dest);result['off_diagnostic']=c;persist();print(c);return
    checkpoint=dest/'checkpoint.bin';direct=dest/'direct.bin';restarted=dest/'restarted.bin'
    def execute(name,capsule=checkpoint,output=None,key=None):
        t=command([exe,name,capsule,output or dest/'must-not-exist.bin'],dest);result['runs'][key or name]=t;persist();assert t['returncode']==0,t;print(opt,key or name,t['returncode'],*[x.strip() for x in t['stdout'].splitlines() if x.strip().startswith(('PRIORITY04','PPA_WU05A8_FMR_MACRO_TRIAL'))],sep='\n',flush=True)
    execute('cold-write',output=direct);digest=sha(checkpoint);execute('cold-read',output=restarted)
    assert direct.read_bytes()==restarted.read_bytes(),'complete serialized native state differs after cold continuation'
    result['exact_cold_continuation']=True
    for case in ('exchange','rain','reject-retry'):execute(case)
    def physical_rows(case):return [x.strip() for x in result['runs'][case]['stdout'].splitlines() if x.strip().startswith(('PRIORITY04_CORE_STATE','PRIORITY04_PAIRED_WATER','PPA_WU05A8_FMR_MACRO_TRIAL|'))]
    assert physical_rows('rain')==physical_rows('reject-retry'),'retry differs from direct smaller step'
    for name in ['cold-existing-owner','cold-existing-file','cold-unsupported','cold-material-api','cold-wrong-parameter','cold-wrong-template','cold-wrong-forcing']:execute(name)
    assert not (dest/'must-not-exist.bin').exists()
    assert sha(checkpoint)==digest,'refusal overwrote checkpoint'
    original=checkpoint.read_bytes();bad=bytearray(original);bad[30]^=1;corrupt=dest/'corrupt.bin';corrupt.write_bytes(bad);execute('cold-corrupt',corrupt)
    def malformed(label,word,value):
        bad=bytearray(original);struct.pack_into('<Q',bad,word*8,value);struct.pack_into('<I',bad,len(bad)-4,zlib.crc32(bad[:-4]));p=dest/(label+'.bin');p.write_bytes(bad);execute('cold-malformed',p,key=label)
    malformed('invalid-domain-size',32,20001) # container26+2*n(4), payload word3(nd) =32 zero-based
    malformed('nonfinite-memory',38,0x7ff0000000000001) # inside real continuation payload
    malformed('negative-water',46,0xbff0000000000000)
    malformed('invalid-revision',10,0xffffffffffffffff)
    malformed('nonfinite-time',11,0x7ff0000000000001)
    malformed('unbound-time',12,0)
    malformed('bad-version',1,1)
    # Reuse an accepted historical material capsule; exercise the unchanged old
    # API and codec without repeating a hydraulic period or history experiment.
    from run_science03_cold_material import RAW as legacy_raw,PREVIOUS
    old=json.loads((legacy_raw/(opt+'-result.json')).read_text());legacy=Path(old['folder'])/'checkpoint.bin'
    assert sha(legacy)==old['checkpoint_sha256']
    p=REPO/'tests/macro_complete01/science03_cold_material_probe.f90';text=p.read_text()
    branch="""  case('roundtrip')
    call read_fmr_macropore_material_restart(trim(capsule),column,template,p%parameter_set_id,p%macropore,cold_owner,status)
    call require(status==MACRO_FILE_OK,'legacy material API read')
    call write_fmr_macropore_material_restart(trim(output)//'/legacy-roundtrip.bin',column,template,p%parameter_set_id, &
      p%macropore,cold_owner,status)
    call require(status==MACRO_FILE_OK,'legacy material API reexport')
    write(*,*)'PRIORITY04_LEGACY_ROUNDTRIP_PASS'
"""
    text=text.replace("  case('write-phase-carrier')",branch+"  case('write-phase-carrier')",1)
    snap=worker/'legacy_roundtrip.f90';snap.write_text(text);legacy_obj=worker/'legacy.o';legacy_exe=worker/'legacy.exe'
    c=command([COMPILER,*flags,'-c',snap,'-o',legacy_obj],worker);result['legacy_compile']=c;persist();assert c['returncode']==0,c
    rsp=worker/'legacy-link.rsp';rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"' for x in [*flags,*objects,legacy_obj,'-o',legacy_exe]))
    c=command([COMPILER,'@'+str(rsp)],worker);result['legacy_link']=c;persist();assert c['returncode']==0,c
    c=command([legacy_exe,PREVIOUS/(opt+'-fmr-input.txt'),'roundtrip',legacy,dest],dest)
    result['legacy_roundtrip']=dict(run=c,fixture_source_sha256=sha(snap),old_checkpoint_sha256=sha(legacy),reexport_sha256=sha(dest/'legacy-roundtrip.bin') if (dest/'legacy-roundtrip.bin').exists() else None)
    persist();assert c['returncode']==0,c;assert legacy.read_bytes()==(dest/'legacy-roundtrip.bin').read_bytes()
    # Same caller/unchanged objects, replacing only the two guarded shared
    # implementations with their verified original objects for macro-off.
    old_objects=prefix_objects+[e['object'] if e['source'] in replacements else objpath for e,objpath in zip(entries,objects[len(prefix_objects):])]
    old_exe=worker/'matrix-baseline.exe';rsp=worker/'matrix-baseline-link.rsp'
    rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"' for x in [*flags,*old_objects,obj,'-o',old_exe]))
    c=command([COMPILER,'@'+str(rsp)],worker);result['macro_off_baseline_link']=c;persist();assert c['returncode']==0,c
    off_runs={}
    for label,program in [('current',exe),('baseline',old_exe)]:
        path=dest/('matrix-off-'+label+'.bin');c=command([program,'matrix-only',path],dest);off_runs[label]=dict(run=c,sha256=sha(path) if path.exists() else None)
        persist();assert c['returncode']==0,c
    assert (dest/'matrix-off-current.bin').read_bytes()==(dest/'matrix-off-baseline.bin').read_bytes()
    assert off_runs['current']['run']['stdout']==off_runs['baseline']['run']['stdout']
    result['macro_off_exact']=off_runs
    result['files']={p.name:dict(bytes=p.stat().st_size,sha256=sha(p)) for p in (checkpoint,direct,restarted)}
    result.update(model_route_limit_seconds=20,canonical_admitted=False,full_macro_goal_achieved=False)
    assert sha(checkpoint)==digest,'checkpoint modified'
    persist();(raw/f'{opt}-cold-result.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':run(sys.argv[1])
