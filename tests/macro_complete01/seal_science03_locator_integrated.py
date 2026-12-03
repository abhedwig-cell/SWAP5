"""Seal minimal locator integration, exact original controls and actual phase refusal."""
import hashlib,json,zipfile
from decimal import Decimal as D
from pathlib import Path
from run_science03 import REPO,RECORD,sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'locator-integrated19'
def load(p):return json.loads(Path(p).read_text())
def run():
    name='SCIENCE03_LOCATOR_INTEGRATED_EVIDENCE.zip';opened={};external={};artifacts={};profiles={}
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
        prior('SCIENCE03_BOUNDED_MEAN_SOURCE_EVIDENCE.zip')
        audit=load(RAW/'audit.json');assert audit['status'].startswith('INTEGRATED_LOCATOR_UNIFORM19')
        for opt in ('O0','O2'):
            build(load(RAW/(opt+'-build.json')),'uniform/'+opt)
            refresh=load(RAW/(opt+'-refresh.json'));assert refresh['public_modules_exact'] and refresh['unchanged_other_objects']==191
            assert refresh['previous']['source_sha256'] in external and refresh['previous']['object_sha256'] in external
            for kind in ('static-cold','grown-cold','phase-retry'):
                build(load(RAW/kind/(opt+'-build.json')),kind+'/'+opt)
                r=load(RAW/kind/(opt+'-result.json'));assert all(x['returncode']==0 and x['seconds']<20 for x in r['runs'])
            active=load(RAW/(opt+'-active-control.json'));assert active['native']['returncode']==0
            add('active/'+opt+'/exe',active['executable'],active['executable_sha256'])
            d=load(RAW/(opt+'-phase-temporal.json'));assert d['public_module_exact']
            for key in ('source','object','executable'):add('phase-diagnostic/'+opt+'/'+key,d[key],d[key+'_sha256'])
            assert float(d['temporal'][0][2])>1e300 and float(d['temporal'][1][2])<1
        tree(RAW,'raw')
        result=dict(status='DEFAULT_OFF_LOCATOR_BOUND_AND_FRESH_ADJACENT_RECEIPT_INTEGRATED_UNIFORM19_AND_SELECTED_SCIENTIFIC_GUARDS_QUALIFIED',
            source_parent='f3ec76f4a1',audit=audit,
            implementation='Minimal experimental locator body now reuses existing separately typed whole-source upper bound only at initial upper endpoint after exact grown-context/family binding. Strictly positive padded residual lower bound returns existing necessary bracket failure without any measured source/candidate; UNKNOWN/full-source fallback retains all paid work. An actual adjacent source query mints existing opaque fresh receipt with+1paid work. Reuse at final endpoint only when exact query day and ending paid prefix still match, then unchanged consumer rebinds origin/point/quadrature/context/prefix once. Any intervening work/query or wrong metadata retains actual fresh fallback. All final adjacent actual signs, terminal source/closure/phase/row/inventory/error/cap gates remain. No physical law/native codec/history/default flag change.',
            dependency='Exactly one locator body rebuilt in each existing registered O0/O2FMRcache. Public module bytes verified unchanged before reuse of191other actual source/object/module entries and compileridentity. No large backend compile or second runtime; all recipes and prior/current identities preserved. New adapter/fixture objects independently verified by existing cold builder before every link.',
            qualification='Same original16step nominal2^-19trajectory and fresh own reader match privately qualified stdout, all physical material diagnostic lines and all native owners exactly. FinalSHA20f0b7493650f8e966c3ad1b422c4465d0fa77f9040c738419df731f1734fd72. Static and shorter grown native checkpoint/direct/restored bytes match original accepted scientific baselines. Active and macropore-free controls stdout exact. Original full/halfphase refusal remains true at11737reportedsourcework, actualterrhuge; originalsmallerretry12886reportedwork has actualterr0.00583869353688and same accepted native retrySHA as prior. Every before/after trial and actual refusal owner exact. All model calls below20seconds and original material20000/64/256caps maintained.',
            independent='Identical current/private material data bind prior independent whole inventories and72SATcell/source/pool/SPD equation checks. Actual committed seven-grown event now has independent bounded real128source/Decimal100positive-tail qualification within native source uncertainty, with inherited subULP fixture mismatch retainedFAIL. No formalIEEE/all-quadrature/globalODE certificate claimed.',
            limitations='The physical experimental law remains defaultOFF, whole scientificRouteC. Closure time still outside independent continuum comparison interval; full time/history/grid/process/options/topology/dynamicgeometry/application/canonical qualification not complete. Original day66rootUNKNOWN. No original field period launched and no migration completion claim.',
            next='Continue actual temporal discretization qualification from the independent continuum benchmark. Use this same original source/context and bounded predeclared mesh refinement; retain real phase/budget refusal. Establish event/history convergence before any field admission. Reconcile canonical and remaining scientific/application gates only at their proper scope.',
            original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        q=RECORD/'SCIENCE03_LOCATOR_INTEGRATED_QUALIFICATION.json';q.write_text(json.dumps(result,indent=2)+'\n');add('qualification.json',q)
        for label in ('run_science03_locator_body_refresh.py','run_science03_locator_temporal.py',
            'audit_science03_locator_integrated.py','seal_science03_locator_integrated.py'):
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
        (RECORD/'SCIENCE03_LOCATOR_INTEGRATED_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
    finally:
        for z in opened.values():z.close()


if __name__=='__main__':run()
