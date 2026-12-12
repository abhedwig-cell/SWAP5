"""Preserve actual bootstrap results, negatives and exact producer snapshots."""
import argparse,hashlib,json,subprocess,zipfile
from pathlib import Path
from run import ROOT,sha

def main():
    p=argparse.ArgumentParser();p.add_argument('--work-root',type=Path,required=True);p.add_argument('--evidence-repo',type=Path,required=True);a=p.parse_args()
    raw=a.work_root/'priority04-core-evidence';dest=a.evidence_repo/'integration/macro-complete01'
    labels=['bootstrap-O0-061','bootstrap-O2-061','bootstrap-O2-062','bootstrap-O2-064','bootstrap-day-O0-063','bootstrap-day-O2-065']
    labels += [f'bootstrap-incumbent-{o}-{n}' for o in ('O0','O2') for n in ('066','067')]
    labels += [f'bootstrap-incumbent-transient-{o}-068' for o in ('O0','O2')]
    selected=[(f'raw/{label}/{f.relative_to(raw/label).as_posix()}',f) for label in labels for f in sorted((raw/label).rglob('*')) if f.is_file()]
    source_files=['src/runtime/mod_fmr_production_application_bootstrap.f90','src/runtime/mod_fmr_serialized_multiswap_runtime.f90']
    source_files += ['tests/macro_core/'+n for n in ('bootstrap.py','bootstrap_probe.inc','andelst.py','andelst_initial_case.f90','andelst_bootstrap_probe.inc','package_bootstrap.py')]
    source_files += ['integration/macro-core-priority04/BOOTSTRAP_PROFILE_CONTRACT.md']
    selected += [('feature/'+n,ROOT/n) for n in source_files]
    for opt in ('O0','O2'):
        build=a.work_root/f'priority04-canonical-{opt}'
        for label in ('bootstrap-061','bootstrap-062','bootstrap-064','bootstrap-day-063','bootstrap-day-065','bootstrap-incumbent-066','bootstrap-incumbent-067','bootstrap-incumbent-transient-068'):
            selected += [(f'build/{opt}/{label}/{f.name}',f) for f in sorted((build/label).glob('*')) if f.is_file() and f.suffix.lower() in ('.f90','.inc','.rsp','.json')]
    archive=dest/'PRIORITY04_BOOTSTRAP_EVIDENCE.zip';assert not archive.exists();rows=[];bodies=set()
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for name,f in selected:
            b=f.read_bytes();digest=hashlib.sha256(b).hexdigest();member='bodies/'+digest
            rows.append(dict(path=name,bytes=len(b),sha256=digest,member=member))
            if digest not in bodies:z.writestr(member,b);bodies.add(digest)
        z.writestr('manifest.json',json.dumps(dict(files=rows),indent=2))
    with zipfile.ZipFile(archive) as z:
        for row in rows:
            b=z.read(row['member']);assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256']
    results={name:json.loads((raw/name/'result.json').read_text()) for name in labels}
    stats=[];all_native_seconds=[]
    for opt,num in [('O0','061'),('O2','064')]:
        core=results[f'bootstrap-{opt}-{num}'];assert core['complete'] and len(core['runs'])==11
        all_native_seconds += [v['seconds'] for v in core['runs'].values()]
        for kind,n in [('bootstrap-incumbent','067'),('bootstrap-incumbent-transient','068')]:
            q=results[f'{kind}-{opt}-{n}'];assert q['complete'];all_native_seconds += [v['seconds'] for v in q['runs'].values()]
        day=results[f'bootstrap-day-{opt}-'+('063' if opt=='O0' else '065')];assert day['complete']
        for source in source_files[:2]:
            produced=next(x for x in day['objects'] if x['source']==source);assert produced['source_sha256']==sha(ROOT/source)
            produced=next(x for x in core['objects'] if x['source']==source);assert produced['source_sha256']==sha(ROOT/source)
        lines=[l.split() for l in day['runs']['forcing-window-day']['stdout'].splitlines() if l.strip().startswith('ANDELST_BOOTSTRAP_MASS')];assert len(lines)==503
        stats.append(dict(optimization=opt,outer_intervals=len(lines),signed_sum_mass_cm=sum(float(x[4]) for x in lines),max_abs_mass_cm=max(abs(float(x[4])) for x in lines),
          native_seconds={k:v['seconds'] for k,v in day['runs'].items()},source_closure_units=len(day['objects'])))
        all_native_seconds += [v['seconds'] for v in day['runs'].values()]
        base=raw/f'day-boundary-{opt}-059'
        for name in ('day-boundary-checkpoint.bin','forcing-window-day-final.bin'):
            assert (raw/('bootstrap-day-'+opt+'-'+('063' if opt=='O0' else '065'))/name).read_bytes()==(base/name).read_bytes()
    assert results['bootstrap-O0-061']['files']==results['bootstrap-O2-064']['files']
    for kind,n in [('bootstrap-incumbent','067'),('bootstrap-incumbent-transient','068')]:
        assert results[f'{kind}-O0-{n}']['files']==results[f'{kind}-O2-{n}']['files']
    receipt=dict(outcome='EXPLICIT_STANDARD_MACRO_PRODUCTION_BOOTSTRAP_AND_FIRST_ORIGINAL_WATER_ONLY_DAY_PASS_O0_O2',
      source_parent=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),source_postimages={n:sha(ROOT/n) for n in source_files},
      scope='Existing production bootstrap -> existing serial MultiSWAP dispatcher -> existing configured macro worker -> existing transaction/Full Richards kernel. Fixed crop remains explicit forcing; no second SWAP runtime.',
      profile='Explicit single standard macro tile; base/Boesten/Rutter-Boesten macro, no numerical-history continuation, source reduction, salt, heat, frost, snow, oxygen/compensation/research history. Prescribed flux/free drainage/implicit Cauchy. Unsupported combinations still subject to unchanged backend admission.',
      numerical_policy='Explicit existing macro policy passed to actual serial worker. Optional outer mass allocation uses local parameter/config copies each interval: outer1e-9/16, local/total rate ceilings derived from actual duration. No persistent input mutation, flux reduction, larger iteration/retry/temporal budget or changed equation.',
      core_controls='O0/O2each11routes: exchange, preferential rain, type2 outflow, allocated mass, genuine nonlinear refusal with whole native owner unchanged and fresh ordinary smaller retry, six profile/policy refusals. All12native control files exact between variants and actual bootstrap/kernel.',
      macro_off='O0/O2stationary predecessor: exact actual macro-off physical/revision/clock fields versus unchanged kernel; inactive stores absent. Earlier arbitrary transient control066fails; explicit068compares same input to kernel, both have five temporal refusals, zero solver/mass refusals and exact original physical state/revision/clock. It is not labelled a successful transient trajectory.',
      original_first_day=stats,reference_receipt='PRIORITY04_DAY_BOUNDARY_RECEIPT.json',
      reference_archive_sha256='15c57a6ba03f581c55a2a9dbe37baa10bd84636c312750aa1af90c5bb2e7acf2',
      original_day_native='Exact native at1.0and1.002against already independently audited kernel outputs; all503mass receipts and accepted zero-pressure GWL checks retained. No prior original day or cold route rerun to relabel evidence.',
      maximum_native_seconds=max(all_native_seconds),native_limit_seconds=20,
      compiler_cost='O2bootstrap module censored twice at20s (061uncaught tool timeout;062explicit saved censor). One separately bounded60scompiler route succeeds at56.69350129971281s. Model routes keep20s. Partial object units individually source/compiler/hash checked; incomplete builds never promoted to model PASS.',
      archive=dict(path=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),identities=len(rows),unique_bodies=len(bodies),all_members_fully_read_and_verified=True),
      remaining=['Production native bootstrap import/restore preserving exact accepted revision, process memory and initial phase.','Production fixed crop/calendar/input-manifest binding and rotation/capacity loss.','Original SWHEA1 heat, day65/66/full period, cumulative output history, independent application and admission.'],
      next_batch='Define and minimally implement typed existing-bootstrap import from an already identity-checked own native owner, then qualify actual day-boundary cold continuation against the qualified direct bootstrap. No broad campaign.',
      MACRO_CORE_READY=False,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,MACRO_SCIENTIFIC_EQUIVALENCE='NOT_QUALIFIED',canonical_admitted=False,full_goal_achieved=False)
    (dest/'PRIORITY04_BOOTSTRAP_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(dict(archive=receipt['archive'],statistics=stats,maximum_native_seconds=receipt['maximum_native_seconds'])))
if __name__=='__main__':main()
