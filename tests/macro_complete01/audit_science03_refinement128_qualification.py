"""Private sufficient proof: boundary guards, real recovery and own trajectory."""
import json,zlib
from pathlib import Path
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
from audit_science03_time_refine import inventory
ROOT=PREVIOUS.parent;RAW=ROOT/'refinement128-recovery'
def load(p):return json.loads(Path(p).read_text())
def rows(t,label):return [l.split() for l in t['stdout'].splitlines() if l.lstrip().startswith(label)]
def tree(folder):return {p.relative_to(folder).as_posix():sha(p) for p in folder.rglob('*.bin')}
def run():
    profiles={}
    for opt in ('O0','O2'):
        r=load(RAW/(opt+'-result.json'));g=load(ROOT/'refinement128-guards'/(opt+'-result.json'))
        ref=load(ROOT/'refinement128-reference'/(opt+'-result.json'));old_ref=load(ROOT/'arrival15-runtime'/(opt+'-result.json'))
        trajectory=load(ROOT/'refinement128-private-trajectory'/(opt+'-result.json'));original=load(ROOT/'refinement128'/(opt+'-result.json'))
        for t in [*r['runs'].values(),g['trial'],*ref['runs'].values()]:assert t['seconds']<20 and t['returncode']==0
        guards=rows(g['trial'],'REFINE128_CERT_GUARD');assert len(guards)==14
        assert [int(t[1]) for t in guards if t[2]=='T']==[1,10]
        assert all(t[2]=='F' and float(t[4])==-1 for t in guards if int(t[1]) not in (1,10))
        assert guards[7][-2:]==['2','2'] and guards[12][-2:]==['1','2']
        retry=rows(r['runs']['retry-reject-retry'],'FMR_SOURCE');assert len(retry)==2
        assert all(t[1:4]==['18213','8','work-limit'] for t in retry)
        assert all(t[4:7]==['F','F','F'] for t in rows(r['runs']['retry-reject-retry'],'REFINE_ADMISSION'))
        for mode in ('direct','cold'):assert rows(r['runs']['retry-'+mode],'FMR_SOURCE')==retry[-1:]
        assert r['retry_owner_sha256']==original['refused_owner_sha256']
        assert r['own18_sha256']=='5853931fb57c1d0ae72c4aadab6dd904508454e537937a733cec27554a16511c'
        assert r['own19_sha256']!=r['own18_sha256']
        assert tree(Path(ref['folder']))==tree(Path(old_ref['folder'])),'incumbent native reference changed'
        assert trajectory['final_sha256'] is None
        for mode,t in trajectory['runs'].items():
            assert t['seconds']<20 and t['returncode']!=0 and not t.get('timed_out')
            assert rows(t,'FMR_SOURCE')[-1][1:4]==['20001','8','work-limit']
            assert len(rows(t,'ARRIVAL_FMR_STATE'))==(20 if mode=='write' else 19)
        folder=Path(trajectory['folder']);before=Path(original['folder'])
        for i in range(1,18):assert (folder/'write'/f'step{i:03d}.bin').read_bytes()==(before/'write'/f'step{i:03d}.bin').read_bytes()
        assert sha(folder/'write/step018.bin')==r['own18_sha256']
        assert sha(folder/'write/step019.bin')==r['own19_sha256']
        assert (folder/'write/refusal-owner.bin').read_bytes()==(folder/'write/step020.bin').read_bytes()
        native=tree(folder);recovery=tree(Path(r['folder']))
        for p in folder.rglob('*.bin'):
            data=p.read_bytes();assert zlib.crc32(data[:-4])==int.from_bytes(data[-4:],'little')
        profiles[opt]=dict(guards=guards,recovery_native=recovery,incumbent_native=tree(Path(ref['folder'])),trajectory_native=native,
            retry_native_sha256=r['retry_owner_sha256'],own18_sha256=r['own18_sha256'],own19_sha256=r['own19_sha256'],
            trajectory20_sha256=trajectory['refused_owner_sha256'],trajectory_inventory=inventory(list(trajectory['runs'].values())),
            recovery_source_lines={k:rows(v,'FMR_SOURCE') for k,v in r['runs'].items()})
    assert profiles['O0']==profiles['O2']
    result=dict(status='PRIVATE_UNIFORM_OLD_DARCY_CERTIFICATE_GUARDS_RECOVERY_RESTART_REFERENCE_PASS_128_REFUSES21',profiles=profiles,
        proof='14verbatim-helper cases:2strictpositives and12negatives include unsupportedfirstgrowingpositive-seed, invalid clock allowance, weakDarcy, alpha0, nonpositiveoldage, actual exhaustedbudget, exact/near threshold, quietNaNDcoef and terminalzero deficit. Negative proofs publish no margin/oldDarcyflag; typed original candidate unchanged. Current source/clock/helper arithmetic and frozen-rule proof remain conditional, not formalIEEE.',
        recovery='Cap18212real active18refusal reports18213after8sources. Sameworkspacehalf retry, separate directhalf and own-refusal-filecoldhalf all identically refuse18213and preserve complete accepted17owner/no candidate. This is a genuine negative smallerretry result, not an acceptedretry. At original20000, own18commit/19continuation and new-process own18native19commit are fullnative exact.',
        reference='Every actual incumbentS7/no-macro/own15 and16default/16policy2/32policy2/64policy2direct-coldnative file is byteexact. Private128preserves all17original accepted owners, reproduces isolated18and19, accepts20then genuinelyrefuses21at20001. Direct/ownfirststepcold/O0/O2exact; no128endpoint or convergenceclaim.',
        decision='The source-law-preserving sufficient oldzeroexcess proof is qualified for minimal production integration with exact incumbent/selectedprefix equivalence. The new128workfrontier remains open and must be diagnosed from the same original accepted20owner. No widercampaign, cap/tolerance/default/physics raises or fieldperiods.',
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
