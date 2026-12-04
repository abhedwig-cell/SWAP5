"""Bind fresh native history/prefix gates to the persisted implementation."""
import json,subprocess
from pathlib import Path
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent

def run():
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip()
    assert head.startswith('53d5731150')
    records={};sources={}
    for folder in ('reversal-history','reversal-prefix-native'):
        rows={}
        for opt in ('O0','O2'):
            p=ROOT/folder/f'{opt}-result.json';r=json.loads(p.read_text());rows[opt]=dict(record=str(p),sha256=sha(p),stdout=r['trial']['stdout'])
            for s in r['sources']:
                path=s['original_source'];data=subprocess.check_output(['git','show',head+':'+path],cwd=REPO)
                assert Path(s['source']).read_bytes().replace(b'\r\n',b'\n')==data.replace(b'\r\n',b'\n')
                sources[path]=s['source_sha256']
            before='O0-002' if opt=='O0' else ('O2-002' if folder=='reversal-history' else 'O2-001')
            baseline=json.loads((ROOT/folder/before/'result.json').read_text())
            assert baseline['trial']['stdout']==r['trial']['stdout']==r['cold']['stdout']
            assert baseline['input_sha256']==r['input_sha256'] and baseline['negative_sha256']==r['negative_sha256']
        assert rows['O0']['stdout']==rows['O2']['stdout'];records[folder]=rows
    result=dict(status='PERSISTED_NATIVE_HISTORY_AND_PREFIX_POSTIMAGE_PASS',implementation=head,records=records,actual_source_hashes=sources,
        checks='Fresh O0/O2 source/object/executable closure, actual source equals Git postimage modulo CRLF, exact original/native word roundtrips and non-timing outputs equal precursor gates. Each actual selected executable/oracle route under20seconds.',
        native_selected_prefix_integrated=True,all_node_prefix_qualified=False,native_reference_published=False,production_changed=False,original_periods_launched=0,full_macro_goal_achieved=False)
    (ROOT/'reversal-prefix-native/postimage.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'],head)
if __name__=='__main__':run()
