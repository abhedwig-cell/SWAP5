"""Independent word-layout/actual-stock audit, plus source-bound old-host preservation."""
import json,struct,sys,hashlib
from fractions import Fraction as F
from pathlib import Path
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
from run_science03_pooled_stock_native import archive_bytes
ROOT=PREVIOUS.parent;RAW=ROOT/'pooled-stock-native'

def load(p):return json.loads(Path(p).read_text())
def parse(data):
    words=struct.unpack('<'+'q'*(len(data)//8),data);p=0
    def ints(n):
        nonlocal p
        v=list(words[p:p+n]);p+=n;return v
    def reals(n):return [struct.unpack('<d',struct.pack('<q',x))[0] for x in ints(n)]
    magic,schema,nd,n,np,nf,nc=ints(7);assert magic==int('53354D4857303031',16) and schema==3
    bottoms=ints(nd);sorp=reals(nd*n);refs=reals(nd*n);age=reals(nd*n);capacity=reals(nd*n);water=reals(nd*n);dynamic=reals(n)
    hs,physics,source,lineage,revision=ints(5);day=reals(1);epochs=ints(n)
    common=reals(n);matrix=reals(n);begin=reals(n)
    identity,top=ints(2);path_bottom=ints(nd);height=reals(n)
    assert hs==schema and identity==1 and top==1 and path_bottom==bottoms and np==0
    frames=[]
    for j in range(nf):
        node,frameid,epoch=ints(3);time=reals(4)
        vectors={name:reals(nd) for name in ('capacity_begin','capacity_end','lower_begin','lower_end','upper_begin','upper_end','water_begin','water_end')}
        assert node==j%n+1 and frameid==j+1
        for endpoint in ('begin','end'):
            for d in range(nd):
                c=vectors['capacity_'+endpoint][d];w=vectors['water_'+endpoint][d]
                assert 0<=w<=c and vectors['lower_'+endpoint][d]==0
                assert vectors['upper_'+endpoint][d]==w/c*height[node-1]
        frames.append(dict(node=node,frameid=frameid,epoch=epoch,time=time,**vectors))
    closed=[]
    for _ in range(nc):
        node,epoch=ints(2);values=reals(3);rule=ints(1)[0];closed.append(dict(node=node,epoch=epoch,values=values,rule=rule))
    assert p==len(words)==13+nd+5*n+5*nd*n+(7+6*nd)*nf+6*nc+2+nd+n+2*nd*nf
    for node in range(1,n+1):
        f=frames[nf-n+node-1]
        assert f['capacity_end']==capacity[(node-1)*nd:node*nd] and f['water_end']==water[(node-1)*nd:node*nd]
    return dict(words=len(words),schema=schema,domains=nd,nodes=n,identity=identity,frames=frames,closed=closed,water=water,capacity=capacity)

def run():
    profiles={}
    for opt in ('O0','O2'):
        r=load(RAW/(opt+'-result.json'));folder=Path(r['folder'])
        data=(folder/'schema3.bin').read_bytes();assert data==(folder/'schema3-cold.bin').read_bytes()
        parsed=parse(data);assert not parsed['closed'] and parsed['words']==143
        closed=parse((folder/'schema3-closed-format.bin').read_bytes());assert closed['words']==149 and len(closed['closed'])==1 and closed['closed'][0]['rule']==1010
        endpoint=(folder/'original-geometry.bin').read_bytes();v=struct.unpack_from('<22d',endpoint,24)
        assert parsed['capacity']==list(v[12:16]) and parsed['water']==list(v[16:20])
        f0,f1=parsed['frames'][2:4];capacity=[F.from_float(f['capacity_begin'][1])/2+F.from_float(f['capacity_end'][1])/2 for f in (f0,f1)]
        total=sum(F.from_float(f['water_begin'][1])+F.from_float(f['water_end'][1]) for f in (f0,f1))/2
        assert total<=capacity[1] # Actual pooled top contact is dry at the midpoint.
        assert (folder/'legacy-roundtrip-001.bin').read_bytes()==(folder/'legacy1.bin').read_bytes()
        for i,record in enumerate(r['input_records'],2):
            old,row=archive_bytes(record['archive'],record['label'])
            assert old==Path(record['local']).read_bytes()==(folder/f'legacy-roundtrip-{i:03d}.bin').read_bytes()
        warm=r['runs']['warm'];cold=r['runs']['cold'];assert warm['seconds']<20 and cold['seconds']<20
        assert warm['stdout'].count('SCHEMA3_REFUSAL')==8 and 'SCHEMA3_CLOSED_FORMAT_PASS' in warm['stdout']
        assert r['old_affine_reference_refuses_schema3']
        b=load(ROOT/'pooled-stock-host'/(opt+'-dependency-build.json'));assert b['all198_fresh'] and len(b['objects'])==198
        assert b['configuration_guard_body_only_exact_module']
        cfg=next(e for e in b['objects'] if e['source']=='src/runtime/mod_fmr_macropore_configuration.f90')
        prior_cfg=b['configuration_guard_prior']
        assert list(cfg['modules'].values())==list(prior_cfg['modules'].values())
        for module,h in {**cfg['modules'],**prior_cfg['modules']}.items():assert sha(module)==h
        for entry in b['objects']:
            assert entry['fresh_current_abi'] and sha(REPO/entry['source'])==entry['source_sha256']
            assert entry['recipe']['returncode']==0 and entry['recipe']['seconds']<entry['compiler_preparation_timeout_seconds']
        host=load(ROOT/'pooled-stock-host-preservation'/(opt+'-result.json'));assert host['all_old_context_native_bytes_exact'] and host['cap']==18465
        oldbytes,_=archive_bytes('SCIENCE03_ARRIVAL_GROUP_RUNTIME_EVIDENCE.zip',f'raw/arrival-group-runtime-recovery/{opt}-result.json')
        old=json.loads(oldbytes)
        assert host['cap']==old['cap'] and host['retry_owner_sha256']==old['retry_owner_sha256']
        assert host['own28_sha256']==old['own18_sha256'] and host['own29_sha256']==old['own19_sha256']
        for label in ('retry','native'):assert host['programs'][label]['source_sha256']==old['programs'][label]['source_sha256']
        for trial in host['runs'].values():assert trial['returncode']==0 and trial['seconds']<20
        source_rows=[x.split() for x in host['runs']['retry-reject-retry']['stdout'].splitlines() if x.lstrip().startswith('FMR_SOURCE ')]
        assert [int(x[1]) for x in source_rows]==[18466,18338] and source_rows[0][3]=='arrival-vertical-budget'
        guards=load(ROOT/'pooled-stock-host-preservation'/(opt+'-guard-result.json'));assert 'SCHEMA3_CURRENT198_SOURCE_IDENTITY_GUARDS_PASS' in guards['trial']['stdout'] and guards['trial']['seconds']<20
        configuration=load(ROOT/'pooled-stock-configuration'/(opt+'-result.json'))
        assert configuration['actual_old_FMR_native_roundtrip_exact'] and configuration['synthetic_schema3_is_identity_negative_only']
        assert configuration['trial']['seconds']<20 and 'OLD_FMR_CONFIG_REFUSES_SYNTHETIC_SCHEMA3_SAME_PHYSICS_SOURCE_IDS_PASS' in configuration['trial']['stdout']
        profiles[opt]=dict(schema3_sha256=sha(folder/'schema3.bin'),schema3_closed_format_sha256=sha(folder/'schema3-closed-format.bin'),
            prechange_schema1_sha256=sha(folder/'legacy1.bin'),original_schema2_components_exact=8,parsed=parsed,
            retry_owner_sha256=host['retry_owner_sha256'],own28_sha256=host['own28_sha256'],own29_sha256=host['own29_sha256'],
            full198_fresh=True,old_source_identity_guards_pass=True,old_FMR_configuration_refuses_schema3=True)
    assert profiles['O0']==profiles['O2']
    result=dict(status='SCHEMA3_ACTUAL_STOCK_NATIVE_WORDS_AND_FRESH198_OLD_CONTEXT_REFUSAL_RETRY_COLD_PRESERVED_O0_O2',profiles=profiles,
        scope='Schema3 component codec and exact source-derived capacity/stock history. Explicit closed-epoch format metadata control is manufactured; it is not a physical saturation cycle. Old full-host actual refusal/retry/own-cold context retains exact prior native bytes after all198 fresh ABI compiles.',
        new_schema3_full_FMR_restart_admitted=False,new_schema3_reference_exchange_implemented=False,new_schema3_runtime_activated=False,
        old_history_conversion_performed=False,production_default_changed=False,model_period_invocations=0,original_day66_root='UNKNOWN',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status']);print(profiles['O0']['schema3_sha256'])

if __name__=='__main__':run()
