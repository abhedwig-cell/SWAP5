"""Compact immutable native custody and exact semantic source identities for CI."""
import argparse,hashlib,io,json,os,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy51.source import check,git,tree,BASE
from tests.nomacro_energy51.read_http import SCI,RUN
H=lambda b:hashlib.sha256(b).hexdigest();ENC=lambda o:(json.dumps(o,indent=2)+chr(10)).encode()
PATH='integration/nomacro-energy51/AUDIT/ENERGY51_SCIENCE_CLOSURE_V1.zip';REF='refs/heads/codex/nomacro-energy51-science-closure-data'
def retain(http,raw_pack,output):
    scope=check();actor=scope['actual_source'];assert not output.exists();output.mkdir()
    custody=json.loads((http/'NATIVE_RAW_CUSTODY_V1.json').read_bytes());raw=custody['data_commit'];ib=git('cat-file','blob',raw+':'+custody['index_path']);index=json.loads(ib);assert index['sha256']==custody['sha256']and index['bytes']==custody['bytes']and custody['all_actual_original_HTTP_members_crc_sha_read_back']
    rawtree=tree(raw);parts={p['path']:dict(git_entry=rawtree[p['path']],bytes=p['bytes'],sha256=p['sha256'])for p in index['parts']};assert len(parts)==custody['parts']
    body=(raw_pack/'ENERGY51_NATIVE_RAW_V1.zip').read_bytes();assert H(body)==index['sha256']
    with zipfile.ZipFile(io.BytesIO(body))as z:mf=json.loads(z.read('MANIFEST.json'))
    assert mf['original_scientific_actor']==SCI and mf['original_run_id']==RUN and mf['actual_storage_source']==custody['actual_storage_source']
    old,science,current=tree(BASE),tree(SCI),tree('HEAD');deps={}
    for path,row in science.items():
        if path in old:continue
        if path.startswith('integration/nomacro-energy51/')and path!='integration/nomacro-energy51/CONTRACT.md':continue
        assert path in['src/process/mod_partial_phase_soil51.f90','.github/workflows/nomacro-energy51.yml']or path.startswith(('tests/nomacro_energy51/','app/soil_energy51/','integration/nomacro-energy51/'))
        assert current[path]==row;deps[path]=dict(git_entry=row,original_actor=SCI)
    readers=sorted(mf['actual_independent_readers']);assert len(readers)==1
    for path in['tests/nomacro_energy51/read_http.py','tests/nomacro_energy51/FIRST_HTTP_HIDDEN_WORKFLOW_REFUSAL_V1.json']:
        row=tree(readers[0])[path];assert current[path]==row;deps[path]=dict(git_entry=row,original_actor=readers[0])
    api=(http/'API.json').read_bytes();closure=(http/'NATIVE4_CLOSURE_V1.json').read_bytes();cq=json.loads(closure);assert cq['native_four_contexts_qualified']and cq['scientific_actor']==SCI
    files={'RAW_CUSTODY_RESULT.json':ENC(custody),'RAW_MANIFEST.json':ENC(mf),'RAW_PART_GIT_IDENTITIES.json':ENC(parts),'raw-index/NATIVE.json':ib,'SCIENTIFIC_DEPENDENCIES.json':ENC(deps),'native-main/API.json':api,'NATIVE4_CLOSURE.json':closure};reports=[]
    for a in json.loads(api)['artifacts']:
        aid=a['id'];root=http/f'read-{aid}-v2';rb=(root/'RESULT.json').read_bytes();r=json.loads(rb);assert r['actual_reader_source']in readers and r['original_scientific_actor']==SCI and r['original_archive_sha256']==a['digest'][7:]
        for name in['RESULT.json','MEMBERS.json','OMITTED_HTTP_GIT_SOURCE.json']:files[f'http-read/{aid}/'+name]=(root/name).read_bytes()
        reports.append(dict(artifact_id=aid,reader=r['actual_reader_source'],report_sha256=H(rb)))
    for reader in readers:
        files['executed-reader/'+reader+'/read_http.py']=git('cat-file','blob',reader+':tests/nomacro_energy51/read_http.py')
    summary=dict(schema='E51_COMPACT_NATIVE_SCIENCE_CLOSURE_V1',scientific_actor=SCI,original_run_id=RUN,actual_independent_readers=readers,actual_raw_storage_source=custody['actual_storage_source'],raw_data_commit=raw,raw_data_tree=git('rev-parse',raw+'^{tree}').decode().strip(),raw_parts=len(parts),raw_index=dict(path=custody['index_path'],git_entry=rawtree[custody['index_path']],bytes=len(ib),sha256=H(ib),zip_bytes=index['bytes'],zip_sha256=index['sha256']),original_read_reports=reports,semantic_source_dependencies=len(deps),local_actual_water_data='d7a6513025bf177bb14ce2bcef4fb6c55919fe82',first_hidden_workflow_HTTP_refusal_preserved=True,omitted_workflow_exact_Git_bytes_preserved_separately=True,all_raw_actual_Git_and_original_nested_HTTP_CRC_member_SHA_previously_read_back=True,original_B1_and_default_literal=True,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
    files['CLOSURE.json']=ENC(summary);manifest=dict(schema='E51_COMPACT_SCIENCE_CUSTODY_V1',actual_storage_source=actor,files={n:dict(bytes=len(b),sha256=H(b))for n,b in files.items()});files['MANIFEST.json']=ENC(manifest);buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9)as z:
        for name,b in sorted(files.items()):z.writestr(name,b)
    blob=buf.getvalue();(output/'ENERGY51_SCIENCE_CLOSURE_V1.zip').write_bytes(blob)
    env={**os.environ,'GIT_INDEX_FILE':str(output/'git-index')}
    def command(*a,input=None):return subprocess.check_output(['git',*a],cwd=ROOT,env=env,input=input)
    command('read-tree','--empty');oid=command('hash-object','-w','--stdin',input=blob).decode().strip();command('update-index','--add','--cacheinfo','100644,'+oid+','+PATH);t=command('write-tree').decode().strip();commit=command('commit-tree',t,'-p',actor,'-p',raw,input=b'Retain compact actual E51 native4 custody and exact semantic dependencies without replay\n').decode().strip();actual=git('cat-file','blob',commit+':'+PATH);assert actual==blob
    with zipfile.ZipFile(io.BytesIO(actual))as z:
        assert z.testzip()is None
        for name,b in files.items():assert z.read(name)==b
    assert git('rev-parse','HEAD').decode().strip()==actor;command('update-ref',REF,commit)
    result=dict(status='ALL_ACTUAL_COMPACT_GIT_CRC_MEMBER_SHA_VERIFIED',data_commit=commit,ref=REF,path=PATH,sha256=H(blob),bytes=len(blob),actual_storage_source=actor,raw_data_commit=raw,raw_parts=len(parts),semantic_source_dependencies=len(deps),actual_independent_readers=readers,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
    (output/'CUSTODY.json').write_bytes(ENC(result));(http/'SCIENCE_CLOSURE_CUSTODY_V1.json').write_bytes(ENC(result));print(result);return result
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in['http','raw-pack','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
    a=p.parse_args();retain(a.http,a.raw_pack,a.output)
