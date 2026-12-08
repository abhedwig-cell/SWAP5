"""Complete only missing Ubuntu groups; retain original failure and source actors."""
import argparse,hashlib,importlib.util,io,json,subprocess,sys,zipfile
from pathlib import Path,PurePosixPath
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
import preservation
H=lambda b:hashlib.sha256(b).hexdigest()
DATA='1d0fbd051c98edc3dcac118ddc3655b250039b7a';RAW='integration/nomacro-energy17/RAW/ENERGY17_PORTABILITY_RECOVERY01.zip';SHA='765244ec0e450c10bb20f48f56549ce805b105c01137ad9555bb9dfa7c8a5083'
def load(name):
    spec=importlib.util.spec_from_file_location('pond17_repair_'+name,Path(__file__).with_name(name+'.py'));m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def run(output,opt):
    output.mkdir(exist_ok=False)
    body=subprocess.check_output(['git','cat-file','blob',DATA+':'+RAW],cwd=ROOT);assert H(body)==SHA
    with zipfile.ZipFile(io.BytesIO(body)) as capsule:
        assert capsule.testzip() is None;mf=json.loads(capsule.read('MANIFEST.json'))
        for name,pin in mf['files'].items():
            b=capsule.read(name);assert H(b)==pin['sha256'] and len(b)==pin['bytes']
        group=mf['groups'][opt];raw=capsule.read('http/'+str(group['artifact'])+'.zip');assert H(raw)==group['sha256'] and group['original_job_conclusion']=='failure' and group['native_model_days_completed']==0
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            assert z.testzip() is None;proof=preservation.check(z)
            old={name:json.loads(z.read('qualification/'+name+'/RESULT.json')) for name in ('component','state','meteo','water')}
            assert old['component']['actual_source']==preservation.OLD and old['component']['positive_controls']==22 and old['component']['negative_controls']==18
            assert old['state']['actual_source']==preservation.OLD and old['state']['trajectory_steps']==6 and old['state']['independent_valid_codec_cases']==32
            assert old['meteo']['actual_source']==preservation.OLD and len(old['meteo']['observations'])==8
            assert old['water']['reports'][0]['actual_source']==preservation.OLD and len(old['water']['reports'][0]['observations'])==10
            prefix='qualification/compatible-provider/'
            for name in z.namelist():
                if name.startswith(prefix) and not name.endswith('/'):
                    relative=PurePosixPath(name.removeprefix(prefix));assert not relative.is_absolute() and '..' not in relative.parts and '\\' not in str(relative)
                    path=output/'compatible-provider'/relative.as_posix();path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(z.read(name))
            old_inputs=json.loads(z.read('qualification/native/INPUT_ROLES.json'));forcing=z.read('qualification/native/energy17.dat')
    receipt=dict(status='ORIGINAL_COMPLETED_UBUNTU_GROUPS_REUSED_WITH_FAILED_NATIVE_ROLE_PRESERVED',recovery_data=DATA,recovery_sha256=SHA,original_source=preservation.OLD,original_run=47978673977,original_failed_job=group['job'],original_failed_HTTP=group['artifact'],original_HTTP_sha256=group['sha256'],original_conclusion='failure',completed_groups=list(old),preservation=proof,old_native_days_completed=0,compiler_or_model_replays_for_completed_groups=0)
    (output/'REUSED_GROUPS.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf8')
    application=load('native').run(output/'native',opt,True)
    new_inputs=json.loads((output/'native/INPUT_ROLES.json').read_bytes());assert new_inputs['controlled']==old_inputs['controlled'] and (output/'native/energy17.dat').read_bytes()==forcing
    rollback=load('rollback').run(output/'rollback',output/'native/energy',output/'compatible-provider',opt)
    minimum=load('minimum_step').run(output/'minimum',output/'native/energy',output/'native',opt)
    result=dict(status='ACTUAL_FINITE_POND_ENERGY_WATER_CLOSURE_ROLLBACK_AND_COMPLETE_NATIVE_COLD_PASS',actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),optimization=opt,component=old['component'],state=old['state'],meteorology=old['meteo'],numerical_component=old['water'],application=application,rollback=rollback,minimum_step_refusal=minimum,reused_completed_components=receipt,numerical_policy='ENERGY17_WATER_CLOSURE_V1',original_B1_source_changed=False,old_qualified_model_periods_repeated=0,all_physical_acceptance_limits_unchanged=True,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0)
    (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps({k:v for k,v in result.items() if k not in ('component','state','meteorology','numerical_component','application','rollback','minimum_step_refusal','reused_completed_components')}));return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output.resolve(),a.opt)
