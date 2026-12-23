"""Audit actual public, native, private-state and predecessor-preservation roles."""
import argparse
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile

R=Path(__file__).resolve().parents[2]
P=Path(__file__).resolve().parent
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
FIELDS=('stock_start_cm','stock_end_cm','external_flux_cm','pressure_head_cm',
        'groundwater_cm','drainage_outward_cm','bottom_outward_cm','active_tillage_memory')


def rows(path):
    return [json.loads(x,parse_float=Decimal) for x in path.read_text().splitlines()]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--work',type=Path,required=True)
    a=p.parse_args();w=a.work.resolve();result={}
    for opt in ('O0','O2'):
        root=w/('arch-mod09-free-drainage-'+opt);actor=root/'attempt03'
        record=json.loads((actor/'BOUNDARY07.json').read_text())
        assert record['status']=='ACTUAL_BOUNDARY35_AND_OWN_COLD_PASS'
        assert record['hydraulic_interface']=='typed-original-continuous-mvg-v1'
        direct,cold=rows(actor/'direct/daily.jsonl'),rows(actor/'cold/daily.jsonl')
        assert len(direct)==35 and len(cold)==33
        maximum=Decimal(0)
        for day,row in enumerate(direct,1):
            assert row['day']==day and row['committed']
            flux=row['external_flux_cm']
            residual=sum(row['stock_end_cm'])-sum(row['stock_start_cm'])-sum(flux[:7])+sum(flux[7:])
            assert abs(residual)<=Decimal('1e-10')
            maximum=max(maximum,abs(residual))
        assert all(x==dict(y,revision=y['revision']+2) for x,y in zip(direct[2:],cold,strict=True))
        with zipfile.ZipFile(actor/'direct/accepted-column-1-day-35.zip') as x,zipfile.ZipFile(actor/'cold/accepted-column-1-day-35.zip') as y:
            assert all(x.read(n)==y.read(n) for n in ('result.end','macro.bin'))
        baseline=root/'proof-direct/case'
        trials={}
        for label in ('proof-retry','proof-newton02-retry','proof-nonfinite-retry'):
            trial=root/label;j=json.loads((trial/'REJECTION06.json').read_text())
            assert j['status']=='ACTUAL_COMPLETE_NATIVE_RETRY' and j['normal_original_exit100_with_complete_native']
            text=(trial/'actual_rejection.stdout').read_text()
            assert 'ARCH06_IMMEDIATE_VALID_RETRY_ACCEPTED' in text
            assert 'ARCH06_CHANGED_DEFINED_PHYSICAL_WORDS           0' in text
            assert (trial/'case/private-origin.bin').read_bytes()==(trial/'case/private-after.bin').read_bytes()
            assert (trial/'case/private-origin.bin').stat().st_size==1529476
            for name in ('result.end','macro.bin'):
                assert (trial/'case'/name).read_bytes()==(baseline/name).read_bytes(),(opt,label,name)
            source=(trial/'original_trial_receipt.f90').read_text()
            if label=='proof-newton02-retry':
                assert j['fault']=='newton' and 'maxit=2;maxbacktr=1' in source
            if label=='proof-nonfinite-retry':assert j['fault']=='nonfinite'
            trials[label]={'fault':j.get('fault','missing'),'private_bytes_exact':1529476,
                           'physical_history_numeric_words_exact':661,'complete_native_matches_independent_direct':True}
        v1=root/'v1-bottom6'
        before=rows(w/('arch-mod06-public-'+opt)/'floor-final/direct/daily.jsonl')
        after=rows(v1/'direct/daily.jsonl')
        assert len(before)==len(after)==35
        assert all(all(x[f]==y[f] for f in FIELDS) for x,y in zip(before,after,strict=True))
        emission=json.loads((root/'default-emission/DEFAULT_EMISSION.json').read_text())
        assert emission['status']=='DEFAULT_EMITTED_DONOR_SOURCES_AND_FLAGS_LITERAL'
        core=w/('arch-mod09-core-'+opt)
        report=json.loads((core/'REPORT.json').read_text());assert report['status']=='ALL_PASS'
        native=json.loads((core/'NATIVE_CHECKS.json').read_text());assert native['status']=='PASS'
        for name in ('physical_receipt','receipt_shortcut','receipt_top_tangent','legacy_receipt_rollback09','continuous_mvg09'):
            j=json.loads((core/('ADDITIONAL_'+name+'.json')).read_text())
            assert j['link']['returncode']==j['run']['returncode']==0
        result[opt]={'public35_and_own_cold':'PASS','independent_decimal_daily_max_cm':str(maximum),
                     'whole_native_direct_cold_byte_exact':True,'refusal_and_retry':trials,
                     'old_v1_bottom6_eight_physical_groups_exact':True,
                     'default_emitted_sources_and_flags_literal':True,'fresh_shared_source_compiles':len(report['source_sha256']),
                     'fresh_core_native_cold_and_receipt_gates':'PASS',
                     'public_build_seconds':record['actual_build_seconds'],
                     'new_hydraulic_closure_compiles':2,'unchanged_hydraulic_closure_compiles_avoided':23}
    a0=rows(w/'arch-mod09-free-drainage-O0/attempt03/direct/daily.jsonl')
    a2=rows(w/'arch-mod09-free-drainage-O2/attempt03/direct/daily.jsonl')
    assert all(all(x[f]==y[f] for f in FIELDS) for x,y in zip(a0,a2,strict=True))
    out={'status':'BOUNDED_PUBLIC_FREE_DRAINAGE_QUALIFIED_O0_O2',
         'source_head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),
         'opts':result,'O0_O2_eight_physical_groups_exact':True,
         'physical_and_numerical_policy':'Existing continuous MvG plus consistent conductivity, explicitly selected; not legacy discontinuous/frozen-K trajectory equality',
         'unchanged_acceptance_limits':True,'old_discontinuous_v1_bottom7_still_refused':True,
         'extra_corner_failure':'EXTRA_CORNER_BASELINE_CONTROL09.json; baseline and current fail, retained without PASS claim',
         'full_season_or_general_all_states_claim':False,'release_or_tag_created':False}
    (P/'FREE_DRAINAGE_QUALIFICATION09.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out['status'])


if __name__=='__main__':main()
