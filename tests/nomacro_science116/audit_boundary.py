"""Locate the actual recovery boundary before any new coupled-step test."""
import argparse,json
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H
from app.soil_energy112.bridge_source import render

BASE='b2a39589643e581fee8af048113ffa59264d406a'
CODE='cce828c59a7094e789a376410058038febfb4d9e'


def run(output):
    actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
    for path in ['src','reference']:
        assert git('rev-parse',actor+':'+path)==git('rev-parse',BASE+':'+path)==git('rev-parse',CODE+':'+path)
    def tree(ref):
        return {p:v for row in git('ls-tree','-r','-z',ref,'app').split(b'\0') if row for v,p in [row.split(b'\t',1)]}
    before,now=tree(BASE),tree(actor)
    assert all(now.get(p)==v for p,v in before.items())
    assert all(p.startswith(b'app/coupled_recovery116/') for p in set(now)-set(before))
    body,inverse=render();text=body.decode()
    assert H(body)=='89d0ec19c82f146f6c8d2e2a47d3fdc60e6fb2109e3ee1e88537668eb81682f8'
    direct=text[:text.index('\nend module mod_energy24_original_temperature')]
    stable=text[text.index('subroutine energy08_temperature(task)bind(C,'):]
    trial=direct.index('thermal_trial:block')
    assert direct.index('call get_b1_private105')<trial<direct.index('call original_temperature(task)',trial)
    assert 'if(.not.enabled)then\n  call original_temperature(task);return\n end if' in direct
    assert direct.index('if(trial_status/=E14_OK)then')<direct.index('call put_b1_private105')
    assert 'if(private_status112/=0)error stop' in direct
    assert stable.index('call energy24_try_temperature(task,status)')<stable.index("error stop 'Energy08 physical step refused; thermal state restored and accepted checkpoints remain authoritative'")
    assert 'call soilwater' not in direct.lower() and 'call headcalc' not in direct.lower()
    q=dict(status='ACTUAL_CURRENT112_LOCAL_THERMAL_RECOVERY_AND_FATAL_WORKER_ENTRY_BOUNDARY_LOCATED',
        actual_reader_source=actor,baseline=BASE,scientific_code_authority=CODE,
        actual_generated_adapter_sha256=H(body),actual_adapter_lines=len(text.splitlines()),
        actual_complete_bridge_inverse=inverse,
        thermal_private_capture_precedes_original_numeric_trial=True,
        existing_managed_refusal_restores_thermal_public_and_B1_private_state=True,
        failed_private_restore_fails_closed=True,
        stable_original_entry_on_refusal='ERROR_STOP_AFTER_LOCAL_THERMAL_RESTORE',
        actual_entry_does_not_offer_recoverable_full_coupled_in_process_retry=True,
        water_and_crop_private_state_complete_capture_proven=False,
        full_coupled_state_leak_established=False,
        next_obligation='Trace the real worker transaction and original water/crop private owners. A recoverable coupled-step interface and complete applicable state ownership must precede an actual same-process full-step retry probe. Do not equate thermal restoration or worker restart with full in-process water/crop rollback.',
        no_new_B1_physical_correction_justified=True,whole_coupled_private_rollback_qualified=False,
        whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',
        compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0,root_task_active=True)
    output.write_text(json.dumps(q,indent=2)+'\n')
    print(q['status']);return q


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);run(p.parse_args().output)
