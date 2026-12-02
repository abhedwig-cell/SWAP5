"""Bound the same-point evaluation ownership contract; no receipt implementation."""
import hashlib
import json
import math
import zipfile
from pathlib import Path
from run_science03 import REPO,RECORD,sha
from run_science03_cold_material import PREVIOUS

RAW=PREVIOUS.parent/'birth-plan-continuation'


def load(p):return json.loads(Path(p).read_text())


def run():
    name='SCIENCE03_SOURCE_OWNERSHIP_EVIDENCE.zip';opened={};external={};artifacts={};profiles={}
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
    try:
        prior('SCIENCE03_BIRTH_PLAN_EVIDENCE.zip')
        for opt in ('O0','O2'):
            d=load(RAW/(opt+'-diagnostic.json'));baseline=load(RAW/(opt+'-result.json'))
            assert d['public_modules_exact'] and d['diagnostics_only']
            assert d['native']['stdout']==baseline['runs'][0]['stdout'] and d['native']['seconds']<20
            lines=[t.split() for t in d['native']['stderr'].splitlines() if t.strip()]
            prep=next(t[1:] for t in lines if t[0]=='REFINE_PREPARATION_POINT');assert len(prep)==4
            final=[t for t in lines if t[0]=='REFINE_SOURCE_QUERY' and float(t[2])==float(prep[0])][-1]
            proof=[t[1:] for t in lines if t[0]=='REFINE_POINT_SOURCE_PROOF' and float(t[1])==float(prep[0])][-1]
            assert float(final[2])==float(prep[0]) and float(final[3])==float(prep[1])
            assert float(proof[0])==float(prep[0]) and float(proof[1])==float(prep[1])
            assert prep[2:]==['1.00000000000000000E+00','1.50000000000000000E+00']
            assert final[6:9]==['T','1','none'] and int(final[5])==2130
            assert all(math.isfinite(float(x)) for x in prep+proof)
            assert (float(prep[0])-(1+3*2**-19))*float(proof[2])<2e-15
            profiles[opt]=dict(point=prep,source_result=final[9:],source_proof=proof,
                final_fresh_source_work=2130,root_work=18692,preparation_start=18709,
                direct_refusal_checkpoint_sha256=baseline['retry_sha256'],seconds=d['native']['seconds'])
            add('raw/'+opt+'-diagnostic.json',RAW/(opt+'-diagnostic.json'))
            for e in {e['original']:e for e in d['replacements']}.values():
                add('private/'+opt+'/'+Path(e['source']).name,e['source'],e['source_sha256'])
                add('private/'+opt+'/'+Path(e['object']).name,e['object'],e['object_sha256'])
            add('executables/'+opt+'-diagnostic.exe',d['executable'],d['executable_sha256'])
            add('inputs/'+opt+'.txt',d['native']['argv'][1],d['input_sha256'])
            add('inputs/'+opt+'-checkpoint.bin',d['native']['argv'][3])
            for p in Path(d['folder']).rglob('*'):
                if p.is_file():add('raw/'+opt+'/'+p.relative_to(d['folder']).as_posix(),p)
        for key in ('point','source_result','source_proof','direct_refusal_checkpoint_sha256'):
            assert profiles['O0'][key]==profiles['O2'][key]
        labels=['src/process/macropore/mod_macropore_arrival_source.f90','src/runtime/mod_macropore_arrival_location.f90',
            'src/runtime/mod_macropore_arrival_preparation.f90','src/runtime/mod_macropore_arrival_phase_path.f90',
            'src/runtime/mod_macropore_arrival_interval.f90']
        source={label:sha(REPO/label) for label in labels}
        for label in labels:add('source/'+label,REPO/label,source[label])
        contract=dict(status='FOCUSED_SAME_POINT_SOURCE_EVALUATION_OWNERSHIP_CONTRACT_NOT_IMPLEMENTED',
            source_parent='a23de90ca8',source_sha256=source,profiles=profiles,
            physical_proof='The selected upper one-sided source is a deterministic function of exact accepted macro/history, exact reference configuration, node, endpoint day/wet, Kh, shape and both frozen quadrature arrays, together with the declared prepared-context horizon and error construction. It has no flux/state publication or mutable external forcing. Equal complete arguments under the pinned same-platform numerical environment give the same physical evaluation and uncertainty. The immutable birth-plan query preserves the literal chronological source. A second execution adds no new physical constraint; independent terminal native storage, lower source/rows, raw-reference/closure, phase path and whole inventory must still be evaluated.',
            scope='Only the default-OFF selected two-cell, fixed one-domain/default rational/Ksat/full-wall/zero-matrix-source grown arrival producer. No static/default route change, general contact law, dynamic geometry, accepted-history change, codec, flux reduction, tolerance, budget or temporal phase-gate waiver.',
            proposed_minimum='A stack-local private evaluation receipt minted only by a runtime producer that actually executes the native grown source at the final selected point. Locator final fresh query remains mandatory. The terminal preparer may consume that exact evaluation instead of executing the identical upper source again, only after all usual native geometry/constitutive/source-free gates and exact binding checks. No constructor accepts arbitrary caller-supplied source values. Empty/failed mint invalidates an old receipt; consumption or binding failure invalidates the receipt. No receipt is returned as accepted state or retained across the compound producer; none is serialized or stored globally.',
            identity_binding=['complete accepted macro/history bytes, including physics/source IDs, lineage, revision, node and activation epoch',
                'original soil parameter_set_id and full original matrix state used by the compound producer',
                'all reference configuration fields and both source/flux quadrature arrays, exact shapes and binary64 words',
                'terminal endpoint day and wet height, horizontal conductivity and shape factor, exact binary64 words',
                'the exact prepared-context horizon and native source route/error construction',
                'the current monotonically accounted proposal prefix: prior_work must equal the recorded mint-end counter; no counter reset or new budget pool'],
            error_binding='Retain the complete valid native source result and its existing rate_error/family certificate. Exact inputs and identity validation introduce no new numerical approximation. Propagate the original dt*rate_error into unchanged2e-15per-cell/CP gates; preserve2e-14independent total inventory. Independently reconstruct raw terminal reference and close the actual epoch through the existing fresh services. Different horizons or merely close floating inputs are not interchangeable under this receipt contract.',
            work_binding='Source kernel work is charged once when the receipt is minted, together with actual mint/binding work. Receiver must validate the exact mint-end prefix against the incoming prior_work before spending further work and charge all new native/binding work. Never add the already-paid kernel cost a second time; never omit, reset or refund a failed preflight/query. All root/preparation/raw-reference/closure/phase/remainder/fresh whole rows remain inside20000. Unknown complete source-evaluation counts stay explicitly unavailable, rather than fabricated. This is native trusted composition with the existing explicit prior_work contract, not a security claim against forged arbitrary API accounting.',
            required_controls=['empty or previously failed mint cannot produce preparation',
                'wrong owner, parameter identity, original matrix tuple, node, lineage/revision/epoch or physical/source identity refuses',
                'one-ULP day/wet/Kh/shape/config/quadrature change, wrong shapes and wrong context horizon refuse',
                'wrong/unpaid/reset prior_work and already-consumed receipt refuse without new source query or renewal',
                'fresh mint under too-small budget invalidates an old receipt; no candidate leaks',
                'ordinary fresh terminal evaluation and receipt consumption at the same point yield identical source/rows/reference/closure/physical owner; report the genuine work difference',
                'late genuine refusal, exact full-owner rollback and direct smaller retry, followed by own native restart O0/O2',
                'same current original retry continuation and selected static/grown/native/FMR/macro-free baselines,20seconds per route'],
            admission='The mathematical ownership contract is justified for exact arguments and the actual selected point matches bitwise O0/O2. Implementation, negative controls and admission have not been performed. No claim that saved duplicate work will complete the whole window or resolve later histories, time convergence or full application gates.',
            original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        p=RECORD/'SCIENCE03_SOURCE_OWNERSHIP_CONTRACT.json';p.write_text(json.dumps(contract,indent=2)+'\n');add('contract.json',p)
        for label in ('run_science03_refine_diagnostic.py','qualify_science03_source_ownership.py'):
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
        (RECORD/'SCIENCE03_SOURCE_OWNERSHIP_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
    finally:
        for z in opened.values():z.close()


if __name__=='__main__':run()
