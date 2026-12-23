"""Read actual121 admissions and actual122 bytes; never execute sealed owners."""
import copy
import hashlib
import io
import json
from decimal import Decimal as D
import zipfile
from tests.nomacro_science71.git_bytes import git, H, RetainedArchive
from tests.nomacro_science113.retained import member
from tests.nomacro_science112.custody import Archive
from tests.nomacro_science122.fresh_native import inspect as native_read, ImagePath122, same
from tests.nomacro_science122.inspect_application import inspect as application_read
from app.soil_energy08.protocol import frames
from tests.nomacro_energy26.reference import local_reader, native_state
from tests.nomacro_science111.ledger import audit as prefix_audit


def previous121(pin):
    body = git('show', pin['data'] + ':' + pin['path'])
    assert len(body) == pin['bytes'] and H(body) == pin['sha256']
    final = json.loads(body)
    assert final['canonical_metadata'] == 'ae547e35da99f4f23a89f548e1b381ae525eadc8'
    assert final['scientific_code_authority'] == 'da872d405c92e8f853c905a1303229444059e5f4'
    assert not final['root_goal_complete'] and final['root_task_active']
    code = RetainedArchive(final['pins']['code121'])
    metadata = RetainedArchive(final['pins']['metadata121'])
    ca, ma = code.manifest['actual_admission'], metadata.manifest['actual_metadata_actors']
    assert ca['PR'] == 2112 and ma['PR'] == 2113
    assert ca['M'] == ma['P'] == final['scientific_code_authority'] and ma['M'] == final['canonical_metadata']
    assert ca['hard_guard_observed_tool_chunk'] == '212fb5' and ma['hard_guard_observed_tool_chunk'] == '79f4f8'
    assert ca['canonical_admitted'] and ca['PR_selected_terminal_success'] == 11 and ca['canonical_selected_terminal_success'] == 4
    sources, metas = [], []
    def commit(raw, sha, tree):
        assert hashlib.sha1(b'commit ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == sha
        assert raw.splitlines()[0] == ('tree ' + tree).encode()
    for actor in ['C', 'S', 'M']:
        q = json.loads(code.read(actor + '121.json'))
        assert q['actual_head'] == q['scope']['actual_head'] == ca[actor] and q['actual_tree'] == ca['actual_tree']
        assert json.loads(code.read(actor + '_CONTROLS121.json'))['count'] == 499
        commit(code.read(actor + '_RAW_COMMIT121.bin'), ca[actor], ca['actual_tree'])
        q = copy.deepcopy(q)
        q.pop('actual_head')
        q['scope'].pop('actual_head')
        sources.append(q)
        m = json.loads(member(metadata, 'METADATA_' + actor + '_SCOPE121_V1.json')[0])
        assert m['actual_metadata_head'] == ma[actor] and m['actual_metadata_tree'] == ma['actual_tree']
        assert m['code_M'] == ca['M'] and not m['sealed_code_or_science_owner_executed']
        assert m['current121_source_controls_per_actor'] == 499 and m['unchanged_default_compile_inputs'] == 290
        assert json.loads(member(metadata, 'METADATA_' + actor + '_CONTROLS121_V1.json')[0])['count'] == 10
        commit(member(metadata, 'METADATA_' + actor + '_RAW_COMMIT121.bin')[0], ma[actor], ma['actual_tree'])
        m.pop('actual_metadata_head')
        metas.append(m)
    assert sources[0] == sources[1] == sources[2] and metas[0] == metas[1] == metas[2]
    q = sources[0]
    science = q['current_selected121']
    assert science['thermal_prefixes'] == 72 and science['directed_cold_refusals'] == 144
    assert science['actual_original_application_thermal_prefixes'] == 2782
    assert science['actual_same_worker_direct_retries'] == science['actual_omitted_private_restore_controls'] == 6
    assert not q['joint_original_application_native_publication_qualified'] and not q['whole_SWAP_energy_qualified']
    return dict(status='ACTUAL121_GENUINE_C_S_M_AND_PURE_METADATA_SIGNATURES_READ_NO_OLD_OWNER_EXECUTION',
        actual_code_M=ca['M'], actual_metadata_M=ma['M'], source_controls_per_actor=499,
        metadata_controls_per_actor=10, component_thermal_prefixes=72,
        directed_cold_refusals=144, actual_original_application_thermal_prefixes=2782,
        actual_same_worker_direct_retries=6, actual_omitted_private_restore_controls=6,
        prior120=q['actual_retained_canonical120'], unchanged_default_compile_inputs=290,
        old_closed_owners_executed=False, old_owner_HEAD_projected=False,
        whole_SWAP_energy_qualified=False)


def selected(pins):
    previous = previous121(pins['previous_actual121_recovery'])
    local = RetainedArchive(pins['local_native_publication122'])
    native = RetainedArchive(pins['native_original_publication122'])
    for name in local.manifest['files']:
        local.read(name)
    material = json.loads(local.read('input-binding/science121-retained-energy112-cache-v1/MATERIALIZATION116.json'))
    old = Archive(material['retained'])
    def local_image(name):
        prefix = 'work/science121-retained-energy112-cache-v1/'
        if name.startswith(prefix):
            key = name.removeprefix(prefix)
            if key == 'MATERIALIZATION116.json':
                return json.dumps(material).encode()
            row = material['materialized'][key]
            value = old.read(row['logical'])
            assert H(value) == row['sha256'] and len(value) == row['bytes']
            return value
        return local.read(name)
    application = application_read(ImagePath122(local_image, 'work'), ImagePath122(local_image, 'application'), original_read=old.read)
    normalize = lambda q: {k: v for k, v in q.items() if k != 'actual_reader_source'}
    assert same(normalize(application), normalize(local.manifest['independent_read']))
    cold = json.loads(local.read('application/COLD122.json'))
    assert same(cold, local.manifest['actual_cold']) and cold['thermal_prefixes'] == 272
    leaf_read, _, _ = local_reader()
    for opt in ['O0', 'O2']:
        origin = ImagePath122(local_image, 'application/publication-' + opt + '/application/accepted-column-1-day-2.zip')
        final = ImagePath122(local_image, 'application/cold-' + opt + '/accepted-column-1-day-3.zip')
        directory = ImagePath122(local_image, 'application/cold-' + opt + '/original')
        report = cold['contexts'][opt]
        assert H(origin.read_bytes()) == report['new_native_origin_sha256']
        with zipfile.ZipFile(final) as current, zipfile.ZipFile(io.BytesIO(old.read(report['original_teacher']['logical']))) as teacher:
            for name in ['result.end', 'macro.bin']:
                assert current.read(name) == teacher.read(name)
        actual = list(frames(directory / 'energy08-trace.txt'))
        original_frames = list(frames(ImagePath122(old.read, f'local/{opt}/public/application/selected/full/original/energy08-trace.txt')))
        assert actual and actual == [v for v in original_frames if actual[0][0] <= v[0] <= actual[-1][0]]
        assert same(prefix_audit(directory, origin, final), report['energy'])
        assert same(leaf_read(directory, initial_temperature=native_state(origin)[1]), report['local'])
    physical = {'local': dict(application=application, cold=cold)}
    hosts = native.manifest['independent_native_read']
    for label, custody in native.manifest['original_custodies'].items():
        for row in custody['original_HTTPs']:
            body = native.read('original-http/' + label + '/' + str(row['artifact']) + '.zip')
            assert len(body) == row['bytes'] and H(body) == row['sha256']
            z = zipfile.ZipFile(io.BytesIO(body))
            assert z.testzip() is None
            index = json.loads(native.read('original-http/' + label + '/' + str(row['artifact']) + '-MEMBERS.json'))
            for name, item in index.items():
                value = z.read(name)
                assert len(value) == item['bytes'] and H(value) == item['sha256']
            if row['artifact'] == 16772012576:
                refused = json.loads(z.read('NATIVE122.json'))
                assert refused['status'] == 'NATIVE122_ORIGINAL_FAILURE_PRESERVED_NOT_QUALIFIED'
                assert refused['application'] == {} and 'Unsupported original native122 profile' in refused['exception']
                continue
            system = 'Windows' if 'windows' in row['name'] else 'Ubuntu'
            actual = native_read(z.read, custody['actual_source'], system)
            def without_reader(v):
                v = copy.deepcopy(v)
                v['actual_application'].pop('actual_reader_source')
                return v
            assert same(without_reader(actual), without_reader(hosts[system]))
            physical[system] = actual
    assert set(physical) == {'local', 'Windows', 'Ubuntu'}
    # Exact sole production delta from Windows native source is the addition of
    # the original Ubuntu profile identity, verified against the retained inverse.
    inv = json.loads(git('show', 'HEAD:integration/nomacro-science122/HOST_PROFILE_EXTENSION_INVERSE_V1.json'))
    original = git('show', inv['actual_preserved_windows_source'] + ':app/joint_native122/host.py')
    changed = original.decode().replace('\r\n', '\n')
    for item in inv['changes']:
        assert changed.count(item['old']) == item['count']
        changed = changed.replace(item['old'], item['new'])
    assert changed.encode() == git('show', 'HEAD:app/joint_native122/host.py').replace(b'\r\n', b'\n')
    assert git('show', inv['actual_preserved_windows_source'] + ':app/joint_native122/native.py') == git('show', 'HEAD:app/joint_native122/native.py')
    profiles = {}
    for system, proof in physical.items():
        a = proof['application'] if system == 'local' else proof['actual_application']
        for key, context in a['contexts'].items():
            for role, value in context['physical_contexts'].items():
                profiles[system + '/' + key + '/' + role] = value['energy']['prefix111']
        cc = proof['cold']['contexts'] if system == 'local' else proof['cold']
        for opt, context in cc.items():
            profiles[system + '/cold-' + opt] = context['energy']['prefix111']
    total = sum(v['thermal_prefixes'] for v in profiles.values())
    maximum = max(D(v[k]).copy_abs() for v in profiles.values() for k in
                  ['maximum_absolute_prefix_residual_J_cm2', 'maximum_absolute_local_residual_J_cm2'])
    assert total == 9108 and maximum <= D('1e-9')
    assert all(v['fixed_prefix_and_local_gate_J_cm2'] == '1e-9' and v['precision_digits'] == 100
               and not v['reported_residual_used_as_closing_term'] for v in profiles.values())
    # Current reader provenance belongs to the enclosing actual-head report.
    # Keep every original producer/source identity in these immutable proofs;
    # avoid duplicating a changing reader HEAD inside scientific observations.
    physical = copy.deepcopy(physical)
    for system, proof in physical.items():
        proof['application' if system == 'local' else 'actual_application'].pop('actual_reader_source')
    return dict(status='SIX_PROFILE_ORIGINAL_NATIVE_PUBLICATION_ABORT_RETRY_COLD_AND_COMPLETE_DECLARED_WARM_ENERGY_PASS',
        previous121=previous, physical_proofs=physical, total_profiles=6,
        actual_original_thermal_prefixes=total, actual_preparation_aborts=6,
        actual_accepted_publication_failures_and_retries=6, full_native_pairs_equal_original=18,
        accepted_changed_suffix_days=18, runtime_refusal_controls=72, C_publisher_failure_stages=26,
        fixed_energy_gate_J_cm2='1e-9', maximum_actual_local_or_cumulative_energy_residual_J_cm2=str(maximum),
        joint_native_publication_qualified=True, original_E112_actual_heat_owner_preserved=True,
        original_Ubuntu_profile_refusal_retained_not_PASS=True, Windows_completed_proof_reused=True,
        whole_SWAP_energy_qualified=False, all_legacy_private_heap_qualified=False,
        old_closed_owners_executed=False, old_owner_HEAD_projected=False,
        compiler_executions=0, model_executions=0)
