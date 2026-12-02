"""Preserve literal private lower-point replay and independent sign-bound contract."""
import hashlib,json,zipfile
from decimal import Decimal as D
from pathlib import Path
from run_science03 import REPO,RECORD,sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'lower-sign'
def load(p):return json.loads(Path(p).read_text())
def run():
    name='SCIENCE03_LOWER_SIGN_CONTRACT_EVIDENCE.zip';opened={};external={};artifacts={};profiles={}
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
        prior('SCIENCE03_UPPER_FIRST_EVIDENCE.zip')
        for opt in ('O0','O2'):
            r=load(RAW/(opt+'-result.json'));a=load(RAW/(opt+'-audit.json'))
            assert r['native']['returncode']==0 and r['native']['seconds']<20
            assert a['status']=='EXACT_PRIVATE_LOWER_POSITIVE_SIGN_ANALYTICAL_BOUND_DIAGNOSTIC_PASS'
            assert D(a['lower_residual_bound'])>0 and D(a['lower_residual_bound'])<D(a['native_lower_residual'])
            capture=load(r['capture']);folder=Path(capture['folder'])
            assert sha(folder/'private-half-macro.bin')=='d51aa80b5a5e8d8d8c22e7631d79413eae0504f62d5a876b18e2f7f12be2a38f'
            assert sha(folder/'private-half-matrix.bin')=='204d57e2952518ecc732a9b5693c2883110f45f80d61b76d4d630c10191987e3'
            for label in ('source','object','executable','input'):add(opt+'/'+label,r[label],r[label+'_sha256'])
            for e in r['reused_objects']:
                add('sources/'+e['source'],REPO/e['source'],e['source_sha256'])
                add('objects/'+opt+'/'+Path(e['object']).name,e['object'],e['object_sha256'])
                for path,digest in e.get('modules',{}).items():add('modules/'+opt+'/'+Path(path).name,path,digest)
            profiles[opt]=dict(native_seconds=r['native']['seconds'],analytical_audit=a)
        assert profiles['O0']['analytical_audit']==profiles['O2']['analytical_audit']
        tree(RAW,'raw')
        result=dict(status='FOCUSED_CONTINUOUS_BIRTH_LOWER_SIGN_CONTRACT_AND_LITERAL_REPLAY_NOT_IMPLEMENTED',
            source_parent='93da43abd6',profiles=profiles,
            physical_definition='Retain the chronological frozen positive reference rule and continuous physical wall births. At endpoint theta_s let A=gamma*Smax/normal^alpha, D=8*shape*P*Kh/diameter^2. The source is D*wet^2/2 plus initial, historical-grown and pending max(Phi-Darcy,0) excesses. Bound positive excess by Phi without locating a contact cut; no flux or accepted state is produced by a sign bound.',
            historical_clock_proof='For affine frame deficit d(r)=d0+Delta*r and each positive source term with q=1-u^2, its own reference derivative is Cbase*width/sqrt(span)*sqrt(r)*Q(r), Q(r)=sum(seed*(1.5*z^alpha+alpha*Delta*r*q*z^(alpha-1))), z=d0+Delta*r*q, seed=w*u^2. Qprime has the sign of Delta because its bracket is 2.5*d0+(alpha+1.5)*Delta*r*q, bounded below by (1-alpha)*d0+(alpha+1.5)*d1 when Delta<0. Both endpoint Q values must be strictly positive with floating allowance. Thus own upper derivative uses max(Q0,Q1). After completion frozen positive roots have derivative <=Cbase*width/sqrt(span)*0.5*sum(w*z(1)^alpha). Sum the larger own/post bound over all frames plus the inherited initial root bound at first grown begin. This bounds all physical birth times through the query, not source atoms as physical walls.',
            past_excess_proof='Let dt=query-accepted>0, Tnew>=0 and E be current-plus-birth reference and time rounding allowance. Every historical birth has age>=dt. Gap<=Mhist*age+Tnew+E, so Phi<=A/2*(Mhist+(Tnew+E)/dt)^alpha*age_max^(alpha-0.5). The actual positive cut quadrature in sqrt(age) is bounded by twice total physical grown width times this Phi upper bound: (hi-lo)*hi <= hi^2-lo^2. Factor2 is retained to cover the actual frozen positive rule without assuming exact integration.',
            pending_excess_proof='The inherited future cache derivative upper plus 1.5*B*sqrt(dt)*sum(seed), its uniform mean error and roundoff bound the pending divided difference. The actual full-Phi rational map and partial-cut squared map both have Jacobian<=2. Hence pending excess<=2*pending_width*A*Mnew^alpha*dt^(alpha-0.5), with positive quadrature normalization allowance.',
            initial_and_row='Bound the inherited initial excess using the same analytic linear-Darcy positive-part integral evaluated at current reference upper. Add Darcy and all padded excess bounds. With a fresh native affine lower-cell row, L=dmass-dt*(max(lower_rate,0)+source_upper)-row_rounding>0 certifies the positive lower sign. It is an inequality, never a measured residual/source value.',
            proposed_minimum='Prepare a read-only historical derivative envelope in the existing opaque grown context, charging every frame/source term. An optional fallible point-bound query reuses its exact certified prefix and returns a distinct bound type, not a physical source result. Exact owner/config/node/horizon/point binding, failed/unavailable bound falls back to actual evaluation if remaining budget permits. Use upper-first preflight only in qualified scope. If L>0 it may seed safeguarded interpolation as a signed bound, every interior and final upper point remains a fresh actual source. Final reported adjacent signs must both be actual: if the lower endpoint still carries only a bound, evaluate it freshly before admission. Preserve final source receipt mint, all terminal/raw-reference/phase/rows/inventory gates and20000/64/256/20seconds limits.',
            scope='One literal process input, five grown upper frames, fixed one-domain/default rational/Ksat/zero-source two-cell family. Native decoder replay matches private lower query O0/O2 including actual4167 source work. Independent Decimal80 envelope uses native certified prefix/cache values with their allowances and separately reconstructs all frame derivative bounds. Finite diagnostic and analytic contract; no formal IEEE/libm/all-quadrature certificate, charged native implementation or actual new FMR window qualification yet.',
            qualification='Both checked/trapped O0 and plain O2 have exact replay and analytical audit. Conservative residual bound3.3153036651809677e-8 is below actual3.3153036691768113e-8. Full owner remains read-only. No original periods launched.',
            next='Implement the separately typed fallible charged bound minimally in scratch context, test exact point/identity/horizon/budget/fallback controls and native-vs-independent envelope, then qualify actual same-window FMR outcome and own restart. Do not waive actual adjacent signs or mandatory final fresh source.',
            original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        q=RECORD/'SCIENCE03_LOWER_SIGN_CONTRACT.json';q.write_text(json.dumps(result,indent=2)+'\n');add('contract.json',q)
        for label in ('run_science03_lower_sign.py','science03_lower_sign_probe.f90','audit_science03_lower_sign.py','seal_science03_lower_sign_contract.py'):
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
        (RECORD/'SCIENCE03_LOWER_SIGN_CONTRACT_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
    finally:
        for z in opened.values():z.close()


if __name__=='__main__':run()
