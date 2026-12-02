"""Preserve actual FMR event integration, cold commit and unchanged controls."""
import hashlib
import json
from decimal import Decimal as D
from pathlib import Path
import zipfile
import zlib
from run_science03 import REPO,RECORD,COMPILER,command,sha
from run_science03_arrival_cold import RAW,PROBE,generated_probe
from run_science03_fmr_material import RAW as FMR
from run_science03_cold_material import RAW as ACTIVE
from run_science03_saturated_cold import RAW as SAT
from run_science03_release_cold import RAW as RELEASE
from run_science03_mixed_cold import RAW as MIXED
from run_science03_node_release_cold import RAW as NODE


def load(p):return json.loads(Path(p).read_text())


def run():
    assert PROBE.read_text()==generated_probe()
    opened={};external={};artifacts={};seconds=[];results={};comparisons=[];audits=[]
    records={p['archive']:p for f in RECORD.glob('SCIENCE03*_PRESERVATION.json') if 'archive' in (p:=load(f))}
    def prior(name):
        if name in opened:return
        assert sha(RECORD/name)==records[name]['sha256']
        z=zipfile.ZipFile(RECORD/name);opened[name]=z
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            owner=row.get('archive',name)
            if owner!=name:prior(owner)
            external[row['sha256']]=(owner,row['member'])
    def old(name,label):
        row=next(r for r in json.loads(opened[name].read('MANIFEST.json'))['files'] if r['path']==label)
        data=opened[row.get('archive',name)].read(row['member'])
        assert hashlib.sha256(data).hexdigest()==row['sha256'];return json.loads(data)
    def add(label,path,digest=None):
        if digest is not None:assert sha(path)==digest,str(path)
        artifacts[label]=Path(path)
    def build(opt,b,label):
        for e in b['objects']:
            add('source/'+e['source'],REPO/e['source'],e['source_sha256'])
            if 'compiler_sha256' in e:assert e['compiler_sha256']==sha(COMPILER)
            add(f'objects/{label}/{opt}/'+Path(e['object']).name,e['object'],e['object_sha256'])
            for path,digest in e['modules'].items():add(f'modules/{label}/{opt}/'+Path(path).name,path,digest)
        if 'executable' in b:add(f'native/{label}/{opt}.exe',b['executable'],b['executable_sha256'])
    def folder(path,label):
        for p in Path(path).iterdir():
            if p.is_file():add(label+'/'+p.name,p)
    try:
        parent='SCIENCE03_NODE_RELEASE_EVIDENCE.zip';prior(parent)
        prior('SCIENCE03_ARRIVAL_INTERVAL_EVIDENCE.zip')
        for opt in ('O0','O2'):
            b=load(FMR/(opt+'-dependency-build.json'));assert b['complete'] and len(b['objects'])==192
            build(opt,b,'FMR')
            active=load(FMR/(opt+'-fmr-result.json'));old_active=old(parent,'raw/active-FMR/'+opt+'-fmr-result.json')
            assert active['native']['stdout']==old_active['native']['stdout'];comparisons.append(opt+' active-FMR stdout exact')
            seconds.append(active['native']['seconds']);add(f'native/active-FMR/{opt}.exe',active['executable'],active['executable_sha256'])
            for root,label,names in ((ACTIVE,'active-cold',[opt+'-result.json']),
                (SAT,'SAT-FMR',[opt+'-law0-result.json',opt+'-law1-result.json']),
                (RELEASE,'release-FMR',[opt+'-law0-result.json',opt+'-law1-result.json']),
                (MIXED,'mixed-FMR',[opt+'-result.json',opt+'-dry-result.json']),
                (NODE,'node-FMR',[opt+'-result.json'])):
                build(opt,load(root/(opt+'-build.json')),label)
                for name in names:
                    r=load(root/name);before=old(parent,'raw/'+label+'/'+name)
                    keys=[k for k in ('checkpoint_sha256','direct_sha256','restored_sha256','cold_sha256') if k in before]
                    assert keys and all(before[k]==r[k] for k in keys),(label,name)
                    comparisons.append(label+'/'+name+' exact')
                    if root==ACTIVE:
                        assert r['corruption_controls']==19;seconds.extend(x['native']['seconds'] for x in r['records'])
                    else:seconds.extend(x['seconds'] for x in r['runs'])
                    folder(r['folder'],f'outputs/{label}/{name}')
                for p in root.glob('*.json'):add('raw/'+label+'/'+p.name,p)
            build(opt,load(RAW/(opt+'-build.json')),'arrival-FMR')
            r=load(RAW/(opt+'-result.json'));results[opt]=r
            assert r['status']=='ACTUAL_FMR_ARRIVAL_FULL_HALF_COMMIT_ROLLBACK_AND_COLD_CONTINUATION_EXACT'
            assert r['direct_sha256']==r['restored_sha256']
            stdout=r['runs'][0]['stdout']
            for tag in ('ARRIVAL_FMR_UNQUALIFIED_TRACE_REFUSED','ARRIVAL_FMR_LATE_REFUSAL',
                'ARRIVAL_FMR_LARGER_REFUSAL_AND_SMALLER_RETRY','ARRIVAL_FMR_DIRECT_SMALLER_RETRY_EXACT'):
                assert tag in stdout
            shorter=next(l.split()[1:] for l in stdout.splitlines() if l.startswith(' ARRIVAL_FMR_SHORTER_SPLIT_UNQUALIFIED'))
            assert shorter[:2]==['1877','growing-young-derivative-bound']
            late=next(l.split()[1:] for l in stdout.splitlines() if l.startswith(' ARRIVAL_FMR_LATE_REFUSAL'))
            assert late[:4]==['F','F','15690','work-limit'] and late[-2:]==['0','50']
            a=r['independent_audit'];assert len(a['records'])==13 and sum(x['event'] for x in a['records'])==5
            assert all(x['independent_source'] for x in a['records']);audits.extend(a['records'])
            seconds.extend(x['seconds'] for x in r['runs']);folder(r['folder'],f'outputs/arrival/{opt}')
            for name in ('checkpoint.bin','direct.bin','restarted.bin'):
                data=(Path(r['folder'])/name).read_bytes()
                assert int.from_bytes(data[-4:],'little')==zlib.crc32(data[:-4])
        assert results['O0']['checkpoint_sha256']==results['O2']['checkpoint_sha256']
        assert results['O0']['direct_sha256']==results['O2']['direct_sha256']
        assert max(seconds)<20
        residuals=[D(v) for a in audits for v in a['per_cell_residual_cm']+[a['macro_residual_cm'],a['inventory_cm']]]
        assert max(map(abs,residuals))<D('2e-15')
        canonical=dict(observed_ref=command(['git','rev-parse','origin/integration/f-ci-canonical'],REPO),
            source_delta_since_previous_observation=command(['git','diff','--name-status',
                'acc76e66f62f85d0dce97d4d58d8734420762c78','origin/integration/f-ci-canonical','--','src'],REPO),
            scope='Fresh fetch observed4847907ec058c851b08d77a8e500fb205a3a13d3; no new src delta since prior observation. No canonical merge or scientific admission claimed.')
        assert canonical['source_delta_since_previous_observation']['stdout']==''
        (RAW/'canonical-source-observation.json').write_text(json.dumps(canonical,indent=2)+'\n')
        q=dict(status='EXPERIMENTAL_FMR_ARRIVAL_COMMIT_COLD_QUALIFIED_SHORTER_SPLIT_REFUSES',
            source_checkpoint='f11c80ebe0cfa830ea4fc6910b5f69cc78f72e1b',
            implementation='Existing owned-material runtime receives explicit default-OFF owned_material_arrival_enabled numerical policy. It calls the native private interval only in its declared two-cell mixed context, preserves one work counter including preflight and vertical reconstruction, and reconstructs the existing vertical receipt from integrated exchange. FMR consumes this private interval in a separately guarded producer branch with SW_SOLVE_NOT_RUN retained; ordinary HeadCalc status/ABI semantics and unchanged default policy remain intact. No second accepted state store, physical source-law/parameter identity or state/codec format was introduced.',
            identity='The switch is numerical route policy like the existing solver/step policy, not a new sorption law or a replacement for immutable physical/source-rule IDs. Kernel parameter identity, geometry, material physics/source identity and origin/time checks remain in force. Cold continuation explicitly configures the same policy. This is not a claim that arbitrary policy changes preserve future trajectories.',
            guards='Event policy rejects unsupported temporal-history, accepted-water-flux trace, solute, thermal, canopy/weather, hysteresis/frost and fixed-weir compositions at admission and again before consuming a typed result. An actual trace-enabled request is rejected with no candidate and an exact unchanged owner. Averaged event exchange is not advertised as an instantaneous final source or transport trace; a pressure jump is not used as a finite right derivative.',
            diagnostics='Actual native remainder HeadCalc work and scalar boundary-root iterations/pressure solves remain separate in the report and are aggregated as material-composition diagnostics. Producer status0 is observed for composed invocations, status1 for actual ordinary converged invocations. Exact aggregate source-evaluation count is explicitly unavailable on event/preflight paths; zero is never offered as evidence of no evaluations. Material-work budget and each fresh physical gate remain available and mandatory.',
            selected_context='Original layer1 static-prefix two1cm fixed mixed fixture h[-.5,+.5], C.05each/W.04/.05, upper active epoch1/lower closed epoch0, source8/flux24, zero matrix external flux/source and macro input1. Full duration2^-15days places the same actual arrival inside both the full proposal and its first physical half. No original field period was launched.',
            kernel='Actual existing FMR full/two-half proposals, temporal/mass checks, opaque candidate materialization, lineage/revision and commit are used. Two accepted intervals are written/read through the existing full-owner native file adapter in separate OS processes; direct and restored final bytes and both optimization profiles are exact. Checkpoint/direct/restart CRC32 is independently verified. Prepared event receipts remain scratch and do not create an uncheckpointed accepted store.',
            rollback_retry='Cap15689 causes genuine late FMR refusal at15690 charged work, producer status0 and50linear solves, after the saturated remainder work. The accepted owner remains exact. A larger requested interval also genuinely refuses with that cap; the smaller default-budget retry matches a fresh direct owner at the same smaller interval in physical state/history bits. These are explicit budget refusals, not a claim of a naturally insoluble larger step.',
            negative_control='The additional shorter FMR interval2^-16days is NOT qualified: it refuses at1877work with growing-young-derivative-bound and exposes no candidate. Its full composed proposal succeeds, but no successful unsaturated first-half diagnostic is emitted; the shorter first half therefore remains outside the demonstrated route. This is a derivative-bound coverage frontier, not a timeout or an exhausted20000budget. Preserve the refusal and investigate its actual source trial before any bound/physics change.',
            independent='13 actual full/discarded and half/accepted invocation endpoints per profile are diagnosed without enabling an accepted flux trace. Decimal80 independently reconstructs actual constitutive increments, native homogeneous-grid integrated faces, signed SAT wall fluxes, event-weighted exchange and per-cell/macro/global inventories. SHA-verified same original input and preceding real128 event source/clock evidence are inherited; actual closed epoch time/reference are checked. No earlier SAT pressure is guessed from saturated theta and no global IEEE/libm/ODE/temporal/grid/application proof is claimed.',
            regression='Fresh192-source full shared FMR dependency/ABI closure with O0 checked/trapped and plain O2. All18 old comparisons are exact: active FMR stdout and active/SAT(Youngs,Ernst)/common-release(Youngs,Ernst)/fixed-mixed(wet,dry)/single-node-release native checkpoint/final hashes. Legacy active file controls retain19corruption refusals per optimization; macro-free control in the actual FMR fixture remains exact. These are the selected existing regression contexts, not full canonical/nonmacro applications.',
            comparisons=comparisons,checkpoint_sha256=results['O0']['checkpoint_sha256'],
            direct_and_restored_sha256=results['O0']['direct_sha256'],
            maximum_independent_cell_or_inventory_residual_cm=str(max(map(abs,residuals))),
            maximum_model_invocation_seconds=max(seconds),canonical_observation=canonical,
            budgets='20000actual material work per physical proposal,64scalar/cut iterations,256applicable boxes,20seconds per native/model invocation. Compiler preparation is separate and the large FMR compiler retains its60second bound. No cap/tolerance/flux reduction was relaxed.',
            next='Diagnose the actual growing-young-derivative-bound trial in the shorter first half (1877work) using the same original context/O0/O2 and existing budgets. Determine whether a valid crossing/positive-support bound can replace the overly strong failed proof without changing max-law physics. Then qualify the previously grown-prefix arrival, general ordering/topology/options, time/source/grid refinements, canonical reconciliation and all required original/full/independent applications.',
            selected_experimental_FMR_admission=True,canonical_admission=False,original_periods_launched=0,
            original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
        out=RECORD/'SCIENCE03_ARRIVAL_COLD_QUALIFICATION.json';out.write_text(json.dumps(q,indent=2)+'\n')
        for root,label in ((RAW,'arrival-FMR'),(FMR,'active-FMR')):
            for p in root.glob('*.json'):add('raw/'+label+'/'+p.name,p)
        for p in RAW.glob('*input.txt'):add('input/arrival/'+p.name,p)
        for name in ('run_science03_arrival_cold.py',Path(__file__).name):add('source/tests/macro_complete01/'+name,REPO/'tests/macro_complete01'/name)
        add('records/'+out.name,out)
        rows=[];blobs={}
        for label,p in sorted(artifacts.items()):
            data=p.read_bytes();digest=hashlib.sha256(data).hexdigest();row=dict(path=label,bytes=len(data),sha256=digest)
            if digest in external:
                owner,member=external[digest];assert opened[owner].read(member)==data;row.update(archive=owner,member=member)
            else:row['member']='blobs/'+digest;blobs[row['member']]=data
            rows.append(row)
        archive=RECORD/'SCIENCE03_ARRIVAL_COLD_EVIDENCE.zip';priors=[records[name] for name in opened]
        with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
            z.writestr('MANIFEST.json',json.dumps(dict(files=rows,required_prior_archives=priors),indent=2))
            for name,data in blobs.items():z.writestr(name,data)
        with zipfile.ZipFile(archive) as z:
            for row in rows:
                data=(opened[row['archive']] if 'archive' in row else z).read(row['member'])
                assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
        p=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(rows),new_blobs=len(blobs),
            external_verified_logical_files=sum('archive' in r for r in rows),all_logical_members_read_and_hash_verified=True,
            required_prior_archives=[p['archive'] for p in priors])
        (RECORD/'SCIENCE03_ARRIVAL_COLD_PRESERVATION.json').write_text(json.dumps(p,indent=2)+'\n')
        status=load(RECORD/'STATUS.json');status.update(stage=q['status'],current_hypothesis=q['implementation'],next_action=q['next'])
        status['science03'].update(arrival_cold_qualification=out.name,arrival_cold_preservation='SCIENCE03_ARRIVAL_COLD_PRESERVATION.json')
        status['interfaces_changed'].append('Explicit numerical arrival policy, private material interval FMR producer and truthful diagnostics/profile guards. Default route and physical state/codec unchanged;192-source shared ABI and existing cold baselines requalified.')
        (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
        print(json.dumps(p))
    finally:
        for z in opened.values():z.close()


if __name__=='__main__':run()
