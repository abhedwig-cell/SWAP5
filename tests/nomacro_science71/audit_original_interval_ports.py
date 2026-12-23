"""Read retained E52 interval ports against the actual original warm boundary.

E52's declared synthetic donors/forcing remain synthetic. No period is rerun,
and endpoint matching never manufactures missing interval pressure observations.
"""
import argparse,io,json,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science71.git_bytes import H,git,blobs
from app.soil_energy08.protocol import read_request,read_result
DATA='bbad2b6a9faa629100659407421f292c31e3dadb'
SCI='5a6cca5101a367dc150415be4cdf028b88e595eb'
INDEX='integration/nomacro-energy52/RAW/ENERGY52_APPLICATION_NATIVE_RAW_V1.zip.parts.json'

def main(output):
    actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
    paths=['app/soil_energy08/protocol.py','app/soil_energy08/packet.f90','app/soil_energy52/runtime.f90']
    assert blobs(actual,paths)==blobs(SCI,paths)
    seed=json.loads(git('show',actual+':integration/nomacro-science66/INPUTS/original_warm_day1_seed.json'))['original_receipt']['receipt']
    theta=seed['theta'];assert len(theta)==34
    index_raw=git('show',DATA+':'+INDEX);index=json.loads(index_raw)
    assert H(index_raw)=='231cff84cbce4633d6a597dc7de42603244addccb1a5070655870f72b85052dd'
    assert index['bytes']<128*1024*1024
    buffer=io.BytesIO()
    for part in index['parts']:
        value=git('show',DATA+':'+part['path']);assert len(value)==part['bytes'] and H(value)==part['sha256'];buffer.write(value)
    raw=buffer.getvalue();assert len(raw)==index['bytes'] and H(raw)==index['sha256']
    archive=zipfile.ZipFile(io.BytesIO(raw));assert archive.testzip() is None
    manifest=json.loads(archive.read('MANIFEST.json'));assert manifest['scientific_actor']==SCI
    routes=[]
    for name,pin in manifest['original_HTTP'].items():
        payload=archive.read(name);assert len(payload)==pin['bytes'] and H(payload)==pin['sha256']
        inner=zipfile.ZipFile(io.BytesIO(payload));member='full/original/energy52-soil-parents.txt'
        body=inner.read(member);lines=iter(body.decode().splitlines());count=0;matches=[];statuses={}
        for line in lines:
            header=line.split();assert len(header)==5 and header[0]=='SOIL_PARENT52'
            q=read_request(lines);result=read_result(lines,len(q['dz']));count+=1
            assert int(header[1])==count and int(header[4])==result['status']
            statuses[str(result['status'])]=statuses.get(str(result['status']),0)+1
            if q['water0']!=theta:continue
            missing=[]
            for kind in ['water','gas']:
                missing += [kind+'_source_'+str(j+1) for j,v in enumerate(q[kind+'_in']) if v>0 and not q[kind+'_source_available'][j]]
                face=q[kind+'_face'];known=q[kind+'_boundary_available']
                if face[0]>0 and not known[0]:missing.append(kind+'_top_donor')
                if face[-1]<0 and not known[1]:missing.append(kind+'_bottom_donor')
            matches.append(dict(parent_serial=count,own_step=int(header[2]),stage=int(header[3]),soil_status=result['status'],
                initial_water_matches_original_day1_boundary_exactly=True,
                original_material_nodes=len(q['dz']),initial_temperature_min_C=min(q['temperature0']),initial_temperature_max_C=max(q['temperature0']),
                active_phase_flags={k:q[k] for k in ['phase_change_active','vapor_active','snow_active','macro_active','mechanical_active']},
                bottom_water_face=q['water_face'][-1],nonzero_water_faces=sum(v!=0 for v in q['water_face']),
                active_water_source_nodes=[j+1 for j,v in enumerate(q['water_in']) if v>0],active_water_sink_nodes=[j+1 for j,v in enumerate(q['water_out']) if v>0],
                water_boundary_temperature_C=q['water_boundary_t'],gas_boundary_temperature_C=q['gas_boundary_t'],
                declared_active_water_source_temperatures_C=sorted({q['water_source_t'][j] for j,v in enumerate(q['water_in']) if v>0}),
                missing_active_donors=missing))
        step_member='full/original/energy52-steps.txt';step_body=inner.read(step_member)
        step_lines=iter(step_body.decode().splitlines());accepted_matches=[]
        for line in step_lines:
            header=line.split();assert len(header)==7 and header[0]=='STEP52'
            def row(label,count):
                values=next(step_lines).split();assert values[0]==label and len(values)==count+1
                return list(map(float,values[1:]))
            atmosphere=row('ATMOS52',8);ports=row('PORTS52',8)
            row('ORIGIN52',9);row('PRIMARY52',4);row('FULL52',9)
            q=read_request(step_lines);result=read_result(step_lines,len(q['dz']))
            if q['water0']!=theta:continue
            assert result['status']==0 and q['temperature0']==seed['temperature_C']
            accepted_matches.append(dict(own_step=int(header[1]),attempt_kind=int(header[2]),phase_calls=int(header[3]),day=int(header[4]),
                actual_interval_clock_day=float(header[5]),actual_interval_duration_day=float(header[6]),
                atmosphere_values=atmosphere,actual_surface_ports_values=ports,actual_accepted_soil_request=q,
                initial_pressure_heads_from_original_boundary_only_cm=seed['pressure_head_cm'],
                original_accepted_temperature_C=result['temperature']))
        bare_member='full/original/energy52-bare-parents.txt';bare_body=inner.read(bare_member)
        bare_lines=iter(bare_body.decode().splitlines());bare_matches=[]
        for line in bare_lines:
            header=line.split();assert len(header)==9 and header[0]=='BARE_PARENT52'
            atmosphere=next(bare_lines).split();assert atmosphere[0]=='ATMOS46' and len(atmosphere)==9
            forcing=next(bare_lines).split();assert forcing[0]=='FORCING' and len(forcing)==13
            request=read_request(bare_lines)
            if header[5]=='T':
                result_line=next(bare_lines).split();assert result_line[0]=='BARE' and len(result_line)==9
                actual_request=read_request(bare_lines);result=read_result(bare_lines,len(actual_request['dz']))
                selected=[a for a in accepted_matches if int(header[1])==a['own_step'] and actual_request==a['actual_accepted_soil_request']]
                if selected:
                    assert float(header[7])==selected[0]['actual_interval_clock_day'] and float(header[8])==selected[0]['actual_interval_duration_day']
                    bare_matches.append(dict(own_step=int(header[1]),stage=int(header[2]),bare_parent_serial=int(header[3]),
                        actual_interval_clock_day=float(header[7]),actual_interval_duration_day=float(header[8]),
                        actual_request_exactly_matches_accepted_interval=True,forcing_values=list(map(float,forcing[1:9])),forcing_flags=forcing[9:],
                        actual_bare_result_values=list(map(float,result_line[1:])),soil_status=result['status']))
            else:assert header[5]=='F'
        routes.append(dict(original_HTTP=name,original_HTTP_sha256=H(payload),member=member,member_sha256=H(body),actual_parent_records=count,
                           actual_status_counts=statuses,matching_original_day1_water_boundary_records=matches,
                           accepted_step_member=step_member,accepted_step_member_sha256=H(step_body),accepted_warm_boundary_interval_matches=accepted_matches,
                           bare_parent_member=bare_member,bare_parent_member_sha256=H(bare_body),matching_actual_bare_forcing_records=bare_matches))
    assert len(routes)==4
    assert sum(len(r['accepted_warm_boundary_interval_matches']) for r in routes)==1
    assert sum(len(r['matching_actual_bare_forcing_records']) for r in routes)==1
    matched=next(r for r in routes if r['accepted_warm_boundary_interval_matches'])
    assert matched['original_HTTP']=='original-http/16373130052.zip'
    assert matched['accepted_warm_boundary_interval_matches'][0]['actual_interval_clock_day']==seed['time']
    result=dict(status='RETAINED_ORIGINAL_PROJECT_WARM_BOUNDARY_AND_DECLARED_E52_INTERVAL_PORT_AVAILABILITY_AUDITED',actual_reader=actual,
        original_scientific_actor=SCI,retained_data=DATA,index_path=INDEX,index_sha256=H(index_raw),whole_raw_sha256=H(raw),routes=routes,
        original_profile_nodes=34,original_pressure_boundary_time=seed['time'],original_positive_pressure_nodes=seed['positive_pressure_nodes'],
        E52_forcing_and_carrier_donors_are_declared_synthetic_not_field_measurements=True,
        interval_pressure_head_vectors_captured_in_these_packets=False,interval_clock_captured_in_soil_parent_packet_format=False,
        companion_accepted_step_trace_binds_actual_interval_clock=True,
        no_Darcy_flux_or_missing_pressure_reconstructed_from_continuity=True,
        matched_endpoint_does_not_establish_original_interval_trajectory_equivalence=True,
        next_dependency='Use the exact matched accepted step/bare forcing and original warm boundary for the next current typed Reference verification; capture actual new solver-owned pressure/face observations. Original internal pressure vectors remain unavailable, so do not claim original interval trajectory equivalence or promote manufactured E52 donors to field evidence.',
        compiler_executions=0,model_executions=0,old_closed_owner_executed=False,new_physical_qualification=False,
        whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
    assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
    output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(status=result['status'],routes=[dict(original_HTTP=r['original_HTTP'],records=r['actual_parent_records'],matching_records=len(r['matching_original_day1_water_boundary_records'])) for r in routes],compiler_executions=0,model_executions=0)))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);main(parser.parse_args().output)
