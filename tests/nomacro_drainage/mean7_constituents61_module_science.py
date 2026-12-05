"""Independent original process output readers; no producer parser or model launch."""
from decimal import Decimal,localcontext
import json,math,re,struct
from mean7_constituents61_archive_science import H,scalar
from coefficient55_checkpoint_science import native_records


def input_values(raw,key):
    values=re.findall(r'(?mi)^\s*'+re.escape(key)+r'\s*=\s*([^!\r\n]+)',raw.decode('cp1252'))
    assert len(values)==1
    return [float(v.replace('D','e').replace('d','e')) for v in values[0].strip().split()]


def sorption(a,prefix,build,inputs):
    raw=a.get(prefix+'/RESULT.json');q=json.loads(raw)
    assert q['status']=='REAL_ORIGINAL_MEAN7_CDE_SORPTION_PROCESS_OLD_DEFECT_CORRECTED_STOCK_AND_TWO_GENUINE_FAILURE_CONTROLS_PASS'
    assert q['model_days']==0 and q['full_native_model_restart_claimed'] is False
    assert len(q['contexts'])==4 and q['genuine_compiled_failure_controls']==2
    for cmd in q['commands']:
        assert cmd['returncode']==0
        for tail in ('stdout','stderr'):assert H(a.get(prefix+'/'+cmd[tail]))==cmd[tail+'_sha256']
    records=native_records(inputs['Kavg_Szymkiewicz_0001_0034.unf']);layers=struct.unpack('<34i',records[1])
    kf=input_values(inputs['swap.swp'],'KF');assert len(kf)==2
    exponent=scalar(inputs['swap.swp'],'FREXP');cref=scalar(inputs['swap.swp'],'CREF')
    assert exponent==.9 and cref==1. and scalar(inputs['swap.swp'],'SWSP')==1
    observations=[];after=[]
    for item in q['contexts']:
        role=item['role'];b=a.get(build+'/'+role+'/solute.f90')
        assert H(b.replace(b'\r\n',b'\n'))==item['actual_compiled_source_LF_sha256']
        assert H(a.get(build+'/'+role+'/mean7-cde61-sorption.exe'))==item['actual_executable_sha256']
        out=a.get(prefix+'/'+item['stdout']);err=a.get(prefix+'/'+item['stderr'])
        assert H(out)==item['stdout_sha256'] and H(err)==item['stderr_sha256']
        if item['expected_refusal']:
            assert item['returncode']!=0 and item['expected_refusal'].encode() in out+err
            assert b'MEAN7_CDE61_REAL_ORIGINAL_PROCESS_COMPLETED' not in out
            observations.append(dict(role=role,genuine_compiled_refusal=True));continue
        assert item['returncode']==0 and b'NO_DYNAMIC_SWAP_TASK_OR_FULL_MODEL_PERIOD_EXECUTED' in out
        before=[];current=[]
        for line in out.decode().splitlines():
            f=line.split()
            if f and f[0] in ('MEAN7_CDE61_INVERSE_BEFORE','MEAN7_CDE61_INVERSE_AFTER'):
                values=[int(f[1]),*map(float,f[2:])];assert len(values)==7 and all(map(math.isfinite,values))
                (before if f[0].endswith('BEFORE') else current).append(values)
        assert len(before)==len(current)==34 and before==item['actual_before'] and current==item['actual_after']
        assert [v[0] for v in current]==list(range(1,35))
        with localcontext() as context:
            context.prec=80;D=Decimal.from_float;error=Decimal(0);stock=Decimal(0)
            for row,layer in zip(current,layers):
                index,theta,cml,cmsy,dz,density,total=row
                assert min(theta,cml,cmsy,dz,density,total)>0
                forward=D(theta)*D(cml)+D(density)*D(kf[layer-1])*D(cref)*(D(cml)/D(cref))**D(exponent)
                error+=abs(forward-D(cmsy))*D(dz);stock+=D(cmsy)*D(dz)
            assert abs(stock-D(current[0][-1]))<=Decimal('1e-10')
            if role=='original-relative-stop':assert error>Decimal('1e-10')
            else:assert role=='corrected-stock-stop' and error<=Decimal('1e-10')
        after.append(current);observations.append(dict(role=role,independent_Decimal80_integrated_constitutive_error_mg_cm2=str(error)))
    assert [[v[3] for v in sample] for sample in after][0]==[[v[3] for v in sample] for sample in after][1]
    assert after[0][0][-1]==after[1][0][-1]
    return dict(status='INDEPENDENT_ORIGINAL_AND_CORRECTED_REAL_CDE_FREUNDLICH_PROCESS_AND_REFUSALS_PASS',
                report_sha256=H(raw),observations=observations,original_CMSY_and_conserved_stock_exact=True,
                physical_model_days=0,compiler_executions_this_read=0,model_executions_this_read=0)


def age_observations(raw):
    result=[]
    for line in raw.decode().splitlines():
        f=line.split()
        if f and f[0]=='ACTUAL_REAL_AGE_ACCUMULATION':
            assert len(f)==9;v=list(map(float,f[3:]));assert all(map(math.isfinite,v))
            assert v[2]==v[0]-v[1]
            limit=8192*2**-52*max(1.,abs(v[0]),abs(v[1]));assert v[3]==limit
            result.append((int(f[1]),int(f[2]),*v))
    return result


def age(a,prefix,build):
    raw=a.get(prefix+'/RESULT.json');q=json.loads(raw)
    assert q['status']=='REAL_MEAN7_AGE_COMPENSATED_PROVIDER_DEFAULT_SOURCE_EXACT_AND_FAILURE_CONTROLS_PASS'
    assert q['physical_model_days']==0 and q['compiled_carry_refusals']==3 and q['genuine_after_refusal_controls']==1
    assert q['original_provider_LF_sha256']=='01dfcbbf058257d39b9132d473d3994ea0cc595e6bacccf1fe71da0366af280e'
    assert q['actual_compensated_provider_LF_sha256']=='1b4570ee56b170eb9d6a2c0b768f6bbf471f106cde309ab0853f1c1640179390'
    for cmd in q['commands']:
        assert cmd['returncode']==0
        for tail in ('stdout','stderr'):assert H(a.get(prefix+'/'+cmd['role']+'.'+tail))==cmd[tail+'_sha256']
    original=age_observations(a.get(prefix+'/original-execute.stdout'))
    compensated=age_observations(a.get(prefix+'/compensated-execute.stdout'))
    assert len(original)==8 and len(compensated)==12 and original==compensated[:8]
    assert any(abs(v[4])>v[5] for v in original)
    corrected=compensated[8:];assert [v[0] for v in corrected]==[3]*4
    assert [v[1] for v in corrected]==[16384,65536,262144,1000000]
    assert all(abs(v[4])<=v[5] for v in corrected)
    for name,pin in [('original',q['original_provider_LF_sha256']),('compensated',q['actual_compensated_provider_LF_sha256'])]:
        assert H(a.get(build+'/'+name+'/mod_b111_age_tracer_substep.f90').replace(b'\r\n',b'\n'))==pin
    controls=a.get(prefix+'/carry-controls-execute.stdout')
    for marker in ('REAL_CARRY_SHAPE_REFUSAL_PASS','REAL_NONFINITE_CARRY_REFUSAL_PASS','REAL_NEGATIVE_TRIAL_STATE_AND_CARRY_UNCHANGED_PASS','REAL_GENUINE_CARRY_CONTROL_PASS_NO_DYNAMIC_MODEL_PERIOD'):
        assert marker.encode() in controls
    return dict(status='INDEPENDENT_ORIGINAL_DEFAULT_EXACT_REAL_AGE_COMPENSATED_ACCUMULATION_AND_CARRY_REFUSALS_PASS',
                report_sha256=H(raw),default_observations_bit_exact=8,compensated_observations=4,
                original_default_outside_owning_policy_observed=True,maximum_final_compensated_stock_minus_production=corrected[-1][4],
                physical_model_days=0,compiler_executions_this_read=0,model_executions_this_read=0)


def windows_age(a,original,prototype,recovered,build):
    raw=a.get(recovered+'/RESULT.json');q=json.loads(raw);failed=a.get(prototype+'/RESULT.json');old=json.loads(failed)
    assert q['status']=='REAL_OPTIONAL_COMPENSATED_AGE_PROVIDER_ORIGINAL_DEFAULT_EXACT_AND_REFUSALS_PASS_NOT_PRODUCTION_QUALIFICATION'
    assert H(failed)==q['actual_original_failed_report_sha256'] and old['status']=='FAILED_REAL_AGE_ACCUMULATION_OBSERVER_NOT_QUALIFIED'
    assert q['model_days']==q['repeated_original_million_step_observations']==0
    assert q['compiled_failure_controls']==3 and q['genuine_controls']==1
    original_rows=age_observations(a.get(original+'/execute-real-provider.stdout'))
    actual=a.get(prototype+'/execute-real-provider.stdout');current_rows=age_observations(actual)
    # This original Windows recovery recorded read_text().encode(), hence
    # its observation pin normalizes CRLF. Preserve the actual archive hash
    # separately; only this explicit EOL transform may explain that pin.
    assert q['actual_original_observation_sha256'] in {H(actual),H(actual.replace(b'\r\n',b'\n'))}
    assert len(original_rows)==8 and len(current_rows)==12 and original_rows==current_rows[:8]
    assert any(abs(v[4])>v[5] for v in original_rows)
    assert all(v[0]==3 and abs(v[4])<=v[5] for v in current_rows[8:])
    assert q['actual_generated_provider_sha256']==H(a.get(build+'/mod_b111_age_tracer_substep.f90').replace(b'\r\n',b'\n'))
    controls=a.get(recovered+'/execute.stdout')
    for cmd in q['commands']:
        assert cmd['returncode']==0
        for tail in ('stdout','stderr'):assert H(a.get(recovered+'/'+cmd['role']+'.'+tail))==cmd[tail+'_sha256']
    for marker in ('REAL_CARRY_SHAPE_REFUSAL_PASS','REAL_NONFINITE_CARRY_REFUSAL_PASS','REAL_NEGATIVE_TRIAL_STATE_AND_CARRY_UNCHANGED_PASS','REAL_GENUINE_CARRY_CONTROL_PASS_NO_DYNAMIC_MODEL_PERIOD'):
        assert marker.encode() in controls
    return dict(status='INDEPENDENT_WINDOWS_ORIGINAL_DEFAULT_EXACT_COMPENSATED_AGE_AND_SEPARATE_CARRY_CONTROLS_PASS',
                original_failed_report_sha256=H(failed),separate_correct_control_report_sha256=H(raw),
                original_stdout_raw_sha256=H(actual),original_report_observation_pin=q['actual_original_observation_sha256'],
                original_report_text_EOL_normalization_explicit=(H(actual)!=q['actual_original_observation_sha256']),
                original_failure_role='ORIGINAL_DRIVER_NEGATIVE_FORCE_OUTSIDE_DOMAIN_NOT_SILENTLY_RECLASSIFIED',
                original_default_observations_bit_exact=8,compensated_observations=4,model_executions_this_read=0,compiler_executions_this_read=0)


def frontend(a,prefix,source):
    raw=a.get(prefix+'/RESULT.json');q=json.loads(raw)
    assert q['status']=='ONE_HUNDRED_FIFTY_CONSTITUENT61_FRONTEND_REFUSALS_TWELVE_VALID_BINDINGS_AND_SIX_POSITIVES_PASS_NOT_ADMITTED'
    assert q['actual_source']==source and q['compiler_executions']==q['model_executions']==q['excluded_tillage9_model_selections']==0
    assert not q['blocked_calls'] and (len(q['refusals']),len(q['valid_alternatives']),len(q['positive_inputs']))==(150,12,6)
    for item in q['refusals']:
        assert item['error']
        for name,pin in item['actual_input_inventory'].items():assert H(a.get(prefix+'/'+item['name']+'/'+name))==pin
    for item in q['valid_alternatives']:
        assert item['new_input_binding']!=item['parent_input_binding'] and item['actual_original_input_tolerance_unchanged']
    return dict(status='INDEPENDENT_150_ORIGINAL_FRONTEND_REFUSALS_12_VALID_ALTERNATIVES_AND6_POSITIVES_PASS',
                result_sha256=H(raw),refusals=150,valid_alternatives=12,positive_controls=6,compiler_executions=0,model_executions=0)
