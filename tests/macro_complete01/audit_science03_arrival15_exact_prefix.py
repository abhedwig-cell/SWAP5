"""Private representation experiment, actual host/native/inventory progress only."""
import json,zlib
from pathlib import Path
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
from audit_science03_time_refine import inventory
ROOT=PREVIOUS.parent;RAW=ROOT/'arrival15-exact-prefix'
def load(p):return json.loads(Path(p).read_text())
def run():
    profiles={}
    for opt in ('O0','O2'):
        r=load(RAW/(opt+'-result.json'));trial=r['trial']
        assert trial['returncode']==0 and trial['seconds']<20 and r['public_module_bytes_exact']
        assert 'ARRIVAL15_EXACT_ROOT_PHYSICAL_PREFIX            0' in trial['stdout']
        admissions=[l.split() for l in trial['stdout'].splitlines() if l.lstrip().startswith('REFINE_ADMISSION')]
        assert len(admissions)==1 and admissions[0][4:7]==['T','T','T']
        folder=Path(r['folder']);assert not (folder/'refusal-owner.bin').exists()
        before=folder/'step015-before.bin';after=folder/'step015-after.bin'
        assert sha(before)==sha(after)==r['initial_owner_sha256']
        assert r['result_owner_sha256']!=r['initial_owner_sha256']
        files={p.name:sha(p) for p in folder.glob('*.bin')}
        for p in folder.glob('*.bin'):
            data=p.read_bytes();assert zlib.crc32(data[:-4])==int.from_bytes(data[-4:],'little')
        rows=inventory([trial]);assert len(rows)==3 and [v['event'] for v in rows]==[True,True,False]
        # All original guards are executed by the unchanged location/receipt/
        # phase/transaction owners; this is not yet an independent root audit.
        closed=[l.split() for l in trial['stdout'].splitlines() if l.lstrip().startswith('ARRIVAL_FMR_CLOSED') and l.split()[1]=='1']
        assert len(closed)==1 and float(closed[0][4])==1.0000066814934623
        profiles[opt]=dict(native_files=files,inventory=rows,closed_epoch=closed[0][1:],source_result_lines=[l for l in trial['stdout'].splitlines() if l.lstrip().startswith(('REFINE_ADMISSION','FMR_SOURCE','FMR_TRIAL'))])
    assert profiles['O0']==profiles['O2']
    result=dict(status='PRIVATE_EXACT_POSITIVE_ROOT_PREFIX_STEP15_HOST_COMMIT_AND_INVENTORY_PROGRESS_PASS',profiles=profiles,
        scope='Private capability experiment only: skip polynomial compression when the opaque prefix is already ready, retain every positive root and its original exact-root error allowances, construct all original physical birth/reference/slope plans, and pay every actual point/mean/source operation. Young interval enabled only for policy2 wholepositive branch. Production arrival source unchanged.',
        negative='First O0/O2compiler attempts correctly stopped on changed public module bytes after removing the last complete_material_age_cache reference; NOmodel/executable linked. Keeping the original nonready-cache completion branch retains the actual module dependency and byteexact public module files; second compilation/run admitted. Original failed source/object/module bytes retained.',
        limits='This experiment changes complete-context representation without final explicit numerical-policy dispatch. It does NOT qualify default/reference preservation, actual peakwork, independent adjacent root/source-error/percell proof, active refusal/retry, own15native continuation, global time/grid convergence or field admission. Those gates remain required before integration.',
        next='Qualify an explicit default-preserving policy2 exact-root physical-context completion contract, including all source errors, actual physical work, strict native adjacent root/receipts, adversarial absent-plan/binding/budget cases, true active refusal/retry and own15coldcontinuation. Rebuild the complete dependency closure if a new public optional parameter changes module bytes. No production arrival integration until qualified.',
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])

if __name__=='__main__':run()
