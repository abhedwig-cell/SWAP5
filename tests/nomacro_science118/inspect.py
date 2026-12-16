"""Independent actual IEEE state, proposal, cold integrity and100-digit heat book."""
import argparse,json,math,re,struct,sys
from decimal import Decimal as D,localcontext
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H,RetainedArchive
from tests.nomacro_science118.cold_fixtures import crc,fixtures
from tests.nomacro_science117.inspect import book
R=Path(__file__).resolve().parents[2]
IDENTITY='8b145bbc97f0ab362b5358c7b7c04a25e448416a73a6d884778a2a4cbfb8563d'

def same64(a,b):return struct.pack('<d',a)==struct.pack('<d',b)

def decode(body,*,check_integrity=True):
    if len(body)!=136 or body[:8]!=b'S5FT1181':return 11806,None
    if check_integrity and struct.unpack_from('<Q',body,128)[0]!=crc(body[:128]):return 11806,None
    magic,generation,cp,m,t,clock,lo,hi,identity,checksum=struct.unpack('<8sq6d64sQ',body)
    if any(c not in b'0123456789abcdefABCDEF' for c in identity):return 11801,None
    if not all(map(math.isfinite,[cp,m,t,clock,lo,hi])) or generation<0:return 11801,None
    if cp<=0 or m<0 or lo<0 or hi<=lo or not lo<=t<=hi:return 11801,None
    with localcontext() as ctx:
        ctx.prec=100;stock=D.from_float(cp)*D.from_float(m)*D.from_float(t)
    if stock.copy_abs()>D.from_float(sys.float_info.max):return 11801,None
    if identity.decode()!=IDENTITY or not all(same64(x,y) for x,y in [(cp,2.),(lo,0.),(hi,80.)]):return 11803,None
    return 0,dict(generation=generation,cp=cp,mass=m,temperature=t,clock=clock,bounds=[lo,hi],identity=identity.decode(),sensible_stock_J_cm2=str(stock),actual_bytes_sha256=H(body))

def state(body):
    status,q=decode(body);assert status==0;return q

def request(body,logical_bits,shown,name):
    assert len(body)==392+17*(logical_bits//8)+48
    values=struct.unpack('<25d',body[:200]);assert all(same64(x,float(y)) for x,y in zip(values,shown))
    identities=[body[200+64*i:264+64*i].decode('ascii') for i in range(3)]
    assert identities==[('b'*64 if name=='FOREIGN_ID' else IDENTITY),IDENTITY,IDENTITY]
    flags=struct.unpack('<17'+{8:'b',16:'h',32:'i',64:'q'}[logical_bits],body[392:392+17*(logical_bits//8)])
    wanted=[1,1,1,1,0,0,1,1,1,1,1,1,1,1,1,0,0]
    if name=='PHYSICAL_REFUSAL':wanted[5]=1
    assert list(flags)==wanted and body[-48:]==struct.pack('<6d',*values[19:25])
    return values,identities

def caller(read,base,label):
    folder=base+'/'+label;loglabel=label if label in ['warm','cold','omitted'] else 'restore-'+label
    lines=iter(read(base+'/'+loglabel+'.stdout').decode().splitlines())
    header=next(lines).split();assert header[0]=='FORMAT118' and int(header[1])==64 and int(header[3])==136
    logical_bits=int(header[2]);trials={};commits={};restores=[];initializes=[];done=False;maximum=D(0)
    success_commit={'ACCEPTED':'DIRECT_RETRY','OTHER_ROOT':'OTHER_ROOT','CONTINUED':'CONTINUATION','EXPORTED':'COMPLETE_EXPORT','MATERIAL_IN':'MATERIAL_IN','COLD_CONTINUED':'COLD_CONTINUATION'}
    for line in lines:
        h=line.split();kind=h[0]
        if kind=='TRIAL118':
            name=h[1];assert name not in trials;status=int(h[2]);produced=h[3]=='T'
            times=list(map(float,next(lines).split()));shown=next(lines).split();observed=list(map(float,next(lines).split()))
            assert len(times)==2 and len(shown)==25 and len(observed)==17
            rb=read(folder+'/REQUEST_'+name+'_BEFORE.bin');assert rb==read(folder+'/REQUEST_'+name+'_AFTER.bin')
            x,ids=request(rb,logical_bits,shown,name)
            before=read(folder+'/TRIAL_'+name+'_BEFORE.bin');assert before==read(folder+'/TRIAL_'+name+'_AFTER.bin');s=state(before)
            expected=0
            if not all(map(math.isfinite,times)) or not same64(times[0],s['clock']) or times[1]<=times[0]:expected=11802
            elif s['generation']==(1<<63)-1:expected=11805
            elif not all(same64(a,b) for a,b in [(x[1],s['mass']),(x[5],s['temperature']),(x[0],s['cp']),(x[17],s['bounds'][0]),(x[18],s['bounds'][1])]) or ids!=[s['identity']]*3:expected=11803
            elif name=='PHYSICAL_REFUSAL':expected=11702
            assert status==expected and produced==(status==0)
            q=dict(status=status,produced=produced,request_sha256=H(rb),parent_state=s,time=[('NaN' if math.isnan(t) else t) for t in times])
            if produced:
                physical=book(x,observed[0]);assert all(v==0 for v in physical[13:16])
                assert physical[-1].copy_abs()<=D('1e-9')
                with localcontext() as ctx:
                    ctx.prec=100
                    assert all((D.from_float(a)-b).copy_abs()<=D('1e-9') for a,b in zip(observed,physical))
                assert str(physical[8])==s['sensible_stock_J_cm2']
                maximum=max(maximum,physical[-1].copy_abs())
                q.update(temperature=observed[0],actual_inputs=list(x),actual_physical=observed,independent_energy_residual_J_cm2=str(physical[-1]),independent_stock0_J_cm2=str(physical[8]),independent_stock1_J_cm2=str(physical[9]))
            else:assert all(v==0 for v in observed)
            trials[name]=q
        elif kind=='COMMIT118':
            name=h[1];status=int(h[2]);assert name not in commits
            before=read(folder+'/COMMIT_'+name+'_BEFORE.bin');after=read(folder+'/COMMIT_'+name+'_AFTER.bin')
            old,new=state(before),state(after)
            if status:
                assert status==11804 and before==after
                if name=='FOREIGN_PARENT':
                    parent=trials['CONTINUATION']['parent_state']
                    assert old['generation']==parent['generation'] and same64(old['clock'],parent['clock']) and same64(old['temperature'],parent['temperature'])
                    assert old['mass']==.25 and parent['mass']==.5
            else:
                trial=trials[name if name.startswith('PREFIX_') else success_commit[name]];assert trial['status']==0
                assert H(before)==trial['parent_state']['actual_bytes_sha256']
                assert new['generation']==old['generation']+1 and same64(new['clock'],trial['time'][1])
                assert same64(new['mass'],trial['actual_inputs'][2]) and same64(new['temperature'],trial['temperature'])
                assert new['identity']==old['identity'] and same64(new['cp'],old['cp']) and new['bounds']==old['bounds']
            commits[name]=dict(status=status,parent=old,after=new)
        elif kind=='RESTORE118':restores.append(dict(label=h[1],status=int(h[2])))
        elif kind in ['INITIALIZE118','MATERIAL118']:
            assert h[1]=='INVALID' and int(h[2])==11801;initializes.append(kind)
            if kind=='INITIALIZE118':assert read(folder+'/INITIALIZE_BEFORE.bin')==read(folder+'/INITIALIZE_AFTER.bin')
        elif kind=='DONE118':assert h[1] in ['warm','cold','omitted','restore'];done=True
        else:raise AssertionError(('Unexpected actual record',line))
    assert done
    return dict(trials=trials,commits=commits,restores=restores,failed_initialization_controls=initializes,
                positive_trials=sum(t['produced'] for t in trials.values()),refused_trials=sum(not t['produced'] for t in trials.values()),
                accepted_commits=sum(t['status']==0 for t in commits.values()),refused_commits=sum(t['status']!=0 for t in commits.values()),
                maximum_absolute_local_energy_residual_J_cm2=str(maximum))

def read_profile(read,base):
    warm=caller(read,base,'warm');cold=caller(read,base,'cold');omitted=caller(read,base,'omitted')
    assert len(warm['trials'])==23 and warm['positive_trials']==14 and warm['refused_trials']==9
    assert len(warm['commits'])==18 and warm['accepted_commits']==13 and warm['refused_commits']==5
    assert warm['failed_initialization_controls']==['INITIALIZE118','MATERIAL118']
    assert warm['trials']['PREVIEW']['actual_physical']==warm['trials']['DIRECT_RETRY']['actual_physical']
    accepted=read(base+'/warm/STATE_ACCEPTED.bin');continued=read(base+'/warm/STATE_CONTINUED.bin')
    assert state(accepted)['temperature']==11. and state(continued)['temperature']==12.
    assert read(base+'/cold/STATE_COLD_RESTORED.bin')==accepted and read(base+'/cold/STATE_COLD_CONTINUED.bin')==continued
    assert read(base+'/omitted/RESTORE_BEFORE.bin')==read(base+'/warm/STATE_INITIAL.bin')==read(base+'/omitted/OMITTED_AFTER.bin')
    assert omitted['trials']['ACTUAL_OMITTED_RESTORE']['status']==11802 and omitted['accepted_commits']==0
    for label,field,expected in [('COMPLETE_EXPORT',12,12.),('MATERIAL_IN',11,10.)]:assert warm['trials'][label]['actual_physical'][field]==expected
    prefix=[];net=D(0)
    for n in range(1,9):
        t=warm['trials']['PREFIX_'+str(n)];c=warm['commits']['PREFIX_'+str(n)]
        assert t['temperature']==10.+n/8 and c['after']['generation']==n
        with localcontext() as ctx:
            ctx.prec=100;net+=D.from_float(t['actual_inputs'][7]);residual=D(c['after']['sensible_stock_J_cm2'])-D(10)-net
        assert residual.copy_abs()<=D('1e-9');prefix.append(dict(prefix=n,independent_cumulative_energy_residual_J_cm2=str(residual),actual_state_sha256=c['after']['actual_bytes_sha256']))
    malformed={};extra_trials=0;extra_commits=0
    for name,body,expected in fixtures(accepted):
        assert read(base+'/'+name+'/INPUT.bin')==body;observed=caller(read,base,name)
        assert observed['restores']==[dict(label='EXTERNAL',status=expected)]
        actual_status,_=decode(body);assert actual_status==expected
        before=read(base+'/'+name+'/RESTORE_BEFORE.bin');after=read(base+'/'+name+'/RESTORE_AFTER.bin')
        assert before==read(base+'/warm/STATE_INITIAL.bin')
        if expected:assert after==before
        else:assert after==body
        if name=='generation-exhausted':
            assert observed['trials']['GENERATION_EXHAUSTED']['status']==11805 and observed['commits']['EXHAUSTED']['status']==11804
        if name.startswith('signed-zero-'):assert b'\x00\x00\x00\x00\x00\x00\x00\x80' in after
        extra_trials+=len(observed['trials']);extra_commits+=len(observed['commits'])
        malformed[name]=dict(status=expected,input_sha256=H(body),actual_accepted_bytes_sha256=H(after),actual_refused_trials=observed['refused_trials'],actual_refused_commits=observed['refused_commits'])
    damaged=read(base+'/single-stock-bit-corruption/INPUT.bin');assert decode(damaged)[0]==11806
    skipped_status,skipped=decode(damaged,check_integrity=False);assert skipped_status==0 and skipped['mass']==1.
    with localcontext() as ctx:
        ctx.prec=100;integrity_omission_change=D(skipped['sensible_stock_J_cm2'])-D(state(accepted)['sensible_stock_J_cm2'])
    assert integrity_omission_change.copy_abs()>D('1e-9')
    return dict(status='INDEPENDENT118_ACTUAL_PRIVATE_TRIAL_STALE_COMMIT_COLD_IEEE_INTEGRITY_AND_FULL_DECLARED_SENSIBLE_BOOK_PASS',
                warm=warm,cold=cold,actual_omitted_restore=omitted,directed_cold_inputs=malformed,
                directed_cold_refusals=sum(v['status']!=0 for v in malformed.values()),directed_cold_accepted=sum(v['status']==0 for v in malformed.values()),
                thermal_prefixes=len(prefix),prefixes=prefix,positive_trials=warm['positive_trials']+cold['positive_trials'],
                refused_trials=warm['refused_trials']+omitted['refused_trials']+extra_trials,
                accepted_commits=warm['accepted_commits']+cold['accepted_commits'],refused_commits=warm['refused_commits']+omitted['refused_commits']+extra_commits,
                fixed_energy_gate_J_cm2='1e-9',integrity_omission_reader_only_discriminator_J_cm2=str(integrity_omission_change),
                exact_hot_cold_state_and_actual_omitted_restore_refusal=True,application_native_publication_qualified=False,whole_SWAP_energy_qualified=False)

def inspect(work,raw,output):
    assert not git('status','--porcelain');actor=git('rev-parse','HEAD').decode().strip();profiles={};executions={}
    for opt in ['O0','O2']:
        q=json.loads((raw/('EXECUTION_'+opt+'118.json')).read_bytes());executions[opt]=q
        assert q['status']=='ACTUAL_NEW_STATE118_PRIVATE_TRIAL_COMMIT_COLD_AND_CORRUPTION_CALLERS_RETURNED' and q['opt']==opt
        assert len(q['events'])==23 and all(e['returncode']==0 and e['pid']>0 for e in q['events'])
        assert q['actual_physical_caller_processes']==21 and q['original_physics_compiles']==q['original_model_periods_reexecuted']==0
        flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-march=x86-64','-mtune=generic']
        assert q['events'][0]['argv'][1:1+len(flags)]==flags and q['events'][1]['argv'][1:1+len(flags)]==flags
        assert H(Path(q['compiler']['path']).read_bytes())==q['compiler']['sha256']
        assert H(Path(q['events'][2]['argv'][0]).read_bytes())==q['actual_executable_sha256']
        for path,sha in {**q['unchanged_inputs_sha256'],**q['events'][1]['actual_link_input_sha256']}.items():assert H(Path(path).read_bytes())==sha
        for path,sha in q['source_sha256'].items():
            b=git('cat-file','blob',q['actual_source']+':'+path);lf=b.replace(b'\r\n',b'\n');assert sha in [H(b),H(lf),H(lf.replace(b'\n',b'\r\n'))] and b==git('cat-file','blob','HEAD:'+path)
        source=git('cat-file','blob',q['actual_source']+':src/process/mod_finite_tissue_state118.f90').decode()
        table=source[source.index('CRC_TABLE(0:255)'):source.index(' type,public::tissue_material118_t')]
        assert [int(x,16) for x in re.findall(r"z'([0-9A-F]{16})'",table)]==[crc(bytes([i])) for i in range(256)]
        profiles[opt]=read_profile(lambda n:(raw/n).read_bytes(),opt)
    assert profiles['O0']==profiles['O2']
    q=dict(status='INDEPENDENT_LOCAL_O0_O2_118_PRIVATE_STATE_ATOMIC_REFUSAL_EXACT_COLD_AND_DECLARED_SENSIBLE_ENERGY_PASS',
           actual_reader_source=actor,actual_producers={o:v['actual_source'] for o,v in executions.items()},profiles=profiles,
           thermal_prefixes=sum(p['thermal_prefixes'] for p in profiles.values()),positive_trials=sum(p['positive_trials'] for p in profiles.values()),refused_trials=sum(p['refused_trials'] for p in profiles.values()),
           accepted_commits=sum(p['accepted_commits'] for p in profiles.values()),refused_commits=sum(p['refused_commits'] for p in profiles.values()),
           directed_cold_refusals=sum(p['directed_cold_refusals'] for p in profiles.values()),directed_cold_accepted=sum(p['directed_cold_accepted'] for p in profiles.values()),
           current_observed_O0_O2_state_books_exact=True,all256_immutable_remainders_independently_verified=True,
           application_native_publication_qualified=False,whole_SWAP_energy_qualified=False,compiler_executions=0,model_executions=0,root_task_active=True)
    output.write_text(json.dumps(q,indent=2,allow_nan=False)+'\n');print(json.dumps({k:v for k,v in q.items() if k not in ['profiles','actual_producers']}));return q

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--raw',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();inspect(a.work,a.raw,a.output)
