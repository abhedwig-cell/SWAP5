"""Independent actual Windows journals/endpoints and original-reference carry."""
from decimal import Decimal as D,localcontext
from pathlib import Path
import argparse,hashlib,io,json,subprocess,zipfile
from root_mass_reference28_science import native,ledgers,rows
R=Path(__file__).resolve().parents[2]
SHA=lambda b:hashlib.sha256(b).hexdigest()


def audit(local,source_proof,raw):
    """Paths or explicit immutable ZIP member views; never fake working paths."""
    source=json.loads(source_proof.read_text());assert source['status']=='NINE_ACTUAL_DEFAULT_AND_CORRECTED_PRODUCTION_EMISSIONS_EXACT_WITH_GENUINE_PRODUCER_FLAGS_SDK_AND_NATIVE_INVERSE'
    assert len(source['contexts'])==9 and source['compiler_executions']==source['model_executions']==0
    assert SHA(raw)=='8036d6d21cd8ebe41dc20d4ee585855352cdeb42f69a8388233344ec92f2f799'
    original=zipfile.ZipFile(io.BytesIO(raw));result=dict(status='RUNNING',contexts=[],scope='CURRENT_SHORT_PUBLIC_NATIVE_AND_UNCHANGED_CORRECTED_FULL_NUMERICS_INHERITANCE')
    series=[]
    try:
        with localcontext() as ctx:
            ctx.prec=80
            for opt in ['O0','O2']:
                root=local/opt;report=json.loads((root/'RESULT.json').read_text());assert report['status']=='ACTUAL_CORRECTED_ROOT_CLI_COLD_NATIVE_DISCARD_REPLAY_ACCEPT_RECOVERY_AND_FOREIGN_NATIVE_PASS'
                expected_source=subprocess.check_output(['git','-c','gc.auto=0','-c','maintenance.auto=false','rev-parse','1d2806da63^{commit}'],cwd=R).decode().strip()
                assert report['source']==expected_source
                primary=rows((root/'primary/daily.jsonl').read_bytes());cold=rows((root/'cold/daily.jsonl').read_bytes());assert len(primary)==32 and len(cold)==2
                sequence,budget=ledgers(primary,32);series.append(primary)
                assert all(dict(c,revision=c['revision']+30)==w for c,w in zip(cold,primary[30:32]))
                allfiles={}
                for role,path,day in [('origin30','primary/accepted-column-1-day-30.zip',30),
                    ('discarded31','external/trial-1/accepted-column-1-day-31.zip',31),
                    ('replayed31','external/trial-2/accepted-column-1-day-31.zip',31),
                    ('accepted31','external/accepted-column-1-day-31.zip',31),
                    ('recovered32','recovered/trial-1/accepted-column-1-day-32.zip',32),
                    ('cold32','cold/accepted-column-1-day-32.zip',32)]:
                    payload,manifest=native((root/path).read_bytes(),day,226);allfiles[role]=payload
                assert allfiles['discarded31']==allfiles['replayed31']==allfiles['accepted31']
                assert allfiles['cold32']==allfiles['recovered32']
                with zipfile.ZipFile(io.BytesIO(original.read(f'block-F-v2/grass-g2-{opt}/primary/accepted-column-1-day-30.zip'))) as z:
                    oldfiles={k:z.read(k) for k in ['macro.bin','result.end']}
                current={**allfiles['origin30'],'macro.bin':b'S5WAT007'+allfiles['origin30']['macro.bin'][8:]}
                assert current==oldfiles
                oldprefix=rows(original.read(f'block-F-v2/grass-g2-{opt}/primary/daily.jsonl'))
                oldrest=rows(original.read(f'block-G-v1/grass-g2-{opt}/daily.jsonl'))
                assert primary[:31]==oldprefix
                assert primary[31]==dict(oldrest[1],revision=32)
                oldsource=json.loads(original.read(f'block-F-v2/grass-g2-{opt}/ACTUAL_RESEARCH_BUILD.json'))
                corrected_source=next(x for x in source['contexts'] if x['label']==f'g2-{opt}-corrected')
                assert corrected_source['original_corrected_producer_build_sha256']==SHA(original.read(f'block-F-v2/grass-g2-{opt}/ACTUAL_RESEARCH_BUILD.json'))
                events=report['events'];assert len(events)==4 and [x['returncode'] for x in events[:3]]==[0,0,0] and events[3]['returncode']!=0
                assert b'Foreign nonmacro checkpoint' in (root/'foreign-native/original/donor.stderr').read_bytes()
                prior_producer=json.loads(original.read(f'block-F-v2/grass-g2-{opt}/RESULT.json'))['request']['source']
                result['contexts'].append(dict(optimization=opt,actual_current_source=report['source'],actual_prior_corrected_producer=prior_producer,
                    primary_days=32,exact_cold_days=2,public_trial_days=3,budgets=budget,complete_native_replay_accept_recovered_exact=True,
                    original_corrected_day30_complete_payload_exact_after_declared_magic_inverse=True,
                    current_first32_physical_days_exact_to_original_corrected_reference=True,
                    no_old_SOURCE_BUILD_or_envelope_fields_rebound=True))
            assert series[0]==series[1]
        result.update(status='INDEPENDENT_WINDOWS_CURRENT_CLI_FULL_NATIVE_TRANSACTION_AND_CORRECTED_SOURCE_INHERITANCE_PASS',
            O0_O2_primary_exact=True,existing_corrected_full_trajectories_inherited_without_repetition=6,
            whole_functional_completeness='PARTIAL_DENOMINATOR_UNKNOWN',whole_scientific_equivalence='NOT_QUALIFIED')
    except Exception as exc:result.update(status='FAILED_WINDOWS_INDEPENDENT_QUALIFICATION_NOT_ADMITTED',error=repr(exc));raise
    return result


def main():
    p=argparse.ArgumentParser();p.add_argument('--local',type=Path,required=True);p.add_argument('--source-proof',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    raw=subprocess.check_output(['git','-c','gc.auto=0','-c','maintenance.auto=false','show','HEAD:research/nomacro-audit-response-spatial01/evidence/A_G_RAW_V1.zip'],cwd=R)
    result=audit(a.local,a.source_proof,raw)
    a.output.write_text(json.dumps(result,indent=2,default=str)+'\n');print(result['status'])

if __name__=='__main__':main()
