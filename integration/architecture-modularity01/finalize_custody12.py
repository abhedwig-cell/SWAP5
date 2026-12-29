"""Bind retained original scientific and CI bytes, including text decoding."""
import hashlib, json, subprocess, zipfile
from pathlib import Path
P=Path(__file__).resolve().parent
R=P.parents[1]
C='7b72249fbe555ad31216d24123166cd4d71791c8'
H=lambda b:hashlib.sha256(b).hexdigest()

def main():
    out=P/'FINAL_CI_CUSTODY12.json'
    paths=set(subprocess.check_output(['git','diff','--name-only',C],cwd=R,text=True).splitlines())
    paths.update(subprocess.check_output(['git','ls-files','--others','--exclude-standard'],cwd=R,text=True).splitlines())
    paths.update('integration/architecture-modularity01/'+n for n in json.loads((P/'SOURCE_AND_RAW_CUSTODY12.json').read_text())['actual_binary_parts'])
    records={}
    for path in sorted(paths):
        target=R/path
        assert target.parent==P, path
        if target==out:continue
        b=target.read_bytes()
        if target.suffix=='.zip':
            with zipfile.ZipFile(target) as z:assert z.testzip() is None,path
            canonical=b;recipe='Exact binary bytes; no text decoding.'
        else:
            assert target.suffix in ('.md','.json','.py','.f90','.csv'),path
            canonical=b.replace(b'\r\n',b'\n');recipe='Git stores LF; replace LF with CRLF only when recovering the recorded Windows working-text SHA. Binary scientific/API bytes remain in ZIPs.'
        records[path]=dict(working_sha256=H(b),working_bytes=len(b),git_lf_sha256=H(canonical),expected_git_blob=hashlib.sha1(b'blob '+str(len(canonical)).encode()+b'\0'+canonical).hexdigest(),decoding=recipe)
    terminal=json.loads((P/'CI_M10_AGGREGATE_TERMINAL_RECEIPT.json').read_text())
    assert len(terminal['runs'])==146 and all(x['status']=='completed' for x in terminal['runs'])
    required=(49806777843,49806777021,49806778285,49806773099,49806773901,49806773853)
    assert all(next(x for x in terminal['runs'] if x['id']==rid)['conclusion']=='success' for rid in required)
    assert not [x for x in terminal['runs'] if x['conclusion']=='failure']
    for n in ('CI12_CANDIDATE_RECEIPT.json','CI12_RC1_QUALIFIED_RECEIPT.json','CI_M10_PUSH_RECEIPT.json','CI_M10_RC1_RECEIPT.json','CI_M10_AGGREGATE_RECEIPT.json'):
        receipt=json.loads((P/n).read_text());archive=receipt['logs_archive'];assert H((P/archive['path']).read_bytes())==archive['sha256']
        for item in receipt['artifacts']:assert H((P/item['path']).read_bytes())==item['sha256']
    for n in ('CI12_CANDIDATE_ANNUAL_RECEIPT.json','CI_M10_ANNUAL_RECEIPT.json','CI_M10_SOURCE_RECEIPT.json','CI_M10_AGGREGATE_RC1_RECEIPT.json'):
        receipt=json.loads((P/n).read_text())
        for item in receipt['artifacts']:
            digest=hashlib.sha256();length=0
            for part in item['parts']:
                path=P/part['path'];assert H(path.read_bytes())==part['sha256']
                with zipfile.ZipFile(path) as z:body=z.read('payload.bin')
                assert H(body)==part['payload_sha256'];digest.update(body);length+=len(body)
            assert digest.hexdigest()==item['original_sha256'] and length==item['original_bytes']
            assert item['descriptor']['digest']=='sha256:'+digest.hexdigest()
    result=dict(candidate=C,canonical='294fa484ca21173b79f259289604343f13840763',actual_original_bytes=records,
        all_146_aggregate_roles_terminal=True,all_selected_postmerge_success=True,actual_failed_aggregate_roles=[],
        archive_reconstruction='All original API ZIP descriptors/digests match concatenated payloads in recorded order. No regeneration substituted for scientific evidence.',
        prior_scientific_raw_custody='SOURCE_AND_RAW_CUSTODY12.json; RETAINED_RAW_VERIFICATION12.json; MACRO12_RAW.json; MACRO12_O2_RAW.json',
        actual_scientific_actors='Windows8cf and Linux207 run49794749059, inherited only under literal declared execution closure. Actual postmerge private10/annual11 synthetic tree separately verified.',
        no_release_or_tag=True)
    out.write_text(json.dumps(result,indent=2)+'\n')
    print('Verified',len(records),'retained bodies; all original artifact ZIP digests and146 terminal roles')

if __name__=='__main__':main()
