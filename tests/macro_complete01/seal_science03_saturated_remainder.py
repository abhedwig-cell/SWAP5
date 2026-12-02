"""Preserve own fixed endpoint and the independent analytic temporal discriminator."""
import hashlib,json,zipfile
from decimal import Decimal as D
from pathlib import Path
from run_science03 import REPO,RECORD,sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'saturated-remainder'
def load(p):return json.loads(Path(p).read_text())
def run():
    name='SCIENCE03_SATURATED_REMAINDER_EVIDENCE.zip';opened={};external={};artifacts={};profiles={}
    def prior(archive):
        if archive in opened:return
        assert sha(RECORD/archive)==load(RECORD/archive.replace('_EVIDENCE.zip','_PRESERVATION.json'))['sha256']
        z=zipfile.ZipFile(RECORD/archive);opened[archive]=z
        for r in json.loads(z.read('MANIFEST.json'))['files']:
            owner=r.get('archive',archive)
            if owner!=archive:prior(owner)
            external[r['sha256']]=(owner,r['member'])
    def add(label,path,digest=None):
        if digest:assert sha(path)==digest,str(path)
        artifacts[label]=Path(path)
    def tree(root,label):
        for p in root.rglob('*'):
            if p.is_file():add(label+'/'+p.relative_to(root).as_posix(),p)
    def build(b,label):
        for e in b['objects']:
            add('source/'+e['source'],REPO/e['source'],e['source_sha256'])
            add('objects/'+label+'/'+Path(e['object']).name,e['object'],e['object_sha256'])
            for path,digest in e.get('modules',{}).items():add('modules/'+label+'/'+Path(path).name,path,digest)
        if 'executable' in b:
            add('executables/'+label+'.exe',b['executable'],b['executable_sha256'])
            for mod,digest in b.get('modules',{}).items():add('modules/'+label+'/'+mod,Path(b['executable']).parent/mod,digest)
    try:
        prior('SCIENCE03_LOWER_BOUND_INTEGRATED_EVIDENCE.zip')
        continuum=load(RAW/'continuum-envelope.json')
        assert D(continuum['interval_width_days'])<D('3.4e-9')
        assert D(continuum['upper_contact_moisture_lower'])<1
        assert all(D(r['excess_above_continuum_upper'])>0 for r in continuum['observed'])
        for opt in ('O0','O2'):
            r=load(RAW/(opt+'-result.json'));a=load(RAW/(opt+'-audit.json'))
            assert r['status']=='SATURATED_REMAINDER_FIXED_ENDPOINT_AND_OWN_RESTART_EXACT'
            assert all(x['returncode']==0 for x in r['runs']) and len(a['records'])==15
            assert a['files']['write/final.bin']==a['files']['read/final.bin']=='499d8061a5ca3de4e23487329714bd33b095a7b79535ba74950ce956804486ec'
            for run in r['runs']:
                for before in Path(run['argv'][-1]).glob('step*-before.bin'):
                    assert before.read_bytes()==before.with_name(before.name.replace('-before','-after')).read_bytes()
            assert max(x['seconds'] for x in r['runs'])<20
            build(load(RAW/(opt+'-build.json')),'native/'+opt)
            profiles[opt]=dict(audit=a,max_native_seconds=max(x['seconds'] for x in r['runs']))
        assert profiles['O0']['audit']==profiles['O2']['audit']
        tree(RAW,'raw')
        result=dict(status='OWN_FIXED_ENDPOINT_SAT_REMAINDER_AND_RESTART_QUALIFIED_ANALYTIC_CONTACT_TIME_REFERENCE_EXPOSES_NONZERO_TEMPORAL_ERROR',
            source_parent='da5fbea075',profiles=profiles,continuum_envelope=continuum,
            native='From the exact source-bound accepted own checkpoint, three nominal2^-17 SAT proposals reach exactly1+2^-15. Separate reader starts from the first new SAT checkpoint and produces exact final native bytes; O0/O2 exact. Fully saturated signed geometric wet+dry Darcy fluxes, analytic SPD2x2 pressure equations, both cell rows and pool/total inventory are independently checked in Decimal80 for15 emitted physical proposal intervals per profile. No accepted owner mutation during any trial.',
            time='This is an explicitly mixed mesh: initial2^-18 proposal, a true phase refusal, two2^-19 retries and three2^-17 SAT proposals, each FMR committing its fine half state. Final pressures/stocks differ from the earlier four-proposal endpoint by about5e-16cm/3e-17cm while upper closure time differs8.9091973532e-7days and closed reference differs1.21465305296e-11. Neither uniform eight-step refinement nor temporal convergence is claimed.',
            independent_continuum='A new analytical comparison benchmark eliminates the saturated lower-cell constraint and global inventory, derives the rational-retention scalar arrival equation, and bounds all continuous-birth Phi excesses with positive source/velocity bounds. The moisture-dependent upper Darcy factor is retained between its analytically derived positive minimum and1; lower SAT factor1. Bootstrap positivity gives a viable rectangle and contact velocity<=1/C. Exact rational/logarithmic comparison integrals enclose continuum arrival at roughly6.573400126e-6 to6.576770399e-6days after the original fixture start. Mixed native closure remains at least6.0561051609e-7days above the upper comparison bound. Symbolic comparison plus Decimal80 evaluation/explicit seed padding, not a formal IEEE/libm certificate or an original day66 root proof.',
            retained_negative='The first unweighted-Darcy comparison omitted the native moisture factor and was not admitted; its exact script/result are retained with the corrected derivation. This changed only the independent benchmark, not native physics. Existing independent source fixture sub-ULP target FAIL remains recorded in prior evidence; native physical criteria stay unchanged.',
            next='Use this independent continuum arrival interval to qualify a single globally finer trajectory from the original fixture beginning, with explicit event/closed-history comparisons, native O0/O2 rollback/restart and unchanged20000work/64roots/256boxes/20seconds. Preserve genuine phase/budget refusal rather than accepting a physical-endpoint-only match. If it refuses, target only the identified source-work frontier; no broad solver campaign. General history/time/grid/options/topology/dynamic-geometry and original/canonical/full/independent applications remain open.',
            original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        q=RECORD/'SCIENCE03_SATURATED_REMAINDER_QUALIFICATION.json';q.write_text(json.dumps(result,indent=2)+'\n');add('qualification.json',q)
        for label in ('run_science03_saturated_remainder.py','science03_saturated_remainder_probe.f90',
            'audit_science03_saturated_remainder.py','run_science03_continuum_arrival_envelope.py','seal_science03_saturated_remainder.py'):
            add('runners/'+label,REPO/'tests/macro_complete01'/label)
        files=[];written=set()
        with zipfile.ZipFile(RECORD/name,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            for label,p in sorted(artifacts.items()):
                data=p.read_bytes();digest=hashlib.sha256(data).hexdigest();row=dict(path=label,sha256=digest,size=len(data))
                if digest in external:row['archive'],row['member']=external[digest]
                else:
                    row['member']='blobs/'+digest
                    if digest not in written:z.writestr(row['member'],data);written.add(digest)
                files.append(row)
            z.writestr('MANIFEST.json',json.dumps(dict(files=files),indent=2)+'\n')
        with zipfile.ZipFile(RECORD/name) as z:
            for row in files:
                data=(opened[row['archive']] if 'archive' in row else z).read(row['member'])
                assert len(data)==row['size'] and hashlib.sha256(data).hexdigest()==row['sha256']
        receipt=dict(archive=name,sha256=sha(RECORD/name),bytes=(RECORD/name).stat().st_size,logical_files=len(files),
            new_blobs=len(written),external_files=sum('archive' in r for r in files),
            verification='All actual new/external members read and SHA256-checked; all owner archives SHA256-checked.',full_macro_goal_achieved=False)
        (RECORD/'SCIENCE03_SATURATED_REMAINDER_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
    finally:
        for z in opened.values():z.close()


if __name__=='__main__':run()
