"""Independent read-only evidence consumer. Python standard library only.

No production validator/checker is imported. Input bytes are read at PIN via Git;
numbers are decoded directly to Decimal, not through developer balance routines.
Run from any checkout: python -B independent_audit.py --repo REPO --output DIR
"""
import argparse, csv, hashlib, io, json, re, subprocess, zipfile
from decimal import Decimal as D, getcontext
from pathlib import Path

PIN = '306589fea3353cde0fe61d04d018d3bf93cef759'
getcontext().prec = 60
SHA = lambda b: hashlib.sha256(b).hexdigest()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    a = ap.parse_args(); out = a.output; out.mkdir(parents=True, exist_ok=True)
    def git(*args):
        return subprocess.check_output(['git', '-C', str(a.repo), *args])
    touched = {}
    def blob(p):
        b = git('show', PIN+':'+p)
        touched[p] = dict(sha256=SHA(b), bytes=len(b), git_blob=git('rev-parse', PIN+':'+p).decode().strip())
        return b
    def save(p, data):
        (out/p).write_text(json.dumps(data, indent=2, default=str)+'\n', encoding='utf-8')
    def table(p, rows, fields=None):
        with (out/p).open('w', newline='', encoding='utf-8') as f:
            w=csv.DictWriter(f, fieldnames=fields or list(rows[0])); w.writeheader(); w.writerows(rows)

    paths=git('ls-tree','-r','--name-only',PIN).decode().splitlines()
    # Read the required authorities, without treating their PASS labels as proof.
    authorities=['AGENTS.md','docs/status-a/CURRENT_STATUS.md',
        'docs/status-a/CURRENT_ARCHITECTURE.md','docs/status-a/TRACEABILITY.md',
        'docs/science/SWAP5_FUNCTIONAL_CLOSURE.md','docs/science/NOMACRO_RELEASE_STATUS_20261114.md',
        'docs/science/RC2_QUALIFICATION.md','docs/science/RC3_QUALIFICATION.md',
        'docs/development/workstream-execution-protocol.md','docs/verification/principles.md',
        'docs/architecture/invariants.md','docs/verification/reference-baselines.md',
        'integration/f-ci/nomacro-complete01/GAP_MATRIX.json','integration/f-ci/nomacro-complete01/STATUS.json']
    for p in authorities: blob(p)
    sourcepath='reference/swap-4.3.1/source-archives/SWAP.ZIP'
    raw=blob(sourcepath)
    assert SHA(raw)=='1a2d798994c2990b397f9349317e3a26f40662fbcff55c9ea484dd638af45151'
    src=zipfile.ZipFile(io.BytesIO(raw))
    sites=[]; calls=[]; units=[]; snippets=[]
    # Lexical provenance inventory, explicitly NOT a reachability proof.
    for name in src.namelist():
        if not name.lower().endswith('.f90'): continue
        data=src.read(name); lines=data.decode('cp1252').splitlines()
        units.append(dict(member=name,sha256=SHA(data),lines=len(lines)))
        for i,line in enumerate(lines):
            statement=line.split('!')[0]
            if re.search(r'\bcall\s+rd\w*\s*\(',statement,re.I):
                sites.append(dict(source=name,line=i+1,statement=statement.strip(),
                                  context=' | '.join(lines[max(0,i-3):i]),reachability='UNKNOWN'))
            for m in re.finditer(r'\bcall\s+(\w+)\s*\(',statement,re.I):
                calls.append(dict(source=name,line=i+1,callee=m[1].lower(),statement=statement.strip()))
        if name.split('/')[-1] in ['swap.f90','readswap.f90','management_soil.f90','MOD_MvG_functions.f90','MOD_RIA.f90','headcalc.f90','timecontrol.f90','solute.f90','temperature.f90','rootextraction.f90','irrigation.f90','drainage.f90','boundbottom.f90','MOD_cropdevelopment.f90']:
            snippets.append('\n## '+name+'\n'+'\n'.join(f'{i+1}: {l}' for i,l in enumerate(lines)))
    table('original_units.csv',units);table('original_reader_sites.csv',sites);table('original_direct_calls.csv',calls)
    (out/'original_source_review.txt').write_text('\n'.join(snippets),encoding='utf-8')

    # Audit archive integrity and compute all daily inventory balances independently.
    allsummary=[]; members=[]; daily=[]; restart=[]
    for platform in ['local','ubuntu','windows']:
        arcpath=f'integration/f-ci/nomacro-rc3-20261117/{platform}-raw.zip'
        b=blob(arcpath); z=zipfile.ZipFile(io.BytesIO(b)); assert z.testzip() is None
        for info in z.infolist():
            bb=z.read(info.filename)
            members.append(dict(archive=arcpath,member=info.filename,sha256=SHA(bb),bytes=len(bb)))
        for project in ['grass','hupsel','saltfarm']:
            for opt in ['O0','O2']:
                prefix=f'{project}-{opt}-candidate-full/'
                n=prefix+'daily.jsonl'; data=z.read(n)
                rows=[json.loads(l,parse_float=D) for l in data.splitlines() if l.strip()]
                previous=None; wr=[]; sr=[]; continuity=[]; solcontinuity=[]
                for j,row in enumerate(rows):
                    stock0=list(map(D,row['stock_start_cm'])); stock1=list(map(D,row['stock_end_cm']))
                    q=list(map(D,row['external_flux_cm']))
                    # Inward slots 0..6, outward 7..15: see physical interface
                    # declarations and day-worker emission, not reported residual.
                    water=sum(stock1)-sum(stock0)-sum(q[:7])+sum(q[7:])
                    salt=D(0)
                    if 'solute_ledger_mg_cm2' in row:
                        end,delta,rain,irrig,bottom,drain,decay,root,reported=map(D,row['solute_ledger_mg_cm2'])
                        salt=end-D(row['solute_start_mg_cm2'])-rain-irrig-bottom+drain+decay+root
                        assert end==D(row['solute_end_mg_cm2'])
                    if previous is not None:
                        continuity.append(max(abs(x-y) for x,y in zip(stock0,previous['stock_end_cm'])))
                        if 'solute_start_mg_cm2' in row:
                            solcontinuity.append(abs(D(row['solute_start_mg_cm2'])-D(previous['solute_end_mg_cm2'])))
                    assert row['committed'] and row['day']==j+1 and row['revision']==j+1
                    wr.append(water);sr.append(salt)
                    daily.append(dict(platform=platform,project=project,opt=opt,day=j+1,
                        water_residual_cm=str(water),solute_residual_mg_cm2=str(salt),
                        original_member=n,record=j+1))
                    previous=row
                suffix=f'{project}-{opt}-own-resume/daily.jsonl'
                resumed=[json.loads(l,parse_float=D) for l in z.read(suffix).splitlines() if l.strip()]
                first=resumed[0]['day']; exact=resumed==rows[first-1:]
                # Byte compare all physical record fields; parser equality above
                # handles line endings but never removes fields or projects values.
                physical=lambda rr:[{k:v for k,v in x.items() if k!='revision'} for x in rr]
                terminal_day=rows[-1]['day']
                control_zip=zipfile.ZipFile(io.BytesIO(z.read(f'{project}-{opt}-control/accepted-column-1-day-{terminal_day}.zip')))
                resume_zip=zipfile.ZipFile(io.BytesIO(z.read(f'{project}-{opt}-own-resume/accepted-column-1-day-{terminal_day}.zip')))
                restart.append(dict(platform=platform,project=project,opt=opt,first_day=first,
                                    suffix_records=len(resumed),all_record_fields_exact=exact,
                                    revision_excluded_fields_exact=physical(resumed)==physical(rows[first-1:]),
                                    exclusion_reason='Revision is an instance-local acceptance counter, resets at cold start; no physical field excluded',
                                    unmatched_original_dir_result_end_bytes_equal=z.read(prefix+'original/result.end')==z.read(f'{project}-{opt}-own-resume/original/result.end'),
                                    unmatched_original_dir_macro_bin_bytes_equal=z.read(prefix+'original/macro.bin')==z.read(f'{project}-{opt}-own-resume/original/macro.bin'),
                                    original_dir_comparison_disposition='NOT_A_TERMINAL_CHECK: candidate-full retains cut-day snapshot; compare actual same-day control/resume ZIP members',
                                    terminal_result_end_control_vs_resume_equal=control_zip.read('result.end')==resume_zip.read('result.end'),
                                    terminal_macro_bin_control_vs_resume_equal=control_zip.read('macro.bin')==resume_zip.read('macro.bin')))
                allsummary.append(dict(platform=platform,project=project,opt=opt,days=len(rows),
                    max_water_cm=max(map(abs,wr)),signed_water_cm=sum(wr),sum_abs_water_cm=sum(map(abs,wr)),
                    max_solute_mg_cm2=max(map(abs,sr)),signed_solute_mg_cm2=sum(sr),
                    water_origin_discontinuity_cm=max(continuity,default=D(0)),
                    solute_origin_discontinuity_mg_cm2=max(solcontinuity,default=D(0)),
                    daily_inventory_guard_pass=max(map(abs,wr))<=D('1e-10') and max(map(abs,sr))<=D('1e-10'),
                    full_Richards_residual='NOT_TESTED_MISSING_ACCEPTED_SUBSTEPS_FACE_FLUXES_AND_SINKS'))
    table('archive_members.csv',members);table('daily_independent_balances.csv',daily)
    save('inventory_results.json',allsummary);save('restart_results.json',restart)

    package=blob('integration/f-ci/nomacro-rc3-20261117/candidate-source.zip')
    z=zipfile.ZipFile(io.BytesIO(package)); manifest=json.loads(z.read('RELEASE_MANIFEST.json'))
    save('package_manifest_schema.json',manifest)
    assert SHA(package)=='cfcb0b5ab515dc8aeb8b5e5e2259556145f2129faf8116d1624e9438bd2f913e'
    package_checks=[]
    for p,digest in manifest['files'].items():
        bb=z.read(p);assert SHA(bb)==digest
        package_checks.append(dict(path=p,sha256=SHA(bb),manifest_match=True))
    table('package_file_checks.csv',package_checks)
    # Preserve complete source-line locators for architectural and numeric review.
    arch=[]
    for p in paths:
        if p.startswith('app/hybrid_water/') and p.endswith(('.py','.f90')):
            b=blob(p);text=b.decode('utf-8',errors='replace')
            for i,l in enumerate(text.splitlines()):
                if re.search(r'(raise (?:ValueError|RuntimeError)|error stop|S5[A-Z0-9]{6})',l):
                    arch.append(dict(source=p,line=i+1,statement=l.strip()))
    table('architecture_guard_and_codec_sites.csv',arch)
    save('input_identities.json',dict(pin=PIN,inputs=touched,
        independent_implementation_sha256=SHA(Path(__file__).read_bytes()),
        lexical_inventory_not_valid_feature_denominator=True))
    print(json.dumps(dict(archive_cohorts=len(allsummary),daily_records=len(daily),
        failed_daily_inventory_guards=[s for s in allsummary if not s['daily_inventory_guard_pass']],
        exact_restart_suffixes=sum(r['all_record_fields_exact'] for r in restart),
        original_units=len(units),lexical_reader_sites=len(sites),direct_calls=len(calls)),default=str))

if __name__=='__main__':main()
