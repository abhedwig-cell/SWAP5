"""Reuse accepted E07 arithmetic only after reading its actual source/raw bytes."""
import argparse,hashlib,io,json,pathlib,re,sys,tarfile,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy51.source import check,git
H=lambda b:hashlib.sha256(b).hexdigest()
DATA='fffd066361d6cd2621e82354d119f16c286803f3'
ARCHIVE='integration/nomacro-science07/SCIENCE07_ORIGINAL_LOCAL_RESIDUAL_ENERGY_AND_INTERNAL_REFUSAL_RAW_V1.zip'
def read(provider,output):
    scope=check();raw=git('cat-file','blob',DATA+':'+ARCHIVE)
    assert H(raw)=='0bc7e5819bdbdc1cba68cd11abecc2b85ac9f9c4c30e084ee35a53849aba460d'
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        members={n:H(z.read(n)) for n in z.namelist() if not n.endswith('/')}
        report_bytes=z.read('reports/SCIENCE07_RETAINED_ENERGY_AND_LOCAL_ACCOUNTING_V2.json')
        old=json.loads(report_bytes)
        assert z.read('methods/energy_reuse.py').replace(b'\r\n',b'\n')==git('cat-file','blob',old['actual_source']+':tests/nomacro_science07/energy_reuse.py')
    original=(provider/'build/swap-selected/temperature.f90').read_bytes()
    assert H(original)==old['original_temperature_sha256']=='92c39d296f41a60cfe3b66f8d1886ea938a53b4e0ea49e7ae1a23dd9680bd338'
    assert H((provider/'distribution/SWAP_4.3.1/tools/SWAP/source/SWAP.ZIP').read_bytes())=='1a2d798994c2990b397f9349317e3a26f40662fbcff55c9ea484dd638af45151'
    contexts=[]
    for path in sorted({c['archive'] for c in old['contexts']}):
        body=git('cat-file','blob','HEAD:'+path)
        with tarfile.open(fileobj=io.BytesIO(body),mode='r:xz') as tar:
            for c in [c for c in old['contexts'] if c['archive']==path]:
                assert H(body)==c['archive_sha256']
                src=tar.extractfile('phase-0/'+c['case']+'/temperature.f90').read()
                stripped=re.sub(r'! BEGIN (?:HEAT|CARRIER) OBSERVATION\n.*?! END (?:HEAT|CARRIER) OBSERVATION\n','',src.decode('cp1252').replace('\r\n','\n'),flags=re.S).encode('cp1252')
                assert stripped==original.replace(b'\r\n',b'\n') and H(src)==c['observed_temperature_source_sha256']
                for field in ['heat','carrier']:
                    assert H(tar.extractfile(c[field+'_member']).read())==c[field+'_member_sha256']
                assert c['original_temperature_operations_exact'] and not c['full_energy_balance_complete']
                contexts.append(dict(host=c['host'],case=c['case'],source_and_observations_exact=True,inherited_original_reader=old['actual_source'],inherited_arithmetic=c))
    assert len(contexts)==8
    result=dict(status='ORIGINAL_B1_EIGHT_CONTEXTS_ACTUAL_SOURCE_AND_RAW_IDENTITY_PASS_UNCHANGED_ARITHMETIC_REUSED',actual_reader_source=scope['actual_source'],source_scope=scope,accepted_data=DATA,archive=ARCHIVE,archive_sha256=H(raw),all_members_crc_read=True,member_sha256=members,accepted_report_sha256=H(report_bytes),accepted_report_actual_reader=old['actual_source'],original_temperature_sha256=H(original),contexts=contexts,actual_original_B1_numerical_defect_established=False,composition_counterfactual_is_not_actual_complete_energy_error=True,missing_external_donors_in_historical_data_remain_unknown=True,original_B1_default_unchanged=True,compiler_executions=0,model_executions=0,arithmetic_reexecutions=0,old_closed_owners_executed=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
    output.write_text(json.dumps(result,indent=2)+chr(10));print(result['status']);return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--provider',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();read(a.provider,a.output)
