"""Independent observer qualification against actual immutable emitted states.

No compiler/model calls; changed bytes occur only in labelled negative controls.
"""
import argparse
import hashlib
import importlib.util
import io
import json
import math
import struct
import sys
import zipfile
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'app/hybrid_water'))
from macro_inventory_general07 import InventoryMaterial, material_from_source_packet, read_inventory
from native_inventory import read_native as admitted_andelst_inventory


def load_evidence():
    spec = importlib.util.spec_from_file_location('immutable_raw', ROOT/'tests/macro_release06/data.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.Evidence(), module.DATA


def qualify(output):
    output.mkdir(parents=True, exist_ok=False)
    evidence, commit = load_evidence()
    actual, record_counts, maximum_residual = [], {}, 0.0
    semantic_native, semantic_material = None, None
    independent_counts, independent_ledgers, whole_period = {}, [], {}
    for opt in ('O0', 'O2'):
        ub = evidence.read('evidence/ubuntu481-'+opt+'/artifact.zip')
        with zipfile.ZipFile(io.BytesIO(ub)) as ubuntu:
            for host in ('Windows', 'Ubuntu'):
                if host == 'Windows':
                    packet = evidence.read('builds/'+opt+'/build006/input/native-input/material.bin')
                    def read(name):
                        day = int(name.split('/')[0].split('-')[1])
                        prefix = opt+('-initial006' if day <= 3 else '-full006')
                        return evidence.read('evidence/'+prefix+'/'+name)
                    rows = [json.loads(s) for s in evidence.read('evidence/'+opt+'-full006/daily.jsonl').splitlines()]
                else:
                    packet = ubuntu.read(f'macro-release06-{opt}/build006/input/native-input/material.bin')
                    def read(name):
                        return ubuntu.read('macro-release06-evidence/public-run/'+name)
                    rows = [json.loads(s) for s in ubuntu.read('macro-release06-evidence/public-run/daily.jsonl').splitlines()]
                material = material_from_source_packet(packet)
                assert len(rows) == 481
                ins, outs, origin, last = [], [], None, None
                for day, row in enumerate(rows, 1):
                    before_body = read(f'day-{day:04d}/native.bin-initial.bin')
                    body = read(f'day-{day:04d}/native.bin')
                    before, state = read_inventory(before_body, material), read_inventory(body, material)
                    old = admitted_andelst_inventory(body, packet)
                    assert all(state[key] == old[key] for key in old), (host, opt, day)
                    assert before['stocks_cm'] == row['stocks_start_cm'] and state['stocks_cm'] == row['stocks_end_cm']
                    assert state['native_geometry_certified'] and state['clock'] == day and before['clock'] == day-1
                    residual = math.fsum([state['stock_cm'], -before['stock_cm'], -row['in_cm'], row['out_cm']])
                    assert abs(residual) <= 1e-9
                    maximum_residual = max(maximum_residual, abs(residual))
                    if origin is None:
                        origin = before['stock_cm']
                    ins.append(row['in_cm']); outs.append(row['out_cm']); last = state['stock_cm']
                    assert abs(math.fsum([last, -origin, -math.fsum(ins), math.fsum(outs)])) <= 1e-9
                    actual.append(dict(host=host, optimization=opt, day=day, sha256=state['sha256']))
                    if semantic_native is None:
                        semantic_native, semantic_material = body, material
                record_counts[host+'-'+opt] = len(rows)
                whole_period[host+'-'+opt] = math.fsum([last, -origin, -math.fsum(ins), math.fsum(outs)])

                folder = f'accepted-output-controlsindependent009-{opt}'
                if host == 'Windows':
                    prefix = 'evidence/'+folder+'/'
                    result = evidence.json(prefix+'RESULT.json')
                    source = evidence.read('builds/'+opt+'/accepted-output-controlsindependent009/accepted_output_controls.f90')
                    get = lambda name: evidence.read(prefix+name)
                else:
                    prefix = 'macro-release06-evidence/'+folder+'/'
                    result = json.loads(ubuntu.read(prefix+'RESULT.json'))
                    source = ubuntu.read(f'macro-release06-{opt}/accepted-output-controlsindependent009/accepted_output_controls.f90')
                    get = lambda name: ubuntu.read(prefix+name)
                assert result['complete'] and result['independent_application']
                assert hashlib.sha256(source).hexdigest() == result['generated_source_sha256']
                assert b'dz=10d0/numnod' in source and b'static_volume=0.05_real64*dz' in source
                assert get('cold-initial.bin') == get('hot-checkpoint.bin')
                assert get('cold-final.bin') == get('hot-final.bin')
                assert set(result['files']) == {'hot-initial.bin', 'hot-checkpoint.bin',
                                                'hot-final.bin', 'cold-initial.bin', 'cold-final.bin'}
                observed = {}
                for name, digest in result['files'].items():
                    body = get(name)
                    assert hashlib.sha256(body).hexdigest() == digest
                    q = struct.unpack('<'+str((len(body)-4)//8)+'q', body[:-4])
                    n = q[13]; nd = q[26+2*n+2]
                    assert n == 2 and nd == 1 and q[1] == 2
                    # These geometric values come from the actual original generated
                    # compiled fixture above, not from an assumed Andelst packet.
                    dz = tuple(10.0/n for _ in range(n))
                    z = tuple(-(i+.5)*dz[i] for i in range(n))
                    material2 = InventoryMaterial(q[3], nd, z, dz, tuple(.05*d for d in dz), result['generated_source_sha256'])
                    state = read_inventory(body, material2)
                    observed[name] = state
                    assert not state['native_geometry_certified'] and state['stocks_cm'][3] == 0
                    assert not state['restart_imported'] and not state['solver_convergence_verified']
                    actual.append(dict(host=host, optimization=opt, independent_native=name, sha256=digest))
                independent_counts[host+'-'+opt] = len(result['files'])
                for command in result['commands']:
                    if 'INDEPENDENT_APPLICATION_PASS' not in command.get('stdout', ''):
                        continue
                    line = next(s for s in command['stdout'].splitlines() if 'INDEPENDENT_APPLICATION_PASS' in s)
                    fields = line.split(); action = fields[1]; values = list(map(float, fields[2:]))
                    assert action in ('hot', 'cold') and len(values) == 7
                    first, last = observed[action+'-initial.bin'], observed[action+'-final.bin']
                    assert abs(first['stock_cm']-values[0]) <= 1e-12 and abs(last['stock_cm']-values[1]) <= 1e-12
                    balance = math.fsum([last['stock_cm'], -first['stock_cm'], -values[2], values[3]])
                    assert abs(balance) <= 1e-9 and values[3] > 0
                    assert abs(last['stocks_cm'][1]-values[5]) <= 1e-12 and values[6] == 0
                    independent_ledgers.append(dict(host=host, optimization=opt, action=action, residual_cm=balance))

    controls = []
    body, material = semantic_native, semantic_material
    words = (len(body)-4)//8; n = len(material.dz_cm); start = 26+2*n
    array = start+7+material.domains; surface = start+7+material.domains+5*material.domains*n+n
    def corrupt(label, index, value, kind='q'):
        mutable = bytearray(body)
        struct.pack_into('<'+kind, mutable, 8*index, value)
        struct.pack_into('<I', mutable, len(mutable)-4, zlib.crc32(mutable[:-4]))
        original = bytes(mutable)
        try:
            read_inventory(mutable, material)
        except ValueError:
            pass
        else:
            raise AssertionError('Semantic negative accepted: '+label)
        assert bytes(mutable) == original
        controls.append(dict(label=label, crc_correct=True, refused=True, no_mutation=True, sha256=hashlib.sha256(original).hexdigest()))
    corrupt('wrong-envelope-magic', 0, 0)
    corrupt('wrong-material-identity', 3, material.parameter_id-1)
    corrupt('wrong-raster-count', 13, n-1)
    corrupt('wrong-payload-length', 14, 1)
    corrupt('wrong-domain-count', start+2, material.domains+1)
    corrupt('negative-macro-stock', array+4*material.domains*n, -1.0, 'd')
    corrupt('nonfinite-matrix-stock', 26+n, float('nan'), 'd')
    corrupt('wrong-native-certificate', surface+19, material.parameter_id-1)
    corrupt('wrong-certified-geometry', surface+22+n, 2.0*material.dz_cm[0], 'd')
    corrupt('negative-canopy-stock', surface+3, -1.0, 'd')
    mutable = bytearray(body); mutable[0] ^= 1
    try:
        read_inventory(mutable, material)
    except ValueError:
        controls.append(dict(label='bad-CRC', crc_correct=False, refused=True))
    else:
        raise AssertionError('Bad CRC accepted')
    report = dict(scope='Independent read-only dimensioned native water inventory, actual unchanged original emitted proof. Not new model execution, public mapping or field qualification.',
                  data_commit=commit, source_commit=__import__('subprocess').check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
                  Andelst_native4_daily_records=record_counts,
                  all_existing_Andelst_inventory_fields_bit_exact=True,
                  independent_native2_records=independent_counts,
                  independent_shape=dict(nodes=2, domains=1, depth_cm=10, static_fraction=.05),
                  independent_is_manufactured_verification_not_field_data=True,
                  maximum_daily_residual_cm=maximum_residual, semantic_controls=controls,
                  original_initial_whole_period_residual_cm=whole_period,
                  independent_hot_cold_native_ledger_readback=independent_ledgers,
                  original_native_vectors=actual, compiler_calls=0, native_calls=0,
                  public_project_mapping_qualified=False, second_authentic_field_qualified=False,
                  canonically_admitted=False, complete=True)
    (output/'RESULT.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items()if k not in ('original_native_vectors','semantic_controls')}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--output', type=Path, required=True)
    qualify(parser.parse_args().output)
