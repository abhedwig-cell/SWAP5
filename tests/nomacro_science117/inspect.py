"""Independent100-digit first-law and actual input/old-object binding reader."""
import argparse,json,math,struct
from decimal import Decimal as D,localcontext
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H
R=Path(__file__).resolve().parents[2]

def book(inputs,temperature,*,omit_dry_change=False,omit_material_out=False,omit_initial_dry=False):
    with localcontext() as ctx:
        ctx.prec=100
        v=[D.from_float(float(x)) for x in inputs];t=D.from_float(float(temperature))
        cp,m0,m1,mi,mo,td,ti,rad,contact,ta,trans,wi,wv,tr,w0,w1,tw,lo,hi,q0,q1,s0,s1,dt0,dt1=v
        cw=D.from_float(4.18);hv=D.from_float(2501.);cv=D.from_float(1.819)
        root=cw*(q0*dt0+q1*dt1);air=contact*(ta-t);rain=cw*wi*tr;vapor=(trans+wv)*(hv+cv*t)
        wet0=cw*w0*tw;wet1=cw*w1*t;dry0=cp*m0*td;dry1=cp*m1*t;incoming=cp*mi*ti;outgoing=cp*mo*t
        residual=rad+air+root+rain-vapor+incoming-(D(0) if omit_material_out else outgoing)-(wet1-wet0)
        if not omit_dry_change:residual-=dry1-(D(0) if omit_initial_dry else dry0)
        fields=[t,root,air,rain,vapor,wet0,wet1,wet1-wet0,dry0,dry1,dry1-dry0,incoming,outgoing,
                q0+q1-trans,wi-wv-(w1-w0),m0+mi-mo-m1,residual]
        return fields

def read_profile(raw,opt,fixture_sha):
    lines=iter((raw/(opt+'-2.stdout')).read_text().splitlines());header=next(lines).split()
    assert header[:2]==['FORMAT117','64'];logical_bits=int(header[2]);assert logical_bits in (8,16,32,64)
    cases=[];prefixes=[];maximum=D(0)
    expected_status={11:1904,12:11702,13:11703,14:11703,15:11703,16:11703,17:11701,18:11701,19:11701,
      20:11704,21:11704,22:11704,23:11704,24:11701,25:11701,26:11701,27:11702,28:11702,29:11701,
      30:11702,31:11702,32:11701,33:11702,34:11701,35:11706,36:11706}
    exact_temperature={1:11.,2:9.,3:10.,4:10.,5:10.,6:20.}
    last=10.;initial=D(10);net=D(0)
    for row in lines:
        h=row.split();assert h[0] in ('CASE117','PREFIX117');number=int(h[1])
        values=next(lines).split();output=next(lines).split();assert len(values)==25 and len(output)==17
        if h[0]=='CASE117':
            assert number==len(cases)+1 and len(h)==6
            status,parent=int(h[2]),int(h[3]);produced=h[4]=='T';zero=h[5]=='T'
            assert status==(0 if number<=10 else expected_status[number]) and produced==(number<=10)
            assert zero==(number in (10,11)) and parent==(1904 if number==11 else 0)
            before=(raw/opt/f'REQUEST117_{number}_BEFORE.bin').read_bytes()
            after=(raw/opt/f'REQUEST117_{number}_AFTER.bin').read_bytes();assert before==after
            actual=struct.unpack('<25d',before[:200]);shown=list(map(float,values))
            assert all((math.isnan(a) and math.isnan(b)) or struct.pack('<d',a)==struct.pack('<d',b) for a,b in zip(actual,shown))
            ids=[before[200+64*i:264+64*i].decode('ascii').rstrip() for i in range(3)]
            expected=[fixture_sha]*3
            if number==13:expected[1]='b'*64
            if number==14:expected[2]='b'*64
            if number==15:expected[0]=''
            if number==16:expected=['z'*64]*3
            assert ids==expected
            assert len(before)==392+17*(logical_bits//8)+(32 if number==29 else 48)
            flags=list(struct.unpack('<17'+{8:'b',16:'h',32:'i',64:'q'}[logical_bits],before[392:392+17*(logical_bits//8)]))
            known=[1,1,1,1,0,0,1,1,1,1,1,1,1,1,1,0,0]
            if number in (10,26):known[3]=0
            for case,index,value in [(24,1,0),(25,2,0),(27,4,1),(28,5,1),(33,0,0),(34,11,0)]:
                if number==case:known[index]=value
            assert flags==known
            trailing=before[392+17*(logical_bits//8):]
            expected_values=actual[21:25] if number==29 else actual[19:25]
            assert trailing==struct.pack('<'+str(len(expected_values))+'d',*expected_values)
            if not produced:
                assert all(float(x)==0 for x in output);cases.append(dict(case=number,status=status,produced=False,raw_request_sha256=H(before)));continue
        else:
            assert number==len(prefixes)+1 and len(h)==2
            assert float(values[5])==last
        physical=book(values,output[0]);assert all(x==0 for x in physical[13:16]) and physical[-1].copy_abs()<=D('1e-9')
        with localcontext() as ctx:
            ctx.prec=100
            assert all((D.from_float(float(a))-b).copy_abs()<=D('1e-9') for a,b in zip(output,physical))
        maximum=max(maximum,physical[-1].copy_abs())
        if h[0]=='CASE117':
            if number in exact_temperature:assert float(output[0])==exact_temperature[number]
            cases.append(dict(case=number,status=0,produced=True,temperature=float(output[0]),
                              independent_residual_J_cm2=str(physical[-1]),raw_request_sha256=H(before)))
        else:
            with localcontext() as ctx:
                ctx.prec=100
                net+=D.from_float(float(values[7]));final=D.from_float(float(output[9]));cumulative=final-initial-net
            assert cumulative.copy_abs()<=D('1e-9') and float(output[0])==10.+number/32
            last=float(output[0]);prefixes.append(dict(prefix=number,temperature=last,independent_cumulative_residual_J_cm2=str(cumulative)))
    assert len(cases)==36 and len(prefixes)==16 and last==10.5
    # Discriminating controls use the actual computed temperatures and independent ports.
    all_lines=(raw/(opt+'-2.stdout')).read_text().splitlines();samples={}
    for i,line in enumerate(all_lines):
        if line.strip().startswith('CASE117'):
            n=int(line.split()[1]);samples[n]=(all_lines[i+1].split(),all_lines[i+2].split())
    omission={}
    for name,n,kw in [('omit-dry-storage-change',1,dict(omit_dry_change=True)),
                      ('omit-complete-material-export',5,dict(omit_material_out=True)),
                      ('omit-original-dry-stock',3,dict(omit_initial_dry=True))]:
        x,y=samples[n];res=book(x,y[0],**kw)[-1];assert res.copy_abs()>D('1e-9');omission[name]=str(res)
    x,y=samples[8];wrong=book(x,10.)[-1];assert wrong.copy_abs()>D('1e-9') and float(y[0])!=10.
    omission['use-massless-water-temperature-for-finite-tissue']=str(wrong)
    return dict(status='INDEPENDENT_FINITE_TISSUE117_PHYSICAL_STOCK_PORT_PREFIX_AND_REFUSAL_READ_PASS',
       cases=cases,prefixes=prefixes,positive_scenarios=sum(x['produced'] for x in cases),refused_scenarios=sum(not x['produced'] for x in cases),
       thermal_prefixes=len(prefixes),source_bound_direct_retry_comparisons=len(cases),
       maximum_absolute_local_residual_J_cm2=str(maximum),fixed_energy_gate_J_cm2='1e-9',
       exact_old_zero_material_limit=True,material_omission_controls=omission,
       whole_crop_or_frost_or_historical_equivalence_qualified=False)

def inspect(work,raw,output):
    assert not git('status','--porcelain');actor=git('rev-parse','HEAD').decode().strip()
    fixture=H((R/'tests/nomacro_science117/PHYSICAL_FIXTURE.json').read_bytes().replace(b'\r\n',b'\n'))
    profiles={};executions={}
    for opt in ['O0','O2']:
        q=json.loads((raw/('EXECUTION_'+opt+'117.json')).read_bytes());executions[opt]=q
        assert q['status']=='ACTUAL_NEW_FINITE_TISSUE117_COMPONENT_AND_AFFECTED_PHYSICAL_CALLER_RETURNED'
        assert q['fixture_sha256']==fixture and len(q['events'])==3 and all(e['returncode']==0 for e in q['events'])
        assert q['new_units_compiled']==2 and q['legacy_or_unchanged_physics_units_compiled']==0
        for n,sha in q['source_sha256'].items():
            b=git('cat-file','blob',q['actual_source']+':'+n);lf=b.replace(b'\r\n',b'\n')
            assert sha in [H(b),H(lf),H(lf.replace(b'\n',b'\r\n'))]
            assert git('cat-file','blob','HEAD:'+n)==b
        for p,sha in q['unchanged_inputs_sha256'].items():assert H(Path(p).read_bytes())==sha
        assert H(Path(q['events'][2]['argv'][0]).read_bytes())==q['actual_executable_sha256']
        profiles[opt]=read_profile(raw,opt,fixture)
    q=dict(status='ACTUAL_LOCAL_O0_O2_FINITE_DRY_TISSUE_SENSIBLE_STOCK_MATERIAL_PORTS_AND_INDEPENDENT_FIRST_LAW_PASS',
       actual_reader_source=actor,actual_producers={o:r['actual_source'] for o,r in executions.items()},profiles=profiles,
       original_physics_recompiled=False,compiler_executions=0,model_executions=0,
       strict_O0_O2_stdout_equal=(raw/'O0-2.stdout').read_bytes()==(raw/'O2-2.stdout').read_bytes(),
       accepted_scenarios=sum(p['positive_scenarios'] for p in profiles.values()),refused_scenarios=sum(p['refused_scenarios'] for p in profiles.values()),
       thermal_prefixes=sum(p['thermal_prefixes'] for p in profiles.values()),
       application_native_publication_qualified=False,whole_crop_or_frost_or_historical_equivalence_qualified=False,root_task_active=True)
    output.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items() if k not in ['profiles','actual_producers']}));return q

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--raw',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();inspect(a.work,a.raw,a.output)
