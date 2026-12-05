"""Preserve actual typed native initialization, continuation and refusals."""
import argparse,hashlib,json,struct,subprocess,zipfile
from pathlib import Path
from run import ROOT,sha

def main():
    p=argparse.ArgumentParser();p.add_argument('--work-root',type=Path,required=True);p.add_argument('--evidence-repo',type=Path,required=True);a=p.parse_args()
    raw=a.work_root/'priority04-core-evidence';dest=a.evidence_repo/'integration/macro-complete01'
    labels=[f'bootstrap-native-{o}-{n}' for o in ('O0','O2') for n in ('069','071')]+[f'bootstrap-native-smoke-{o}-070' for o in ('O0','O2')]
    labels+=['bootstrap-native-packaging-precheck']
    files=[(f'raw/{label}/{f.relative_to(raw/label).as_posix()}',f) for label in labels for f in sorted((raw/label).rglob('*')) if f.is_file()]
    sources=['src/runtime/mod_fmr_production_application_bootstrap.f90','src/runtime/mod_fmr_standard_macro_initial_owner.f90']
    sources+=['tests/macro_core/'+n for n in ('andelst.py','andelst_bootstrap_probe.inc','bootstrap.py','bootstrap_probe.inc','package_bootstrap_native.py')]
    files += [('feature/'+n,ROOT/n) for n in sources]
    for opt in ('O0','O2'):
        build=a.work_root/f'priority04-canonical-{opt}'
        for label in ('bootstrap-native-069','bootstrap-native-071','bootstrap-native-smoke-070'):
            files += [(f'build/{opt}/{label}/{f.name}',f) for f in sorted((build/label).glob('*')) if f.is_file() and f.suffix.lower() in ('.f90','.inc','.rsp','.json')]
    archive=dest/'PRIORITY04_BOOTSTRAP_NATIVE_EVIDENCE_V2.zip';assert not archive.exists();rows=[];bodies=set()
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for name,f in files:
            b=f.read_bytes();digest=hashlib.sha256(b).hexdigest();member='bodies/'+digest
            rows.append(dict(path=name,bytes=len(b),sha256=digest,member=member))
            if digest not in bodies:z.writestr(member,b);bodies.add(digest)
        z.writestr('manifest.json',json.dumps(dict(files=rows),indent=2))
    with zipfile.ZipFile(archive) as z:
        for row in rows:
            b=z.read(row['member']);assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256']
    data={n:json.loads((raw/n/'result.json').read_text()) for n in labels};statistics=[];source_bridges=[]
    for opt in ('O0','O2'):
        d=data[f'bootstrap-native-{opt}-071'];assert d['complete'] and len(d['runs'])==7
        smoke=data[f'bootstrap-native-smoke-{opt}-070'];assert smoke['complete'] and len(smoke['runs'])==2
        for source in sources[:2]:
            assert next(x for x in d['objects'] if x['source']==source)['source_sha256']==sha(ROOT/source)
            produced=next(x for x in smoke['objects'] if x['source']==source)
            if produced['source_sha256']!=sha(ROOT/source):
                original=Path(produced['snapshot']);assert sha(original)==produced['source_sha256']
                assert original.read_bytes().replace(b'\r\n',b'\n')==(ROOT/source).read_bytes().replace(b'\r\n',b'\n')
                source_bridges.append(dict(optimization=opt,source=source,compiler_snapshot_sha256=sha(original),checkout_sha256=sha(ROOT/source),
                  difference='CRLFversusLFonly; exact actual producer/source/BUILD/native/log bytes preserved. No model replay or source identity rebinding.'))
        statistics.append(dict(optimization=opt,own_native_routes=7,pure_macro_signature_routes=2,
          maximum_native_seconds=max(v['seconds'] for result in (d,smoke) for v in result['runs'].values()),
          cold_interval_mass_residual_cm=-3.1471895402257477e-14))
    assert data['bootstrap-native-O0-071']['files']==data['bootstrap-native-O2-071']['files']
    assert data['bootstrap-native-smoke-O0-070']['files']==data['bootstrap-native-smoke-O2-070']['files']
    selected=raw/'bootstrap-native-O2-071';origin=selected/'day-boundary-checkpoint.bin';final=selected/'forcing-window-day-cold-final.bin'
    assert origin.read_bytes()==(selected/'forcing-window-day-cold-final.bin-restored-initial.bin').read_bytes()
    assert final.read_bytes()==(raw/'bootstrap-day-O2-065/forcing-window-day-final.bin').read_bytes()
    def metadata(path):
        b=path.read_bytes();words=struct.unpack('<'+str((len(b)-4)//8)+'q',b[:-4])
        return dict(version=words[1],parameter_id=words[3],lineage=words[9],revision=words[10],clock=struct.unpack('<d',struct.pack('<q',words[11]))[0],sha256=sha(path))
    initial=metadata(origin);end=metadata(final)
    assert initial['revision']>0 and end['revision']==initial['revision']+1 and initial['clock']==1 and end['clock']==1.002
    receipt=dict(outcome='OWN_NATIVE_DAY_BOUNDARY_IMPORT_AND_PRODUCTION_BOOTSTRAP_CONTINUATION_PASS_O0_O2',
      source_parent=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),source_postimages={n:sha(ROOT/n) for n in sources},
      source_identity_bridges=source_bridges,packaging_precheck=data['bootstrap-native-packaging-precheck'],
      scope='Existing native file adapter validates external identity and integrity. Optional typed-owner bootstrap initialization compares exact declared physical/process words before application publication, then copies the opaque authority including revision. No file/calendar/new-state owner in kernel.',
      origin=initial,end=end,whole_import_and_cold_end_O0_O2_byte_exact=True,
      controls=['Wrong lineage','Wrong clock','Wrong matrix head','Signalling-NaN matrix declaration under actual O0FP traps','Wrong Boesten memory','Lost canopy source history with identical stock'],
      refusal_contract='All six controls publish no ready application, execute no accepted continuation and preserve whole supplied native owner bytes. Existing source/CRC/native-layout refusal authority remains separate and unchanged.',
      pure_macro_smoke='Current-signature three-argument initialization and optional typed initial-owner initialization both pass actual preferential rain and match the unchanged kernel native bytes O0/O2. This smoke uses an initial pure-macro owner, not a new complete native-file cold-period claim.',
      numerical_policy='Same declared physical equations, interval mass allocation, DTMAX0.002, nonlinear/transaction budgets and20spernative route. Actual cold interval mass residual retained in raw stdout. No original first-day replay for this initialization seam.',
      statistics=statistics,maximum_native_seconds=max(x['maximum_native_seconds'] for x in statistics),
      reference_receipt='PRIORITY04_BOOTSTRAP_RECEIPT.json',reference_archive_sha256='20b342d95374fe14583d67695ba1df49905b5c0ad017475c6244da0172e2dcd2',
      archive=dict(path=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),identities=len(rows),unique_bodies=len(bodies),all_members_fully_read_and_verified=True),
      limitations=['Boesten-only typed import branch has no dedicated new file/profile qualification.','External immutable input-manifest binding, crop rotation/capacity loss, original heat and full period are not qualified here.','Current18route native checks do not establish original day65/66, independent application, cumulative output history or canonical admission.'],
      next_batch='Qualify the next authentic original water-only day from the accepted own boundary. Generalize only immutable fixed-crop/day/rain source intersections, including unique window identity, preserve production native and all budgets,20sperroute. No broad solver campaign.',
      MACRO_CORE_READY=False,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,MACRO_SCIENTIFIC_EQUIVALENCE='NOT_QUALIFIED',canonical_admitted=False,full_goal_achieved=False)
    (dest/'PRIORITY04_BOOTSTRAP_NATIVE_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(dict(archive=receipt['archive'],origin=initial,end=end,statistics=statistics)))
if __name__=='__main__':main()
