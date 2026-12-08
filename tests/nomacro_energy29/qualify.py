"""One actual three-day primary, exact native suffixes and real refusal/retry."""
import argparse,hashlib,json,os,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy29 import application as model
from tests.nomacro_energy29.read_application import read,native
from app.soil_energy08.protocol import frames
H=lambda b:hashlib.sha256(b).hexdigest()
def files(path):
    with zipfile.ZipFile(path) as z:return {n:z.read(n) for n in model.host.CHECKPOINT_FILES}
def qualify(bundle,case,forcing,output,primary_path,old_trace):
    output.mkdir(exist_ok=False)
    primary=read(primary_path,forcing,output/'FULL_INDEPENDENT.json')
    # Exact whole water/event packet comparison establishes that the prospective
    # independent input design did not assume a feedback-free trajectory wrongly.
    original=list(frames(old_trace));actual=list(frames(primary_path/'original/energy08-trace.txt'))
    assert len(original)==len(actual)==892
    for (t,dt,c,_),(nt,ndt,nc,_) in zip(original,actual):
        assert (t,dt)==(nt,ndt)
        assert c['contact_t'][0]==nc['contact_t'][0]==0 and c['contact'][1]==nc['contact'][1]==0
        # Bottom temperature is derived from the changed thermal state, but
        # its contact is identically zero. No bottom heat or water term uses it.
        assert {k:v for k,v in c.items() if k not in ('temperature0','contact','contact_t')}=={k:v for k,v in nc.items() if k not in ('temperature0','contact','contact_t')}
    first=primary_path/'accepted-column-1-day-1.zip';before=H(first.read_bytes())
    model.run(bundle,case,forcing,output/'cold',3,first,1)
    cold=read(output/'cold',forcing,output/'COLD_INDEPENDENT.json')
    for day in (2,3):assert files(primary_path/f'accepted-column-1-day-{day}.zip')==files(output/f'cold/accepted-column-1-day-{day}.zip')
    full_frames=actual;cut=native(first)['clock']
    cold_frames=list(frames(output/'cold/original/energy08-trace.txt'))
    assert [r for r in full_frames if r[0]>=cut]==cold_frames
    native_bytes=files(first)['macro.bin'];owner=native_bytes[native_bytes.index(b'S5SE2901'):]
    failures={}
    def refuse(label,config,**kwargs):
        path=output/label;error=None
        try:model.run(bundle,case,config,path,2 if kwargs.get('restart') else 1,**kwargs)
        except Exception as e:error=dict(type=type(e).__name__,message=str(e))
        assert error is not None and not list(path.glob('accepted-column-*.zip'))
        stderr=(path/'original/donor.stderr').read_text();assert 'E29 late Snow caloric refusal after actual thermal work' in stderr
        packet=list(frames(path/'original/energy08-trace.txt'));assert packet
        failures[label]=dict(**error,actual_completed_thermal_steps=len(packet),stderr_sha256=H((path/'original/donor.stderr').read_bytes()))
        return path,packet
    failed,failed_frames=refuse('late-caloric-refusal',forcing,restart=first,restart_day=1,probe_late_day=2)
    assert (failed/'original/energy29-accepted-before.bin').read_bytes()==owner
    assert (failed/'original/energy29-accepted-after.bin').read_bytes()==owner
    observed=(failed/'original/energy29-days.txt').read_text().splitlines();assert len(observed)==1 and float(observed[0].split()[-1])==2001481
    model.run(bundle,case,forcing,output/'clean-retry',2,first,1)
    retry=read(output/'clean-retry',forcing,output/'RETRY_INDEPENDENT.json')
    assert list(frames(output/'clean-retry/original/energy08-trace.txt'))==failed_frames
    assert files(output/'clean-retry/accepted-column-1-day-2.zip')==files(primary_path/'accepted-column-1-day-2.zip')
    active_failed,active_frames=refuse('active-contact-late-refusal',forcing,probe_late_day=1)
    assert (active_failed/'original/energy29-accepted-before.bin').read_bytes()==(active_failed/'original/energy29-accepted-after.bin').read_bytes()
    assert len(active_frames)==400 and active_frames==[r for r in actual if r[0]<cut]
    model.run(bundle,case,forcing,output/'active-contact-clean-retry',1)
    active_retry=read(output/'active-contact-clean-retry',forcing,output/'ACTIVE_RETRY_INDEPENDENT.json')
    assert files(output/'active-contact-clean-retry/accepted-column-1-day-1.zip')==files(first)
    original=forcing.read_text()
    for label,old,new in [('wrong-heat','1 0 0 0 1 1 1 20','1 1 0 0 1 1 1 20'),
                          ('missing-heat','1 0 0 0 1 1 1 20','1 0 0 0 0 1 1 20')]:
        assert original.count(old)==1;p=output/(label+'.dat');p.write_text(original.replace(old,new),encoding='ascii',newline='\n')
        refuse(label,p)
    path=output/'pending-native';error=None
    try:model.run(bundle,case,forcing,path,2,first,1,probe_pending_day=2)
    except Exception as e:error=dict(type=type(e).__name__,message=str(e))
    assert error is not None and not (path/'original/macro.bin').exists() and not list(path.glob('accepted-column-*.zip'))
    assert 'E29 native requires accepted closed day before opening writer' in (path/'original/donor.stderr').read_text()
    assert not (path/'original/energy08-trace.txt').exists()
    failures['pending-native']=dict(**error,actual_original_Snow_day_called=True,public_native_opened=False)
    # Actual native decoder/seed controls, not merely an outer ZIP/hash refusal.
    identity=model.binding_for(bundle,case,forcing);binding=H(json.dumps(identity,sort_keys=True,separators=(',',':')).encode())
    origin=output/'direct-origin';receipt=model.host.verify_checkpoint(first,1,identity,origin)
    bad_cases={}
    for label in ('legacy-magic','foreign-binding','physical-snapshot','period-ledger','trailing'):
        folder=output/('native-'+label)
        project=model.inputs.load(case,original_output=True)
        model.host.prepare_column(case,folder,model.host.ColumnStart('original',1,origin,receipt),True,True,project)
        body=bytearray((folder/'macro-origin.bin').read_bytes());i=body.index(b'S5SE2901');n=native(first)['nodes']
        if label=='legacy-magic':body[:8]=b'S5EW2801'
        elif label=='foreign-binding':body[i+8]=ord('0') if body[i+8]!=ord('0') else ord('1')
        elif label=='physical-snapshot':body[i+176+7]^=1
        elif label=='period-ledger':body[i+112+2*16+14]^=1
        else:body+=b'X'
        (folder/'macro-origin.bin').write_bytes(body)
        env=dict(os.environ,SWAP5_ENERGY08='1',SWAP5_ENERGY16='0',SWAP5_ENERGY08_CONFIG=str(forcing),SWAP5_ENERGY29_CONFIG=str(forcing),
          SWAP5_ENERGY29_BINDING=binding,SWAP5_ENERGY29_PROBE_LATE_DAY='',SWAP5_ENERGY29_PROBE_PENDING_DAY='')
        q=subprocess.run([str(model.host.executable(bundle,'energy29-donor')),'./swap.swp'],cwd=folder,env=env,input=b'0\n',capture_output=True,timeout=60)
        (folder/'donor.stdout').write_bytes(q.stdout);(folder/'donor.stderr').write_bytes(q.stderr)
        assert q.returncode!=0 and b'HYBRID_READY' not in q.stdout and not (folder/'energy08-trace.txt').exists()
        expected={'legacy-magic':'Foreign nonmacro checkpoint','foreign-binding':'E29 foreign native owner',
          'physical-snapshot':'E29 imported physical soil mismatch','period-ledger':'E29 imported whole period ledger','trailing':'Trailing nonmacro checkpoint bytes'}[label]
        assert expected.encode() in q.stderr,(label,q.stderr)
        bad_cases[label]=dict(expected_refusal=expected,returncode=q.returncode,raw_native_sha256=H(body),actual_thermal_steps=0)
    assert H(first.read_bytes())==before
    result=dict(status='BOUNDED_APPLICATION_ENERGY_NATIVE_AND_REAL_REFUSAL_CLEAN_RETRY_PASS',
      actual_reader_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),
      actual_build_source=json.loads((bundle/'BUILD.json').read_bytes())['actual_source'],
      new_primary_days=3,primary_steps=primary['thermal_steps'],cold_steps=cold['thermal_steps'],retry_steps=retry['thermal_steps'],
      maximum_cell_J_cm2=primary['maximum_cell_J_cm2'],maximum_full_period_J_cm2=primary['maximum_full_period_J_cm2'],
      full_native_hot_cold_files=list(model.host.CHECKPOINT_FILES),same_immutable_binary_forcing_checkpoint_retry=True,
      owned_accepted_semantic_bytes_preserved_across_actual_late_refusal=True,negative_controls=failures,actual_native_decoder_controls=bad_cases,
      failed_worker_original_private_water_crop_bytes_restored=False,clean_worker_restore_qualified_for_this_profile=True,
      nonzero_contact_application_local_feedback_pass=True,portable_science_qualified=False,canonical_admitted=False,
      unchanged_actual_water_event_packets=len(actual),actual_active_contact_refusal_and_exact_clean_retry=True,
      whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',
      old_qualified_periods_repeated=0,excluded_pair_actual_selections=0)
    (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));return result
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('bundle','case','forcing','output','primary-path','old-trace'):p.add_argument('--'+k,type=pathlib.Path,required=True)
    a=p.parse_args();qualify(a.bundle.resolve(),a.case.resolve(),a.forcing.resolve(),a.output.resolve(),a.primary_path.resolve(),a.old_trace.resolve())
