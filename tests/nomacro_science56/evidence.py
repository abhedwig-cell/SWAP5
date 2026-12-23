"""Read exact retained native evidence and current semantic dependencies only."""
import hashlib,io,json,subprocess,zipfile
from decimal import Decimal as D
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
DATA='4db053a5ae5dbc61d986536d9e9e6534a0c86c96';PATH='integration/nomacro-science56/RAW/SCIENCE56_NATIVE_INDEPENDENT_QUALIFICATION_V1.zip';SHA='e5583081111bd5bde4173804e0b5e5c41470e2842ef63364fda2a5f7283af326'
SCI='b61005482e45694e37757a5ae1de9d8634c55e11';READER='85605f691f85b7a2724e5cb0797fd685fe71961e'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
def archive(data,path,sha):
    body=git('show',data+':'+path);assert H(body)==sha
    z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip()is None;mf=json.loads(z.read('MANIFEST.json'))
    for name,pin in mf['files'].items():
        b=z.read(pin.get('member',name));assert len(b)==pin['bytes']and H(b)==pin['sha256']
    return z,mf

def native_science():
    z,mf=archive(DATA,PATH,SHA);r=json.loads(z.read('INDEPENDENT_NATIVE_V1.json'))
    assert mf['original_scientific_actor']==r['original_scientific_actor']==SCI and mf['actual_independent_reader']==r['actual_reader_source']==READER
    assert mf['native_four_contexts_qualified']and r['status']=='INDEPENDENT_NATIVE_FOUR_FULL_WATER_AND_CALORIC_RECEIPT_INTERFACE_PASS'
    assert r['original_run_id']==48563336004 and r['actual_component_processes']==56 and r['actual_binding_calls']==168 and r['actual_compile_link_commands']==4
    assert r['all_four_native_input_snapshots_exact']and r['all_original_HTTP_members_crc_and_sha_read']and not r['whole_SWAP_energy_qualified']
    assert z.read('actual_reader.py')==git('show',READER+':tests/nomacro_science56/read_native.py')==git('show','HEAD:tests/nomacro_science56/read_native.py')
    for role,actor in(('actual_reader.commit',READER),('actual_scientific_actor.commit',SCI)):assert z.read(role)==git('cat-file','commit',actor)
    metadata={'integration/nomacro-science56/STATUS.json','integration/nomacro-science56/RECOVERY.json'}
    deps=r['source_dependency_sha256']
    for name,pin in deps.items():
        assert H(git('show',SCI+':'+name))==pin
        if name not in metadata:assert git('show','HEAD:'+name)==git('show',SCI+':'+name),('Changed qualified native dependency',name)
    raw,m=archive(r['raw_data'],r['raw_path'],r['raw_sha256']);apis=json.loads(raw.read('ORIGINAL_ARTIFACTS_API.json'));assert len(apis)==4
    compilers=set();reports=[]
    expected={'liquid-redistribution':0,'prescribed-caloric-freezing':0,'opposite-local-water-errors':5605,'stale-interval':5602,'wrong-context':5602,'wrong-generation':5602,'unknown-phase-inventory':5601,'liquid-only-water-convention':5603,'unknown-active-donor':5604,'opposite-local-heat-errors':5604,'extra-throughflow':5606,'extra-cancelling-gross-sources':5606,'unknown-hydraulic-ports':5601,'stacked-endpoint-tolerances':5607}
    for v in r['variants']:
        a=next(a for a in apis if a['id']==v['original_HTTP_id']);body=raw.read('original-http/'+str(a['id'])+'.zip')
        assert len(body)==a['size_in_bytes']==v['original_HTTP_bytes']and H(body)==a['digest'][7:]==v['original_HTTP_sha256']
        zz=zipfile.ZipFile(io.BytesIO(body));assert zz.testzip()is None and set(zz.namelist())==set(v['original_members'])
        for name,pin in v['original_members'].items():
            b=zz.read(name);assert len(b)==pin['bytes']and H(b)==pin['sha256']
        assert {c['name']:c['status']for c in v['contexts']}==expected
        assert all(c['input_bytes_unchanged']and c['clean_same_process_retry_exact']for c in v['contexts'])
        for c in v['contexts']:
            if c['status']==0:
                assert max(map(D,c['binding_maxima_kg_m2']))<=D.from_float(1e-12)
                assert D(c['maximum_caloric_mass_residual_kg_m2'])<=D.from_float(1e-12)and D(c['maximum_caloric_energy_residual_J_m2'])<=D.from_float(1e-5)
        compilers.add((v['compiler_sha256'],v['optimization']));reports.append(dict(original_HTTP_id=a['id'],original_HTTP_sha256=v['original_HTTP_sha256'],compiler_sha256=v['compiler_sha256'],optimization=v['optimization']))
    assert compilers=={(c,o)for c in('863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e')for o in('O0','O2')}
    return dict(status='ORIGINAL_NATIVE4_FULL_WATER_PORT_BINDING_AND_CALORIC_RECEIPT_QUALIFIED',actual_scientific_actor=SCI,original_run_id=48563336004,actual_independent_reader=READER,compact_data=DATA,compact_sha256=SHA,original_HTTP_data=r['raw_data'],original_reports=reports,semantic_dependencies=len(deps)-len(metadata),old_closed_owner_executed=False,new_models=0,whole_SWAP_energy_qualified=False,actual_soil_phase_state_producer_qualified=False,soil_freezing_curve_qualified=False)
