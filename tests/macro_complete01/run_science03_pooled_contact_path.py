"""Selected pooled contact paths from preserved native geometry and exact independent limits."""
import hashlib,json,struct,sys,zipfile
from pathlib import Path
from run_science03 import REPO,RECORD,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES

RAW=PREVIOUS.parent/'pooled-contact-path';RAW.mkdir(exist_ok=True)
MODULE=REPO/'src/process/macropore/mod_macropore_pooled_contact_path.f90'
PROBE=REPO/'tests/macro_complete01/science03_pooled_contact_path_probe.f90'

def selected_inputs():
    archive=RECORD/'SCIENCE03_WATER_SUPPORTED_GEOMETRY_EVIDENCE.zip'
    receipt=json.loads((RECORD/'SCIENCE03_WATER_SUPPORTED_GEOMETRY_PRESERVATION.json').read_text())
    assert sha(archive)==receipt['sha256']
    with zipfile.ZipFile(archive) as z:
        manifest=json.loads(z.read('MANIFEST.json'))['files']
        def actual(label):
            row=next(r for r in manifest if r['path']==label);data=z.read(row['member'])
            assert hashlib.sha256(data).hexdigest()==row['sha256']
            return data,row['sha256']
        a,ah=actual('raw/O0-geometry-state.bin');b,bh=actual('raw/O0-geometry-direct-next.bin')
        assert actual('raw/O2-geometry-state.bin')[0]==a and actual('raw/O2-geometry-direct-next.bin')[0]==b
        source,sourcehash=actual('source/science03_water_supported_geometry_probe.f90')
    def decode(data):
        assert data[:8]==b'S3WG0001' and struct.unpack_from('<ii',data,8)==(2,2) and len(data)==200
        assert struct.unpack_from('<ii',data,16)==(2,2)
        v=struct.unpack_from('<22d',data,24)
        return [list(v[12+i:16:2]) for i in range(2)],[list(v[16+i:20:2]) for i in range(2)]
    ca,wa=decode(a);cb,wb=decode(b);cases=[]
    def add(label,c0,c1,w0,w1,height=None):
        cases.append(dict(label=label,height=height or [1.]*len(c0),capacity_begin=c0,capacity_end=c1,water_begin=w0,water_end=w1))
    for domain in range(2):
        add(f'original_native_domain{domain+1}_own_capacity_followup',ca[domain],cb[domain],wa[domain],wb[domain])
        # Initial fixture endpoints are bound to the exact preserved original
        # MPVOLUME comparison caller. Only its pooled stock arithmetic is expanded.
        assert b'oldcap(:,1)=.04d0;oldcap(:,2)=.06d0' in source
        total=(.07,.03)[domain];oldwater=[max(0.,total-.06),min(total,.06)]
        add(f'original_source_domain{domain+1}_closure_contact',[.04,.06],ca[domain],oldwater,wa[domain])
        add(f'original_source_domain{domain+1}_reopening_contact',ca[domain],[.04,.06],wa[domain],oldwater)
    add('exact_fixed_capacity_rise',[.04,.04],[.04,.04],[0.,.01],[.03,.04])
    add('exact_fixed_capacity_recession',[.04,.04],[.04,.04],[.03,.04],[0.,.01])
    add('always_absent_middle_cell',[.05,0.,.05],[.05,0.,.05],[0.,0.,.025],[.025,0.,.05],[.5,1.,2.])
    add('sub_binary64_domain_sum_pocket',[.05,.05],[.05,.05],[2.**-60,.05],[2.**-59,.05])
    c=[.01]*112;w0=[0.]*112;w1=[0.]*112;w0[-1]=.005;w1[-2]=.005;w1[-1]=.01
    add('112_cells_one_crossed_seam',c,c,w0,w1)
    identities=dict(archive=archive.name,archive_sha256=receipt['sha256'],native_accepted_sha256=ah,native_followup_sha256=bh,
        original_comparison_caller_sha256=sourcehash,scope='Actual preserved component bytes plus explicitly named source-derived/control endpoints; no original field trajectory.')
    return cases,identities,a,b,source

def run(opt):
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir();worker=Path(RES[opt]['path'])/f'worker-science03-pooled-contact-path-{number:03d}';worker.mkdir()
    cases,identities,a,b,source=selected_inputs();fixture=dest/'input.txt'
    for p in (MODULE,PROBE):(dest/('before-'+p.name)).write_bytes(p.read_bytes())
    text=[str(len(cases))]
    for c in cases:
        text.append(str(len(c['height'])))
        for key in ('height','capacity_begin','capacity_end','water_begin','water_end'):text.append(' '.join(format(v,'.17g') for v in c[key]))
    fixture.write_text('\n'.join(text)+'\n')
    for name,data in (('accepted-native.bin',a),('followup-native.bin',b),('original-comparison-caller.f90',source)):(dest/name).write_bytes(data)
    (dest/'selection.json').write_text(json.dumps(dict(cases=cases,identities=identities),indent=2)+'\n')
    flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-I'+str(worker),'-J'+str(worker)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    obj=worker/'contact.o';exe=worker/'contact.exe'
    r=dict(folder=str(dest),source=str(MODULE),source_sha256=sha(MODULE),probe=str(PROBE),probe_sha256=sha(PROBE),
        compiler_sha256=sha(COMPILER),input=str(fixture),input_sha256=sha(fixture),selection=cases,input_identities=identities,flags=flags)
    def persist():(dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
    r['compile_module']=command([COMPILER,*flags,'-c',MODULE,'-o',obj],worker);persist();assert r['compile_module']['returncode']==0,r['compile_module']
    r['compile_probe_and_link']=command([COMPILER,*flags,PROBE,obj,'-o',exe],worker);persist();assert r['compile_probe_and_link']['returncode']==0,r['compile_probe_and_link']
    r.update(object=str(obj),object_sha256=sha(obj),executable=str(exe),executable_sha256=sha(exe),modules={str(p):sha(p) for p in worker.glob('*.mod')})
    r['trial']=command([exe,fixture],dest);persist();assert r['trial']['returncode']==0,r['trial']
    assert r['trial']['seconds']<20 and 'POOLED_CONTACT_PATH_PASS' in r['trial']['stdout']
    r.update(component_only=True,linked_to_current198_runtime=False,native_codec_added=False,production_default_changed=False,model_period_invocations=0,full_macro_goal_achieved=False)
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,'SELECTED_POOLED_CONTACT_PATH_PASS',r['trial']['seconds'])

if __name__=='__main__':run(sys.argv[1])
