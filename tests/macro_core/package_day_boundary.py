"""Preserve actual selected first-day evidence and portable source identities."""
import argparse,hashlib,json,subprocess,zipfile
from pathlib import Path
from run import ROOT,sha

def main():
    p=argparse.ArgumentParser();p.add_argument('--work-root',type=Path,required=True);p.add_argument('--evidence-repo',type=Path,required=True)
    a=p.parse_args();raw=a.work_root/'priority04-core-evidence';dest=a.evidence_repo/'integration/macro-complete01'
    labels=['original-fixed-crop-052','original-fixed-crop-056','original-request-only-060']
    labels += [f'fixed-crop-{o}-{n}' for o in ('O0','O2') for n in ('053','058')]
    labels += [f'day-boundary-{o}-{n}' for o in ('O0','O2') for n in ('054','055','059')]
    labels += ['fixed-crop-O0-057']
    selected=[(f'raw/{label}/{f.relative_to(raw/label).as_posix()}',f) for label in labels if (raw/label).exists() for f in sorted((raw/label).rglob('*')) if f.is_file()]
    source_files=['src/crop/mod_crop_fixed_forcing_view.f90']+[f'tests/macro_core/{x}' for x in ('andelst.py','andelst_initial_case.f90','capture_original_request.py','crop_mapping.py','fixed_crop_mapping.py','fixed_crop_mapping_case.f90','original_fixed_crop_forcing.f90','package_day_boundary.py')]
    selected += [('feature/'+f,ROOT/f) for f in source_files]
    for opt in ('O0','O2'):
        build=a.work_root/f'priority04-canonical-{opt}'
        for label in ('fixed-crop-053','fixed-crop-058','day-boundary-055','day-boundary-059'):
            selected += [(f'build/{opt}/{label}/{f.name}',f) for f in sorted((build/label).glob('*')) if f.is_file() and f.suffix.lower() in ('.f90','.inc','.rsp','.json')]
    for label in ('fixed-crop-proposal-052','fixed-crop-proposal-056','request-only-060'):
        build=a.work_root/'priority04-original-initialization'/label
        selected += [(f'build/original/{label}/{f.name}',f) for f in sorted(build.glob('*')) if f.is_file() and f.suffix.lower() in ('.f90','.rsp','.json')]
    archive=dest/'PRIORITY04_DAY_BOUNDARY_EVIDENCE.zip';assert not archive.exists()
    rows=[];bodies={}
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for label,f in selected:
            body=f.read_bytes();digest=hashlib.sha256(body).hexdigest();member='bodies/'+digest
            rows.append(dict(path=label,bytes=len(body),sha256=digest,member=member))
            if digest not in bodies:z.writestr(member,body);bodies[digest]=len(body)
        z.writestr('manifest.json',json.dumps(dict(files=rows),indent=2))
    with zipfile.ZipFile(archive) as z:
        for row in rows:
            b=z.read(row['member']);assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256']
    stats=[]
    for opt in ('O0','O2'):
        d=json.loads((raw/f'day-boundary-{opt}-059/result.json').read_text());assert d['complete']
        s=d['runs']['forcing-window-day']['stdout'];lines=[l.split() for l in s.splitlines() if l.strip().startswith('ANDELST_WINDOW_STAGE_MASS')]
        assert len(lines)==503 and float(lines[-1][2])==1 and float(lines[-1][3])==.002
        for name in ('day-boundary-checkpoint.bin','forcing-window-day-final.bin','forcing-window-day-cold-final.bin','crop-context.bin','cauchy-context.bin'):
            assert (raw/f'day-boundary-O0-059'/name).read_bytes()==(raw/f'day-boundary-O2-059'/name).read_bytes()
        assert (raw/f'day-boundary-{opt}-059/forcing-window-day-final.bin').read_bytes()==(raw/f'day-boundary-{opt}-059/forcing-window-day-cold-final.bin').read_bytes()
        stats.append(dict(optimization=opt,outer_intervals=len(lines),signed_sum_mass_residual_cm=sum(float(x[5]) for x in lines),
            maximum_mass_residual_cm=max(abs(float(x[5])) for x in lines),
            maximum_independent_surface_total_cm=max(abs(float(l.split()[1])) for l in s.splitlines() if l.strip().startswith('ANDELST_SURFACE_TOTAL_INVENTORY')),
            maximum_profile_zero_pressure_cm=max(abs(float(l.split()[2])) for l in s.splitlines() if l.strip().startswith('ANDELST_GROUNDWATER_PROFILE')),
            native_seconds={k:v['seconds'] for k,v in d['runs'].items()}))
        q=json.loads((raw/f'fixed-crop-{opt}-058/result.json').read_text());assert q['complete'] and len(q['runs'])==3
        for name in ('initial.bin','day.bin','calendar.bin'):
            assert (raw/f'fixed-crop-O0-058'/name).read_bytes()==(raw/f'fixed-crop-O2-058'/name).read_bytes()
    original=json.loads((raw/'original-fixed-crop-056/result.json').read_text());plain=json.loads((raw/'original-request-only-060/result.json').read_text())
    assert original['complete'] and plain['complete'] and 'fixed_crop_proposal' not in plain
    assert not (raw/'original-request-only-060/fixed-crop-proposal.bin').exists()
    assert original['payload_sha256']==plain['payload_sha256']=='d0913cba01e0ff08406fe1b9632ad7c740b2e857b73cfa69b6588ce2663e82d7'
    d=json.loads((raw/'day-boundary-O2-059/result.json').read_text())
    receipt=dict(outcome='FIRST_ORIGINAL_WATER_ONLY_DAY_AND_DAILY_FIXED_CROP_TRANSITION_PASS_O0_O2_COLD_EXACT',
        feature_parent=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        scope='Original112cells5domains, actual daily weather/reference ET, detailed rainfall clipped at day1, fixed crop, Rutter/Boesten, root uptake, ordinary drainage and full implicit Cauchy table. Original first day plus0.002day; not full original thermal/application/period equivalence.',
        end_days=1.002,source_postimages={f:sha(ROOT/f) for f in source_files},
        original_fixed_crop_oracle=original['fixed_crop_proposal'],original_fixed_crop_input=d['original_fixed_crop'],original_cauchy_input=d['original_cauchy'],
        statistics=stats,maximum_native_seconds=max(v for x in stats for v in x['native_seconds'].values()),
        native=dict(boundary_clock=1.0,phase='Prior rain/canopy window complete; next daily crop/weather forcing not yet applied. Derive IDEV1/SWRDC0day forcing from accepted clock and identical pinned calendar/weather. Existing version3owns all water process memories.',
            boundary_sha256=sha(raw/'day-boundary-O2-059/day-boundary-checkpoint.bin'),end_sha256=sha(raw/'day-boundary-O2-059/forcing-window-day-final.bin'),O0_O2_and_own_cold_exact=True,
            scope_limit='Selected immutable original crop/weather inputs are verified by runner receipts; general production crop checkpoint, input-manifest binding, rotations/harvest and stateful adaptive crop not qualified by this fixture.'),
        controls=['Initial and one source component day forecast: DVS/LAI/CF/capacity/root depth and exact root CDF; explicit8epsilon source-decimal rounding bound only.',
            'Calendar: same-day rain/retry causes no biological advance; one boundary advances exactly once; fresh reconstruction exact; unsupported next day and rewind refuse without publishing crop state.',
            'Original capture default retains original request exactly and no forecast file; opt-in forecast explicitly records component-only scope. Older052scope text clarified by056.',
            'All accepted intervals enforce fresh full residual, unchanged outer1e-9mass, derived16transaction allocation, independent matrix/macro/combined canopy inventories and zero-pressure GWL invariant. No flux or iteration budget reduction/relaxation.'],
        retained_negative_preparations=['054wrong weather basename before any model route','057missing helper in selected component build closure; no model route'],
        limitations=['Original SWHEA1 heat remains outside this water-only qualification.','Ordinary drainage owner executes but selected first day scalar remains zero.','No capacity-shrink/harvest event in this growing-capacity first boundary.','Production budget-policy placement, application bootstrap, original day65/66/full period, independent application and admission remain open.'],
        next_batch='Integrate selected fixed-crop daily owner and derived interval budget through existing application bootstrap; qualify subsequent actual rain/day regimes with owned native checkpoints and20sperroute, then original full period and independent application. No specialized-history campaign.',
        archive=dict(path=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),identities=len(rows),unique_bodies=len(bodies),all_members_fully_read_and_verified=True),
        MACRO_CORE_READY=False,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,MACRO_SCIENTIFIC_EQUIVALENCE='NOT_QUALIFIED',canonical_admitted=False,full_goal_achieved=False)
    (dest/'PRIORITY04_DAY_BOUNDARY_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(dict(archive=receipt['archive'],statistics=stats)))
if __name__=='__main__':main()
