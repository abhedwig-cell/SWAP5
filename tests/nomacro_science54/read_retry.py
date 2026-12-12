"""Fresh independent local retry comparison; no model/compilation or old owner."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import subprocess
from read import assess

ROOT = Path(__file__).resolve().parents[2]
H = lambda b: hashlib.sha256(b).hexdigest()


def main(directory, output):
    assert not subprocess.check_output(['git','status','--porcelain'],cwd=ROOT)
    actual = subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip()
    build = json.loads((directory/'BUILD.json').read_bytes())
    result = json.loads((directory/'RESULT.json').read_bytes())
    assert build['retry_observation_selected'] is True
    assert build['observed_head_reuse']['wrapper_change_only'] == 'inverse-exact retry/clean-reference caller extension only'
    assert [r['label'] for r in build['executions']] == ['compile-newton_wrapper','link','component']
    assert all(r['exit_code']==0 for r in build['executions'])
    assert H((directory/'micro-oxygen-refusal.exe').read_bytes()) == result['executable_sha256']
    names = ('accepted-origin','dirty-trial','original-refusal','caller-restored','root-revalidated',
             'revalidated-retry','clean-direct-origin','clean-direct-result')
    blobs = {k:(directory/'case'/(k+'.bin')).read_bytes() for k in names}
    for k,b in blobs.items():
        assert len(b)==3928
        assert result['snapshots'][k] == dict(bytes=len(b),sha256=H(b))
    changes = assess({k:blobs[k] for k in names[:5]},result)
    assert blobs['clean-direct-origin'] == blobs['accepted-origin']
    assert blobs['revalidated-retry'] == blobs['clean-direct-result']
    assert blobs['revalidated-retry'] != blobs['accepted-origin']
    marker = (directory/'case/actual-retry.txt').read_text().split()
    assert marker[0]=='F' and 1<=int(marker[1])<=30 and float(marker[2]) == .01/3 and int(marker[3])==30
    # A dirty failed image cannot stand in for the successful clean result.
    assert blobs['original-refusal'] != blobs['clean-direct-result']
    n = 34
    origin = struct.unpack_from('<490d',blobs['accepted-origin'],8)
    final = struct.unpack_from('<490d',blobs['clean-direct-result'],8)
    report = dict(status='INDEPENDENT_LOCAL_ORIGINAL_MICRO_OXYGEN_REVALIDATION_AND_CLEAN_DIRECT_RETRY_PASS',
        actual_reader_source=actual,actual_reader_sha256=H(Path(__file__).read_bytes()),
        actual_build_source=build['actual_binary_source'],original_BUILD_sha256=H((directory/'BUILD.json').read_bytes()),
        actual_original_refusal=True,original_timestep_decrease_factor=3,actual_retry_dt_day=marker[2],
        original_maxit_restored=30,successful_original_HeadCalc_calls=2,
        full_observed_origin_native_bytes_exact=True,retry_and_clean_direct_native_bytes_exact=True,
        observed_bytes_per_image=3928,observed_components=490,
        successful_maximum_head_change_cm=max(abs(a-b)for a,b in zip(origin[:n],final[:n])),
        original_trial_component_changes=changes,
        false_claim_control='Original failed trial cannot substitute for successful direct result',
        public_guard_qualified=False,all_private_cache_and_descriptor_state_observed=False,
        native_four_contexts_qualified=False,full_model_interval_qualified=False,
        original_B1_numerical_defect_established=False,whole_SWAP_energy_qualified=False,
        historical_scientific_equivalence='NOT_QUALIFIED',
        compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
    output.write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print(json.dumps({k:v for k,v in report.items()if k!='original_trial_component_changes'}))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--directory',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();main(a.directory,a.output)
