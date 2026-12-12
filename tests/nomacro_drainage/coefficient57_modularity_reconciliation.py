"""Bind audit-driven selection to actual57 source and existing raw identities.

Read-only reconciliation, not an admission authority or retrospective
preregistration. Future physical tests require an additional prior selection.
"""
from pathlib import Path
import csv,hashlib,io,json,struct,subprocess,sys,zipfile
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from coefficient57_source_inheritance import audit,PARENT
from coefficient55_checkpoint_science import native_records
from experimental_project import crop_entries
H=lambda raw:hashlib.sha256(raw).hexdigest()
AUDIT='978f4a6a472511a1e02c508e8b7febfb6b619169'
PRODUCER='cddd04f4057b7fc8a2826460f0226e6b4aa272dc'


def reconcile(evidence):
 git=lambda *a:subprocess.check_output(['git',*a],cwd=R)
 head=git('rev-parse','HEAD').decode().strip()
 remote=git('ls-remote','origin','refs/heads/integration/f-ci-canonical').decode().split()[0]
 assert remote==PARENT,'Reconcile new canonical changes before continuing'
 reports=['README.md','B_COMPOSITION_RISK_MATRIX.md','C_ADMISSION_GUARD_REVIEW.md','D_QUALIFICATION_REUSE_POLICY.md','E_TWO_EXECUTABLE_COMPOSITION_PROOFS.md','G_RELEASE_IMPLICATIONS.md']
 report_hashes={name:H(git('show',AUDIT+':integration/nomacro-modularity01/'+name)) for name in reports}
 raw=(evidence/'COEFFICIENT57_PRIOR_WHOLE_SOURCE_PRESERVATION_V1.json').read_bytes();preservation=json.loads(raw);source=audit(preservation,R)
 assert not git('diff',PRODUCER,'HEAD','--','app','src','tools','reference'), 'Observer-only reconciliation must leave physical producer unchanged'
 observations=[]
 for opt in ('O0','O2'):
  campaign=json.loads((evidence/('c57w'+opt[1]+'-complete-v3/RESULT.json')).read_bytes())
  for row in campaign['contexts']:
   profile=Path(row['profile']);daily_raw=(profile/'trajectory/daily.jsonl').read_bytes();daily=[json.loads(line) for line in daily_raw.splitlines()]
   output=(profile/'trajectory/original/result_output.csv').read_bytes();lines=[s for s in output.decode().splitlines() if s.strip() and not s.startswith('*')];crop=list(csv.DictReader(lines))
   active=[r for r in crop if float(r['TACT'])>0];biomass={float(r['WDM']) for r in crop if r['DATE']>='1980-01-01'}
   temperatures=[]
   if 'numerical' in row['name']:
    for day in (2,4,7,9,30,34,35):
     checkpoint=profile/'trajectory'/f'accepted-column-1-day-{day}.zip'
     with zipfile.ZipFile(checkpoint) as z:records=native_records(z.read('result.end'))
     integer=lambda i:struct.unpack('<i',records[i])[0]
     assert [integer(i) for i in (0,1,2,5,6,9,10)]==[1,0,113,0,2,0,1]
     values=struct.unpack('<113d',records[11]);temperatures.append(dict(day=day,temperature_c=list(values),checkpoint_sha256=H(checkpoint.read_bytes())))
   crops=crop_entries((evidence/'coefficient57-inputs-v3'/row['name']/'swap.swp').read_text(encoding='cp1252'))
   assert crops and all(kind=='2' for _,kind in crops)
   observations.append(dict(name=row['name'],optimization=opt,actual_BUILD_sha256=row['actual_BUILD_sha256'],daily_member_sha256=H(daily_raw),original_output_sha256=H(output),actual_rotation_dispatch=crops,crop_module='WOFOST grass, CROPTYPE2/SWWOFOST3; SWCFBS0 is not a crop-mode selector',active_uptake_days=len(active),maximum_transpiration_cm=max(float(r['TACT']) for r in crop),observed_biomass_kg_ha=sorted(biomass),active_growth_proven=False,temperature_snapshots=temperatures,temperature_changed=bool(temperatures and temperatures[0]['temperature_c']!=temperatures[-1]['temperature_c'])))
 selection=[
  dict(level='A',dependency='Original affine table laws/derivatives and original AGE/CDE constituent laws',evidence='Actual compiled original initializer and per-native independent water/AGE/CDE math; reread exact retained bytes, no model execution',limits='Controlled table/parameter domain only; not field calibration or full heat energy/PDE'),
  dict(level='B',dependency='New external-table + AGE or groundwater CDE shared water/constituent/cache/native owner',evidence='All seven compositions O0/O2 Windows/Linux: exact input witnesses, coherent compiled constituent refusals, complete native own cold, public discard/replay/recovery',limits='Outer accepted-state isolation proven; not all internal donor-substep rollback'),
  dict(level='C',dependency='Representative closed/GW explicit AGE and explicit/implicit GW conservative/reactive CDE with existing heat/WOFOST-grass roots',evidence='Already completed 28 full35 contexts, 980 primary days, 84 cold windows; independent archive reread selected now',limits='January WOFOST-grass uptake and temperature change do not establish active growth or stressed summer feedback; simple-crop dispatch is a distinct regime'),
  dict(level='C-gap',dependency='External tables + constituent + active growth/thermal-root-stress feedback',evidence='Open targeted seasonal selection required before any additional physical execution; reuse existing exact bundles when applicable',limits='Hupsel1096 audit cannot be inherited for this new shared interface; do not repeat whole prior campaigns'),
  dict(level='excluded',dependency='SWTILL1 + SWBOTB9',evidence='User scope, no model or negative selection',limits='Not migration backlog')]
 return dict(status='AUDIT_RECONCILED_CURRENT57_SELECTION_AND_LIMITS_NOT_ADMISSION',actual_candidate=head,actual_physical_producer=PRODUCER,actual_canonical=remote,audit_commit=AUDIT,audit_report_sha256=report_hashes,canonical_delta_since_audit=[],source_delta=source,previous_selection_not_retroactively_preregistered=True,prospective_selection=selection,
 inherited_A_B=dict(scope='Only previously admitted water55/CDE56 contexts with exact whole-source/input/object/policy custody; no blanket inheritance for new AGE/GW combinations',original_data_commit=preservation['original_accepted_archive_data'],preservation_report_sha256=H(raw),contexts=preservation['contexts'],new_interfaces_inherit_B=False,audit_integral_C_inherited=False),
 activity_observations=observations,
 release_contract=dict(unchanged_release_member='integration/f-ci/NOMACRO_RELEASE_20261112.json',actual_release_member_sha256=H(git('show',PARENT+':integration/f-ci/NOMACRO_RELEASE_20261112.json')),daily_guard_cm='1e-10',audit_Hupsel1096_maximum_daily_cm='9.99765498e-11',audit_Hupsel1096_maximum_prefix_cm='2.6692277665e-10',global_prefix_le_1e10_claimed=False,interpretation='Historical acceptance explicitly names daily water/solute guards; broad PASS_UNCHANGED_WATER_SOLUTE label is not evidence of every-prefix <=1e-10. Existing SaltFarm prefixes also exceed that number. Any stricter integral contract remains unqualified; no tolerance changed.'),
 guard_classes=dict(user_scope='SWTILL1/SWBOTB9 excluded',unqualified_numeric_interface='Implicit AGE retained pond-dryout owner defect; preserve refusal',original_process_limit='Existing microscopic-root/frost and compensation limitations retained',missing_interface='Snow/frost/hysteresis/tillage/table interactions require their own owner/cache/event proof',invalid_supplier='Salinity without solute remains invalid'),
 functional_coverage='PARTIAL_DENOMINATOR_UNKNOWN',scientific_qualification='NOT_QUALIFIED',fixed_RC3='QUALIFIED_TECHNICAL_ONLY_FIXED_RC3',canonical_admission=False,compiler_executions=0,model_executions=0,old_frozen_owner_executed=False)


if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--evidence',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();q=reconcile(a.evidence);a.output.write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');print(q['status'])
