"""Re-read exact original retained local diagnostic bytes; no model replay."""
import copy,hashlib,io,json,struct,zipfile
from decimal import Decimal as D
from fractions import Fraction as F
from tests.nomacro_science55.current_scope import blob
from tests.nomacro_science55.read import assess as compare
from tests.nomacro_science55.read_equations import equation_frames,materials,richards,control
from tests.nomacro_science55.constitutive import assess as constitutive
H=lambda b:hashlib.sha256(b).hexdigest()

def archive(ref,path,pin):
    body=blob(ref,path);assert H(body)==pin
    z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip()is None
    m=json.loads(z.read('MANIFEST.json'))
    def read(name):
        row=m['files'][name];b=z.read(row['member'])
        assert len(b)==row['bytes']and H(b)==row['sha256'],name
        return b
    for name in m['files']:read(name)
    return m,read

def local_science():
    m,read=archive('a466613c28256106bc8306f53134b0140afc616c',
      'integration/nomacro-science55/RAW/SCIENCE55_LOCAL_RETRY_AND_CONSTITUTIVE_RAW_V1.zip',
      '37ead73161d53926dc3f796e68635726d8f60cd2ad7a043f6708d4cfe00165c5')
    assert m['model_processes']==2 and m['original_HeadCalc_calls']==6
    assert m['accepted_full_model_intervals']==m['excluded_pair_actual_selections']==0
    cache=json.loads(read('inherited-cache/CACHE_CUSTODY.json'));original={}
    for a in cache['archives']:
        _,original[a['commit']]=archive(a['commit'],a['path'],a['sha256'])
    refs={}
    for n in ('accepted-origin','dirty-trial','original-refusal','caller-restored','clean-direct-result','revalidated-retry'):
        row=cache['files']['reference54/'+n+'.bin']
        b=original[row['original_data_commit']](row['original_logical_member'])
        assert H(b)==row['sha256'];refs[n]=b
    base='science55-original-unrevalidated-retry-O0-v1/'
    observed='science55-original-retry-equations-O0-v1/'
    result=json.loads(read(base+'RESULT.json'));build=json.loads(read(base+'BUILD.json'))
    assert build['actual_source']=='574bce3e6d449dcc28d5eaff7c21cc79bdb5ca0c'
    assert build['inherited_original_O2_objects']==62
    assert [r['label']for r in build['executions']]==['compile-observer-caller','link','component']
    assert all(r['exit_code']==0 for r in build['executions'])
    assert H(read(base+'original-retry55.exe'))==result['executable_sha256']
    images={n:read(base+'case/'+n+'.bin')for n in result['snapshots']}
    for n,b in images.items():
        assert dict(bytes=len(b),sha256=H(b))==result['snapshots'][n]
        assert b==read(observed+'case/'+n+'.bin')
    changes=compare(images,refs,result)
    old=json.loads(read('science55-original-retry-read-v1/INDEPENDENT_V1.json'))
    assert changes==old['accepted_solver_image_differences']
    assert sum(r['unequal_words']for r in changes.values())==58
    negative=[]
    for flag in ('original_B1_heat_defect_established','whole_SWAP_energy_qualified','production_repair_selected'):
        try:compare(images,refs,dict(result,**{flag:True}))
        except AssertionError:negative.append(flag+'_PROMOTION_REJECTED')
        else:raise AssertionError('Unsupported claim admitted')
    altered=dict(refs);altered['clean-direct-result']=images['original-unrevalidated-retry']
    try:compare(images,altered,result)
    except AssertionError:negative.append('CHANGED_CLEAN_REFERENCE_REJECTED')
    else:raise AssertionError('Changed original reference admitted')
    eq=read(observed+'case/science07-richards.txt');mat=read(observed+'case/science55-material.txt')
    producer=json.loads(read(observed+'RESULT.json'))
    assert H(eq)==producer['local_equation_observation_sha256']
    assert H(mat)==producer['material_observation_sha256']
    assert producer['equation_observer_full_native_image_inert']
    frames=equation_frames(eq);material=materials(mat)
    old_equations=json.loads(read('science55-local-equation-read-v1/INDEPENDENT_LOCAL_V1.json'))
    old_laws=json.loads(read('science55-independent-constitutive-read-v1/INDEPENDENT_CONSTITUTIVE_V1.json'))
    origin=struct.unpack_from('<490d',images['accepted-origin'],8)[:34]
    local=[]
    for i,(frame,point)in enumerate(zip(frames,material)):
        balance=richards(frame);expected=old_equations['actual_local_equations'][i]
        assert all(balance[k]==expected[k]for k in balance)
        assert D(balance['maximum_local_residual_cm_d'])<=D('1e-9')
        assert balance['all_original_node_head_and_column_criteria_pass']
        assert control(frame)==expected['opposite_local_sink_errors_rejected']
        laws=constitutive(frame,point,origin)
        assert all(laws[k]==old_laws['contexts'][i][k]for k in laws)
        assert laws['physical_local_residual_target_pass']
        local.append(dict(role=expected['role'],actual_equations=balance,constitutive=laws))
    altered=copy.deepcopy(material[0]);altered['actual_material'][0]['conductivity_cm_day']=str(D(altered['actual_material'][0]['conductivity_cm_day'])*D('1.01'))
    try:constitutive(frames[0],altered,origin)
    except AssertionError:negative.append('FORGED_CONDUCTIVITY_REJECTED')
    else:raise AssertionError('Forged conductivity admitted')
    return dict(status='ORIGINAL_RETRY_LOCAL_RESIDUALS_AND_OBSERVED_CONSTITUTIVE_RELATIONS_RECOMPUTED',
      data='a466613c28256106bc8306f53134b0140afc616c',logical_raw_files=len(m['files']),
      original_host='Local Windows GNU16.2',original_observer_variant='O0; 62 original provider O2 objects',
      contexts=local,unequal_observed_native_words=58,observed_words=490,
      false_claim_controls=negative,all_eight_observed_native_images_exact=True,
      local_scope_only=True,new_native_four_contexts_qualified=False,
      accepted_full_model_intervals=0,compiler_executions=0,model_executions=0)

def energy_source_contract():
    m,read=archive('5059f4a33eb76ac5fbe3347ee6d96a3abb4db679',
      'integration/nomacro-science55/RAW/SCIENCE55_ENERGY_SOURCE_CONTRACT_RAW_V1.zip',
      'e54a1ed2d005c058ee8735d6bb6e27c6f742b1227a3e39dd15da640fb807b4ad')
    report=json.loads(read('science55-original-energy-scope-v1/ENERGY_SCOPE_V1.json'))
    original=blob('HEAD','reference/swap-4.3.1/b1_11_frost_source/SWAP/temperature.f90')
    assert H(original)==report['member_sha256']=='92c39d296f41a60cfe3b66f8d1886ea938a53b4e0ea49e7ae1a23dd9680bd338'
    lines=original.decode('cp1252').splitlines()
    for row in report['literal_source_evidence'].values():
        assert all(lines[n-1].strip()==row['literal']for n in row['lines'])
    expected={'C1T1':F(1,2),'C0T1':F(-1,2),'C1T0':F(1,2),'C0T0':F(-1,2)}
    assert {k:F(v)for k,v in report['symbolic_coefficients'].items()}==expected
    inherited=report['E52_retained'];assert H(blob(inherited['data'],inherited['path']))==inherited['sha256']
    failure=json.loads(read('science55-original-energy-scope-v1/FIRST_READER_FAILURE.json'))
    assert failure['role']=='SOURCE_READER_SELECTOR_FAILURE_NOT_A_PHYSICAL_FAILURE'
    assert report['model_executions']==report['compiler_executions']==report['excluded_pair_actual_selections']==0
    assert not report['original_B1_heat_defect_established']and not report['whole_SWAP_energy_qualified']
    return dict(status='ACTUAL_ORIGINAL_SOURCE_AND_EXACT_STOCK_CONTRACT_PRESERVED_NO_THERMAL_PROMOTION',
      data='5059f4a33eb76ac5fbe3347ee6d96a3abb4db679',source_member_sha256=H(original),
      literal_source_relations=len(report['literal_source_evidence']),
      symbolic_stock_identity=report['exact_identity'],initial_reader_failure_role_preserved=True,
      unknown_active_heat_ports_not_invented=True,compiler_executions=0,model_executions=0)
