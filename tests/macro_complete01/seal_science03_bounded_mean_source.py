"""Seal derived bounded physical mean source, native uncertainty and real work controls."""

import hashlib,json,zipfile

from decimal import Decimal as D

from pathlib import Path

from run_science03 import REPO,RECORD,sha

from run_science03_cold_material import PREVIOUS

RAW=PREVIOUS.parent/'seven-event';MEAN=PREVIOUS.parent/'mean-contract'

def load(p):return json.loads(Path(p).read_text())

def run():

    name='SCIENCE03_BOUNDED_MEAN_SOURCE_EVIDENCE.zip';opened={};external={};artifacts={};profiles={}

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

    def add_source(label,relative,digest):

        p=REPO/relative

        if sha(p)!=digest:

            assert digest in external

            owner,member=external[digest];data=opened[owner].read(member)

            assert hashlib.sha256(data).hexdigest()==digest

            folder=RAW/'archived-source';folder.mkdir(exist_ok=True);p=folder/(digest+'.f90')

            if p.exists():assert p.read_bytes()==data

            else:p.write_bytes(data)

        add(label,p,digest)

    def tree(root,label):

        for p in root.rglob('*'):

            if p.is_file():add(label+'/'+p.relative_to(root).as_posix(),p)

    def build(b,label):

        for e in b['objects']:

            add_source('source/'+e['source_sha256']+'/'+e['source'],e['source'],e['source_sha256'])

            add('objects/'+label+'/'+Path(e['object']).name,e['object'],e['object_sha256'])

            for path,digest in e.get('modules',{}).items():add('modules/'+label+'/'+Path(path).name,path,digest)

        if 'executable' in b:

            add('executables/'+label+'.exe',b['executable'],b['executable_sha256'])

            for mod,digest in b.get('modules',{}).items():add('modules/'+label+'/'+mod,Path(b['executable']).parent/mod,digest)

    try:

        prior('SCIENCE03_MEAN_CONTRACT_EVIDENCE.zip')
        profiles={}
        for opt in ('O0','O2'):
            audit=load(RAW/(opt+'-bounded-audit.json'));assert audit['native_physical_contract_passed'] and not audit['old_fixture_target_passed']
            r=load(RAW/(opt+'-bounded-oracle.json'));assert all(x['native']['returncode']==0 and x['native']['seconds']<20 for x in r['results'])
            assert audit['profiles']['seven']['work']==17605 and audit['profiles']['five']['work']==14388
            assert audit['profiles']['seven']['plan']['charged_preparation']==1155
            assert audit['profiles']['seven']['plan']['charged_terms']==3515
            for key in ('source','executable'):add('oracle/'+opt+'/'+key,r[key],r[key+'_sha256'])
            add('oracle/'+opt+'/rule',r['rule'],r['rule_sha256'])
            negatives=load(RAW/(opt+'-bounded-negative-controls.json'))
            assert all(x['native']['returncode']!=0 and 'independent source-work cap' in x['native']['stderr'] for x in negatives)
            profiles[opt]=audit
        assert profiles['O0']==profiles['O2']
        tree(RAW,'raw/seven-event')
        result=dict(status='BOUNDED_POSITIVE_MEAN_SOURCE_SEVEN_GROWN_INDEPENDENT_CELL_POOL_AND_NATIVE_UNCERTAINTY_QUALIFIED_SUBULP_TARGET_RETAINED_FAIL',
            source_parent='d8572a1968',profiles=profiles,
            implementation='Independent real128 oracle only. A paid immutable positive scaled Taylor plan summarizes48older completed chronological roots, excluding the last accepted growing/current partial frame. Whole-age tail follows geometric ratio0.241672... and concave Holder source inequality. Degree22with one omitted coefficient;1155paid constructor work includes3certificate stages. Every polynomial term actually evaluated is charged. Stop at first degree meeting fixed source bound, never reinterpreting a quadrature source atom as a physical contact wall. Exact stable full cut queries, last accepted/current partial source and physical integrals retained. Add1e-26compression reserve inside existing1e-24coarse/fine criterion; no tolerance/cap/physics/default/state change.',
            qualification='Actual seven-grown private half-owner and pending event complete at17605actual source work,16totalcreatedboxes,0youngcutiterations; original five-grown control14388work versus17471full stable.264young queries evaluate3515polynomialterms and full last/current contributions. Decimal100 verifies all native positive coefficients,rho,target,source sensitivity and tail accounting; exactO0/O2. Limit one below each measured complete source genuinely refuses without final source result. Original failed full/poly4/other-map evidence remains immutable. Every native/oracle invocation below20seconds;20k/64/256caps unchanged.',
            physical='Independent upper source differs3.484498920305824e-18rate=0.50216921725ULP from native, oneULP between rounded results. Inherited2e-18absolute target remains explicitly FAIL. Actual amountdifference1.0594512970652e-24cm is within native uncertainty3.3944306511104e-22cm. Independent per-cell/pool residuals are about2.44e-18cm or less and pass2e-15cm; totalinventory passes2e-14cm. This finite real128/Decimal100 and analytic real-arithmetic compression proof is not a formal IEEE/libm/all-quadrature/globalODE certificate.',
            next='Integrate only the already privately qualified upper bracket bound and fresh final adjacent source receipt in default-OFF working locator. Rebuild that body with verified unchanged public module bytes and exact provenance, then qualify same original uniform19native route and own reader against private bytes, selected static/grown controls and true phase refusal/rollback/directretry. Whole time/grid/process/options/topology/history/canonical/original field gates remain open.',
            original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        q=RECORD/'SCIENCE03_BOUNDED_MEAN_SOURCE_QUALIFICATION.json';q.write_text(json.dumps(result,indent=2)+'\n');add('qualification.json',q)
        for label in ('science03_bounded_mean_source_oracle.f90','audit_science03_bounded_mean_source.py',
            'run_science03_seven_bracket_oracle.py','seal_science03_bounded_mean_source.py'):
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

        (RECORD/'SCIENCE03_BOUNDED_MEAN_SOURCE_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))

    finally:

        for z in opened.values():z.close()





if __name__=='__main__':run()

