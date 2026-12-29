"""Exact original warm boundary plus explicitly identified interval513 inputs.

This is fixture I/O and units, not a physical solver or an old admission owner.
The E52 atmosphere/donors remain declared synthetic; gross sinks are not assigned
an inferred biological role. No residual or endpoint is used to fit a parameter.
"""
import json,struct
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git
from tests.nomacro_science66.build_run import seed_bytes
ROOT=Path(__file__).resolve().parents[2]
HEX=lambda value:struct.pack('>d',value).hex().upper()

def build_input(variant='original'):
    audit_path='integration/nomacro-science71/ORIGINAL_INTERVAL_PORT_CLOCK_AND_FORCING_VERIFIED_V1.json'
    raw=git('show','HEAD:'+audit_path);audit=json.loads(raw)
    route=next(r for r in audit['routes'] if r['accepted_warm_boundary_interval_matches'])
    assert route['original_HTTP']=='original-http/16373130052.zip'
    a,=route['accepted_warm_boundary_interval_matches'];bare,=route['matching_actual_bare_forcing_records']
    assert a['own_step']==bare['own_step']==513 and bare['actual_request_exactly_matches_accepted_interval']
    q=a['actual_accepted_soil_request'];assert len(q['dz'])==34
    assert all(not q[k] for k in ['phase_change_active','vapor_active','snow_active','macro_active','mechanical_active'])
    assert not any(q['gas_face']) and q['water_face'][-1]==0
    assert q['contact'][1]>0 and q['contact_available'][1] and not q['heat_into'][0]
    seed=seed_bytes();lines=seed.decode().splitlines();assert lines[:2]==['SCIENCE66_ORIGINAL_WARM_NATIVE_BITS_V1','34']
    values=lambda words:[struct.unpack('>d',bytes.fromhex(w))[0] for w in words.split()]
    clock,cpw,rhog,cpg=values(lines[2]);nodes=[values(line) for line in lines[3:]]
    assert len(nodes)==34 and clock==a['actual_interval_clock_day']
    assert [v[1] for v in nodes]==q['water0'] and [v[2] for v in nodes]==q['temperature0'] and [v[3] for v in nodes]==q['dz']
    assert all(v[4]==s*d*10000 for v,s,d in zip(nodes,q['solid'],q['dz']))
    dt=a['actual_interval_duration_day'];actual_dt=(clock+dt)-clock;assert actual_dt>0
    seconds=dt*86400
    sw,lw,duration,albedo,emiss,sigma,aircontact,airtemp=a['atmosphere_values']
    assert duration==seconds and emiss==aircontact==0
    radiation,air,airtemp_bare,contact,rain,rain_t,evaporation,runoff=bare['forcing_values']
    assert radiation*10000==sw and air==0 and airtemp_bare==airtemp
    assert rain==runoff==0 and evaporation>0 and bare['forcing_flags']==['T']*4
    assert contact==q['contact'][0]
    properties=[clock,dt,actual_dt,cpw,rhog,cpg,sw,lw,albedo,emiss,sigma,aircontact/seconds,airtemp,
                contact*10000/seconds,q['heat_into'][1]*10000,q['water_boundary_t'][1],rain*10,rain_t,evaporation/dt]
    assert variant in ['original','hotter','colder','zero']
    bottom_contact=q['contact'][1]*10000;reservoir=q['contact_t'][1]
    if variant=='hotter':reservoir+=2
    if variant=='colder':reservoir-=2
    if variant=='zero':bottom_contact=0
    properties += [bottom_contact,reservoir]
    blocks=[properties,*nodes,[v*10000/seconds for v in q['conductance']],
            [v/dt for v in q['water_in']],[v/dt for v in q['water_out']],q['water_source_t'],q['gas_source_t'],
            [float(v) for v in q['water_source_available']],[float(v) for v in q['gas_source_available']]]
    result=('ORIGINAL_PROFILE72_STEP513_V1\n34\n'+'\n'.join(' '.join(HEX(v) for v in block) for block in blocks)+'\n').encode()
    custody=dict(variant=variant,explicit_bottom_contact_J_m2_K=bottom_contact,explicit_bottom_reservoir_temperature_C=reservoir,manufactured_contact_control=variant!='original',actual_fixture_writer=git('rev-parse','HEAD').decode().strip(),original_scientific_actor=audit['original_scientific_actor'],retained_data=audit['retained_data'],
                 original_HTTP=route['original_HTTP'],original_HTTP_sha256=route['original_HTTP_sha256'],
                 actual_accepted_step=513,accepted_step_member=route['accepted_step_member'],accepted_step_member_sha256=route['accepted_step_member_sha256'],
                 actual_bare_parent_serial=bare['bare_parent_serial'],bare_parent_member=route['bare_parent_member'],bare_parent_member_sha256=route['bare_parent_member_sha256'],
                 verified_audit_path=audit_path,verified_audit_sha256=H(raw),original34_seed_bits_sha256=H(seed),input_sha256=H(result),
                 original_nominal_dt_day=dt,new_actual_clock_span_day=actual_dt,
                 units='Original integrated conductivity/contact J/cm2/K -> physical W/m2/K using original nominal seconds. Gross water volumes cm -> prescribed cm/day using original observed nominal dt. Original atmosphere J/m2 is supplied unchanged. No residual fitting or endpoint inverse.',
                 bottom_contact_units='Observed forward Robin coefficient J/cm2/K *10000 J/m2/K, passed as an integrated physical input. Reservoir temperature is distinct from water donor temperature. Controls explicitly change only reservoir by+/-2C or H to0; no endpoint/residual fitting.',
                 sink_role='Original gross cell outflow prescribed as aggregate source/sink verification input; no inferred crop/drainage qualification.',
                 inactive_geometry='Initial diagnostic GWL=-200cm and dormant pondmax=.1cm/resistance=.01day follow qualified71 fixture conventions. They are explicitly not inferred original fields; prescribed zero bottom and empty bare surface are the selected domain.',
                 new_origin='Original warm day1 boundary is the new explicit verification origin, not the original day0 phase-history origin.',
                 E52_donors_and_atmosphere_are_declared_synthetic=True,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
    return result,custody
