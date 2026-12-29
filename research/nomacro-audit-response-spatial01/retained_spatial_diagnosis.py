"""Independent retained-input/geometry/Decimal analysis; no model imports/runs."""
from decimal import Decimal as D, localcontext
from fractions import Fraction
from pathlib import Path
import argparse, hashlib, io, json, re, subprocess, zipfile

AUDIT = '60527ce30ef106ba37dda708d5c56769e49ed6e7'
BASE = '306589fea3353cde0fe61d04d018d3bf93cef759'
CANONICAL = '03ed8c1158115a7d949c5b9ab1abb551bd438af3'
PREFIX = 'docs/audits/SWAP5-NOMACRO-SCIENCE-AUDIT01/'
RAW_SHA = 'b29cac8b884f840291185f664283f76ab8f07401f5adca9d02751047c9173f7a'
SHA = lambda b: hashlib.sha256(b).hexdigest()
ET = {7: 'interception', 9: 'root_uptake', 10: 'pond_evaporation',
      11: 'soil_evaporation', 12: 'sublimation'}


def grid_and_tokens(raw):
    text = raw.decode('cp1252')
    pattern = (r'(?mi)^([ \t]*ISUBLAY[ \t]+ISOILLAY[ \t]+HSUBLAY[ \t]+NCOMP'
               r'[^\r\n]*\r?\n)((?:[ \t]*\d+[^\r\n]*\r?\n)+)')
    matches = list(re.finditer(pattern, text)); assert len(matches) == 1
    table = []; cells = []; depth = Fraction(0)
    for line in matches[0][2].splitlines():
        fields = line.split('!', 1)[0].split(); assert len(fields) == 4
        sub, soil, thickness, count = fields
        thickness = Fraction(D(thickness.replace('D', 'e').replace('d', 'e')))
        count = int(count); assert count > 0 and thickness > 0
        table.append(dict(sub=int(sub), soil=int(soil), thickness=str(thickness), count=count))
        for i in range(count):
            cells.append((depth + i*thickness/count, depth + (i+1)*thickness/count, int(soil)))
        depth += thickness
    normalized_rows = [' '.join([str(v['sub']), str(v['soil']), v['thickness'], '<NCOMP>']) for v in table]
    # This is a comparison-only token view, never a rewritten scientific input.
    skeleton = text[:matches[0].start(2)] + '\n'.join(normalized_rows) + '\n' + text[matches[0].end(2):]
    skeleton = re.sub(r'(?mi)^([ \t]*DTMAX[ \t]*=[ \t]*)[^\s!]+', r'\1<DTMAX>', skeleton)
    tokens = []; assignments = {}
    for line in skeleton.splitlines():
        if line.lstrip().startswith('*'): continue
        body = line.split('!', 1)[0].strip()
        if body: tokens.extend(body.split())
    for match in re.finditer(r'(?mi)^[ \t]*([A-Za-z][A-Za-z0-9_]*)[ \t]*=[ \t]*([^!\r\n]*)', text):
        assignments.setdefault(match[1].upper(), []).append(match[2].strip())
    return table, cells, depth, tokens, assignments


def nested(coarse, fine, factor):
    assert len(fine) == factor * len(coarse)
    for i, (start, end, soil) in enumerate(coarse):
        children = fine[i*factor:(i+1)*factor]
        assert children[0][0] == start and children[-1][1] == end
        assert all(v[2] == soil for v in children)
        assert all(children[j][1] == children[j+1][0] for j in range(factor-1))
    return True


def series(raw, chemical):
    rows = [json.loads(line, parse_float=D) for line in raw.splitlines() if line.strip()]
    assert len(rows) == 400 and [r['day'] for r in rows] == list(range(1, 401))
    initial = sum(rows[0]['stock_start_cm'], D(0))
    if chemical: assert all('solute_ledger_mg_cm2' in r and 'solute_start_mg_cm2' in r for r in rows)
    initial_s = rows[0]['solute_start_mg_cm2'] if chemical else D(0)
    cum = {k: D(0) for k in ['ET', 'drainage', 'bottom', 'solute_drainage', 'solute_bottom']}
    components = {name: D(0) for name in ET.values()}
    result = []; details = []; water_max = solute_max = D(0)
    for index, row in enumerate(rows):
        assert row['committed'] is True
        start, end, q = row['stock_start_cm'], row['stock_end_cm'], row['external_flux_cm']
        assert len(start) == len(end) == 6 and len(q) == 16
        assert all(D(v).is_finite() for v in [*start, *end, *q])
        if index: assert start == rows[index-1]['stock_end_cm']
        residual = sum(end)-sum(start)-sum(q[:7])+sum(q[7:])
        assert abs(residual) <= D('1e-10'); water_max = max(water_max, abs(residual))
        for slot, name in ET.items(): components[name] += q[slot]
        cum['ET'] += sum(q[i] for i in ET)
        cum['drainage'] += q[13]+q[14]; cum['bottom'] += q[15]-q[6]
        if chemical:
            v = row['solute_ledger_mg_cm2']; assert len(v) == 9
            salt = row['solute_end_mg_cm2']-row['solute_start_mg_cm2']-sum(v[2:5])+sum(v[5:8])
            assert abs(salt) <= D('1e-10'); solute_max = max(solute_max, abs(salt))
            cum['solute_drainage'] += v[5]; cum['solute_bottom'] -= v[4]
        result.append(dict(GWL=row['groundwater_cm'], storage_delta=sum(end)-initial,
                           solute_stock_delta=row['solute_end_mg_cm2']-initial_s if chemical else D(0), **cum))
        details.append(dict(day=row['day'], **components, runoff=q[8], flux=q,
                            stock_start=start, stock_end=end))
    return rows, result, details, dict(initial_stores=rows[0]['stock_start_cm'],
        initial_total_water=initial, initial_solute=initial_s,
        inactive_chemical_zero_by_configuration=not chemical,
        max_daily_water_residual=water_max, max_daily_solute_residual=solute_max)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--repo', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True); args = ap.parse_args()
    repo = args.repo.resolve(); out = args.output.resolve(); out.mkdir()
    git = lambda *a: subprocess.check_output(['git', '-c', 'gc.auto=0', '-c', 'maintenance.auto=false', *a], cwd=repo)
    head = git('rev-parse', 'HEAD').decode().strip(); status = git('status', '--porcelain=v1', '--untracked-files=all', '--ignored'); assert not status
    read = lambda name: git('show', AUDIT+':'+PREFIX+name)
    descriptor_raw = read('evidence/RAW_AUDIT_OUTPUTS.index.json'); index = json.loads(descriptor_raw)
    archive = read('evidence/RAW_AUDIT_OUTPUTS.zip')
    assert SHA(archive) == index['sha256'] == RAW_SHA and len(archive) == index['bytes'] == 67199770
    result = dict(status='RUNNING_RETAINED_SPATIAL_DIAGNOSIS', actual_reader_source=head,
        actual_controller_sha256=SHA(Path(__file__).read_bytes()), audit=AUDIT, audit_base=BASE,
        canonical=CANONICAL, audit_archive_sha256=RAW_SHA, input_index_sha256=SHA(descriptor_raw),
        compiler_executions=0, model_executions=0, projects={},
        NAMED_RELEASE_READINESS='QUALIFIED_TECHNICAL_ONLY_FIXED_RC3',
        NOMACRO_FUNCTIONAL_COMPLETENESS='PARTIAL_NOT_QUALIFIED_DENOMINATOR_UNKNOWN',
        NOMACRO_SCIENTIFIC_EQUIVALENCE='NOT_QUALIFIED')
    save = lambda: (out/'RESULT.json').write_text(json.dumps(result, indent=2, default=str)+'\n')
    save()
    try:
        with zipfile.ZipFile(io.BytesIO(archive)) as z, localcontext() as precision:
            precision.prec = 80
            assert len(z.namelist()) == len(set(z.namelist())) == len(index['members']) == 2102
            assert set(z.namelist()) == set(index['members'])
            for name, item in index['members'].items():
                raw = z.read(name); assert len(raw) == item['bytes'] and SHA(raw) == item['sha256']
            result['all_original_raw_member_CRC_and_SHA_verified'] = True
            execution = json.loads(read('evidence/refinement-v2/execution.json'))
            reported = json.loads(read('evidence/refinement_norms.json'))
            for project in ['grass', 'hupsel']:
                selected = [next(v for v in execution['results'] if v['label'] == project+'-dt0.01-grid'+str(f)) for f in [1, 2, 4]]
                config = []; sequences = []; detailed = []; stocks = []; geometries = []; skeletons = []
                for record in selected:
                    label = record['label']; root = 'canonical-v2/'+label
                    assert record['status'] == 'EXECUTED'
                    files = {name: z.read(root+'-input/'+name) for name in record['inputs']}
                    assert all(SHA(raw) == record['inputs'][name] for name, raw in files.items())
                    table, cells, depth, skeleton, assignments = grid_and_tokens(files['swap.swp'])
                    assert assignments['SWMACRO'] == ['0']
                    assert len(assignments['SWSOLU']) == 1; chemical = int(assignments['SWSOLU'][0]) == 1
                    rows, seq, detail, inventory = series(z.read(root+'-full/daily.jsonl'), chemical)
                    meta_raw = z.read(root+'-build/BUILD.json'); meta = json.loads(meta_raw)
                    config.append(dict(label=label, actual_SWPs_sha256=SHA(files['swap.swp']),
                        actual_BUILD_sha256=SHA(meta_raw), actual_journal_sha256=SHA(z.read(root+'-full/daily.jsonl')),
                        declared_policy=[v['command'] for v in execution['events'] if v['label'] == label+'-build'],
                        table=table, nodes=len(cells), total_depth=str(depth),
                        assignments={k: assignments.get(k, ['NOT_PRESENT']) for k in ['SWINCO','SWINITYPE','GWLI','TSTART','TEND','SWSOLU','SWBR','SWSOPHY','IHWCKMODEL','HeatOn'.upper(),'VAPORCOND','SWKIMPL','SWKMEAN','SWHEA','SWCALT','SWBOTB','SWDRA']},
                        non_SWP_input_sha256={k: SHA(v) for k, v in files.items() if k != 'swap.swp'},
                        build_scalar_identity={k:v for k,v in meta.get('identity', {}).items() if isinstance(v, (str, int, float, bool))},
                        actual_flags={k:meta.get('identity', {}).get(k, 'NOT_RECORDED') for k in ['donor_flags','kernel_flags']},
                        inventory=inventory))
                    sequences.append(seq); detailed.append(detail); stocks.append(inventory); geometries.append(cells); skeletons.append(skeleton)
                same_tokens = skeletons[0] == skeletons[1] == skeletons[2]
                same_files = all(v['non_SWP_input_sha256'] == config[0]['non_SWP_input_sha256'] for v in config)
                assert same_tokens and same_files
                assert nested(geometries[0], geometries[1], 2) and nested(geometries[1], geometries[2], 2)
                assert config[0]['total_depth'] == config[1]['total_depth'] == config[2]['total_depth']
                original = next(v for v in reported if v['project'] == project and v['family'] == 'space')
                assert [v['label'] for v in selected] == original['labels']
                metrics = {}; components = {}
                for key in sequences[0][0]:
                    e1 = max(abs(a[key]-b[key]) for a,b in zip(sequences[0], sequences[1]))
                    e2 = max(abs(a[key]-b[key]) for a,b in zip(sequences[1], sequences[2]))
                    assert e1 == D(original['metrics'][key]['coarse_medium_max']) and e2 == D(original['metrics'][key]['medium_fine_max'])
                    with localcontext() as p60:
                        p60.prec = 60; ratio60 = e2/e1 if e1 else None
                    assert ratio60 == (D(original['metrics'][key]['ratio']) if original['metrics'][key]['ratio'] is not None else None)
                    metrics[key] = dict(coarse_medium_max=e1, medium_fine_max=e2,
                        exact_ratio=str(Fraction(e2)/Fraction(e1)) if e1 else None,
                        original_audit_contraction_pass=original['metrics'][key]['contraction_screen_pass'],
                        original_audit_resolution_pass=original['metrics'][key]['resolution_screen_pass'])
                for name in ET.values():
                    diffs = [b[name]-a[name] for a,b in zip(detailed[1], detailed[2])]
                    maxima = max(range(400), key=lambda i: abs(diffs[i]))
                    components[name] = dict(medium_fine_max=max(map(abs,diffs)), worst_day=maxima+1,
                        signed_difference_day400=diffs[-1],
                        first_threshold_crossings={str(t):next((i+1 for i,v in enumerate(diffs) if abs(v)>t), None) for t in [D('1e-8'),D('1e-4'),D('.01')]})
                data = dict(configurations=config, unchanged_non_SWP_inputs=same_files,
                    unchanged_physical_tokens_except_NCOMP_DTMAX=same_tokens, exact_nested_edges_and_materials=True,
                    metrics=metrics, ET_components=components,
                    initial_water_differences=[stocks[i+1]['initial_total_water']-stocks[i]['initial_total_water'] for i in [0,1]],
                    localized_implementation_defect='NOT_ESTABLISHED',
                    same_interpreted_nodal_root_soil_drainage_fields='REQUIRES_SOURCE_AND_STATE_CHECK')
                result['projects'][project] = data; save()
                (out/(project+'-daily-component-differences.json')).write_text(json.dumps([
                    dict(day=i+1, medium_fine={name:detailed[2][i][name]-detailed[1][i][name] for name in ET.values()},
                         metric_medium_fine={key:sequences[2][i][key]-sequences[1][i][key] for key in sequences[0][0]})
                    for i in range(400)], indent=2, default=str)+'\n')
            result['status'] = 'SIX_ACTUAL_RETAINED_SPATIAL_CONFIGURATIONS_AND_NORMS_REPRODUCED_PHYSICAL_ATTRIBUTION_OPEN'
    except Exception as error:
        result.update(status='FAILED_RETAINED_DIAGNOSIS_OR_DATA_CONTRACT_NO_PRODUCTION_CONCLUSION', error=repr(error)); raise
    finally: save()
    assert git('rev-parse', 'HEAD').decode().strip() == head and git('status', '--porcelain=v1', '--untracked-files=all', '--ignored') == status
    print(result['status'])


if __name__ == '__main__': main()
