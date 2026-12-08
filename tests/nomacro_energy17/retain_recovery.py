"""Retain original failed Ubuntu HTTPs and their completed, unchanged groups."""
import argparse,hashlib,importlib.util,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest();OLD='d4ec67033fae4d890c4c84071e82d4e01208dd44'
PINS={'O0':dict(artifact=16130878613,job=147182364757,sha256='00f79eaa6cee4a4cbb5488f11fb60787de386d25e1864d3993fafb3662f0e96a'), 'O2':dict(artifact=16132180977,job=147182364669,sha256='f6355d289f297a5d1c33f77b23f6ffdc47bc86e031125bd592a5d48480a6926a')}
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def retain(work):
    audit=work/'energy17-pond-contract-v1';members={};groups={}
    run=json.loads((audit/'SCI_FIRST_RUN_FINAL.json').read_bytes());assert run['id']==47978673977 and run['head_sha']==OLD and run['conclusion']=='failure' and run['status']=='completed'
    jobs=json.loads((audit/'SCI_FIRST_JOBS_FINAL.json').read_bytes())['jobs'];assert len(jobs)==4
    for opt,pin in PINS.items():
        job=next(j for j in jobs if j['id']==pin['job']);assert job['conclusion']=='failure'
        raw=(audit/(str(pin['artifact'])+'.zip')).read_bytes();assert H(raw)==pin['sha256'];members['http/'+str(pin['artifact'])+'.zip']=raw
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            assert z.testzip() is None
            source=json.loads(z.read('SOURCE.json'));assert source['actual_head']==OLD
            result={}
            for name in ('component','state','meteo','water'):
                result[name]=json.loads(z.read('qualification/'+name+'/RESULT.json'))
            assert result['component']['positive_controls']==22 and result['component']['negative_controls']==18 and result['component']['actual_source']==OLD
            assert result['state']['trajectory_steps']==6 and result['state']['actual_source']==OLD
            assert len(result['meteo']['observations'])==8 and result['meteo']['actual_source']==OLD
            assert len(result['water']['reports'][0]['observations'])==10 and result['water']['reports'][0]['actual_source']==OLD
            assert 'qualification/RESULT.json' not in z.namelist() and 'qualification/native/RESULT.json' not in z.namelist()
            assert not any(n.startswith('qualification/native/full/accepted-') for n in z.namelist())
            native=json.loads(z.read('qualification/native/energy/BUILD.json'));assert native['actual_source']==OLD
            assert H(z.read('qualification/native/energy/day_kernel'))==native['kernel_sha256']
            groups[opt]=dict(**pin,completed_groups=list(result),original_job_conclusion='failure',native_model_days_completed=0,kernel_sha256=native['kernel_sha256'])
        log=(audit/('SCI_'+str(pin['job'])+'_ORIGINAL_LOG.json')).read_bytes();assert b'PermissionError' in log and b'day_kernel' in log
        members['audit/'+str(pin['job'])+'-ORIGINAL_LOG.json']=log
    for name in ('SCI_FIRST_RUN_FINAL.json','SCI_FIRST_JOBS_FINAL.json','SCI_FIRST_ARTIFACT_METADATA.json'):members['audit/'+name]=(audit/name).read_bytes()
    members['method/retain_recovery.py']=Path(__file__).read_bytes()
    mf=dict(schema='SWAP5_ENERGY17_PORTABILITY_RECOVERY01',original_source=OLD,original_run=47978673977,original_workflow_conclusion='failure',groups=groups,files={n:dict(bytes=len(b),sha256=H(b)) for n,b in sorted(members.items())},physics_qualified_for_missing_native_scope=False)
    members['MANIFEST.json']=(json.dumps(mf,indent=2)+'\n').encode();out=io.BytesIO()
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for n,b in sorted(members.items()):z.writestr(n,b)
    body=out.getvalue();custody=dict(schema=mf['schema'],sha256=H(body),bytes=len(body),members=len(members),original_source=OLD,original_run=47978673977,original_workflow_conclusion='failure',completed_groups_only_inherited=True)
    spec=importlib.util.spec_from_file_location('writer',ROOT/'tests/nomacro_energy13/retain_raw.py');w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
    ref='refs/heads/codex/nomacro-energy17-data01';parent=git('rev-parse',ref).decode().strip();prefix='integration/nomacro-energy17/'
    stage=w.put_files(parent,{prefix+'RAW/ENERGY17_PORTABILITY_RECOVERY01.zip':body,prefix+'PORTABILITY_RECOVERY01_CUSTODY.json':(json.dumps(custody,indent=2)+'\n').encode()},'refs/heads/codex/nomacro-energy17-recovery-staging','Stage original Ubuntu failures with completed source-bound groups')
    head=git('rev-parse','HEAD').decode().strip();commit=git('commit-tree',git('rev-parse',stage+'^{tree}').decode().strip(),'-p',parent,'-p',head,'-m','Retain original failed Ubuntu executable transfer and completed unchanged pond groups').decode().strip()
    actual=git('cat-file','blob',commit+':'+prefix+'RAW/ENERGY17_PORTABILITY_RECOVERY01.zip');assert actual==body
    with zipfile.ZipFile(io.BytesIO(actual)) as z:
        assert z.testzip() is None
        for n,pin in mf['files'].items():assert H(z.read(n))==pin['sha256']
    git('update-ref',ref,commit,parent);result=dict(data_commit=commit,**custody);(audit/'PORTABILITY_RECOVERY01_RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps(result));return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);a=p.parse_args();retain(a.work.resolve())
