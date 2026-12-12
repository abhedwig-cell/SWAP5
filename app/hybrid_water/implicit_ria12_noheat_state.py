"""Bind corrected original RIA12 saturated conductivity across six NoHeat domains."""
import hashlib
import math
import importlib.util
from pathlib import Path
import re

POLICY = 'original-implicit-ria12-liquid-noheat-state-v1'
CODECS = {'water': b'S5RNW001', 'cde': b'S5RNC001'}
PROVIDER = Path(__file__).with_name('implicit_ria12_noheat_state_native.f90')


def selection(directory, original_output=True):
    from ria12_active_state import selection as active_selection
    if active_selection(directory,original_output) is not None:return None
    if not directory:
        return None
    text = (Path(directory) / 'swap.swp').read_text(encoding='cp1252')
    active = '\n'.join(line.split('!', 1)[0] for line in text.splitlines() if not line.lstrip().startswith('*'))
    def tokens(key):
        return re.findall(r'(?mi)^[ \t]*' + re.escape(key) + r'[ \t]*=[ \t]*([^\r\n]*)', active)
    rows = tokens('IHWCKMODEL')
    if not any(re.search(r'(?<![\w.])[+]?0*12(?![\w.])', row) for row in rows):
        return None
    if original_output is False:
        raise ValueError('RIA12 requires explicit original-output native state')
    if len(rows) != 1 or re.fullmatch(r'[+-]?[0-9]+(?:[ \t]+[+-]?[0-9]+)*[ \t]*', rows[0]) is None:
        raise ValueError('Missing/ambiguous original RIA12 model selectors')
    models = list(map(int, rows[0].split()))
    if not models or any(model != 12 for model in models):
        raise ValueError('RIA12 native domain requires model12 in every layer')
    if tokens('SWAP_SOILS_DB'):
        raise ValueError('RIA12 native domain requires inline original RIA parameters')
    from experimental_project import switches
    s = switches(active)
    if s.get('SWHEA') != 0 or s.get('SWKIMPL') != 1:
        return None
    fixed = dict(SWMACRO=0, SWKIMPL=1, SWSOPHY=0, SWHYST=0, SWSNOW=0, SWFROST=0,
                 SWHEA=0, SWBR=0, SWMETDETAIL=0,
                 SWMONTH=0, SWODAT=0, SWRES=1)
    if any(s.get(key) != value for key, value in fixed.items()) or s.get('SWDRA') not in (0, 1) or s.get('SWBOTB') not in (5, 6, 8) or s.get('SWSOLU') not in (0, 1) or s.get('SWINCO') not in (1, 2):
        raise ValueError('RIA12 native domain requires bounded implicit daily boundary water/CDE without heat, Snow, hysteresis or aquifer')
    for key in ('NPRINTDAY', 'PERIOD'):
        values = tokens(key)
        if len(values) != 1 or re.fullmatch(r'[+]?[0]*1[ \t]*', values[0]) is None:
            raise ValueError('RIA12 native domain requires daily ' + key + '=1')
    for key in ('HeatOn', 'VaporCond'):
        values = tokens(key)
        if len(values) != 1 or values[0].strip().upper() not in ('.FALSE.', 'FALSE', '.F.', 'F'):
            raise ValueError('RIA12 native domain requires inactive ' + key)
    flags = tokens('FLPRINTDT')
    if len(flags) > 1 or flags and flags[0].strip().upper() not in ('.FALSE.', 'FALSE', '.F.', 'F'):
        raise ValueError('RIA12 native domain requires original daily output')
    values = tokens('RIA_SWRC_wcsat')
    if len(values) != 1:
        raise ValueError('Missing/ambiguous original RIA12 soil parameters')
    try:
        saturation = [float(value.replace('D', 'e').replace('d', 'e')) for value in values[0].split()]
    except ValueError:
        raise ValueError('Invalid original RIA12 saturation parameters') from None
    layers = len(saturation)
    if not layers or any(not math.isfinite(value) or not 0 < value <= 1 for value in saturation) or len(models) not in (1, layers):
        raise ValueError('Foreign original RIA12 layer domain')
    table = re.search(r'(?mi)^\s*ISUBLAY\s+ISOILLAY\s+HSUBLAY\s+NCOMP\s*\n(.*?)^\* End of table', text, re.S)
    if table is None:
        raise ValueError('Missing original RIA12 soil geometry')
    physical_layers = {int(line.split('!')[0].split()[1]) for line in table[1].splitlines() if line.split('!')[0].strip()}
    if physical_layers != set(range(1, layers + 1)):
        raise ValueError('RIA12 parameter and physical layer counts differ')
    if s.get('SWKMEAN') not in range(1,7):raise ValueError('Original implicit RIA12 excludes mean7')
    return dict(heat=0,snow=0,implicit=1,mean=s['SWKMEAN'],policy=POLICY, drainage=s['SWDRA'], bottom=s['SWBOTB'], models=[12] * layers, kind='cde' if s['SWSOLU'] else 'water',
                nodes_domain='actual original grid', immutable_parameters_per_layer=11,
                physical_equations_changed=False, new_physical_state=False, reference_correction='NOMACRO-RIA-KSAT-MAPPING-01', parameter_binding_corrected=True)


ROOT=Path(__file__).resolve().parents[2]
PATCH=ROOT/'reference/swap-4.3.1/patches/NOMACRO-IMPLICIT-RIA12-DERIVATIVE-01/source.py'

def selected(project):
    if project.macro or not project.original_output:return None
    return selection(project.input_directory,project.original_output)

def source(raw,name):
    from implicit_ria12_state import source as derivative_source
    return derivative_source(raw,name)

def describe(text,selectors,boundary,original_output):
    fixed=dict(SWMACRO=0,SWKIMPL=1,SWSOPHY=0,SWHYST=0,SWFROST=0,SWSNOW=0,SWHEA=0,SWBBCFILE=0,SWBR=0,SWMETDETAIL=0)
    if original_output is False or any(selectors.get(k)!=v for k,v in fixed.items()) or selectors.get('SWDRA') not in (0,1) or boundary.get('SWBOTB') not in (5,6,8):
        raise ValueError('Implicit RIA12 NoHeat requires its original daily boundary domain')
    if selectors.get('SWKMEAN') not in range(1,7):raise ValueError('Original implicit RIA12 mean7 is unavailable')
    return dict(policy=POLICY,SWKIMPL=1,SWKMEAN=selectors['SWKMEAN'],hydraulic_model=12,implicit_ria12_composition=True,
                physical_state_owner='existing-original-NoHeat-water-CDE',
                newton_failure_policy='original-implicit-nonconverged-trial-retry-v1',
                boundary_jacobian_policy='original-implicit-exact-boundary-jacobian-v1',
                physical_equations_changed=False,tolerance_changed=False)

def metadata(project):
    item=selected(project)
    if item is None:return None
    sha=lambda p:hashlib.sha256(p.read_bytes().replace(b'\r\n',b'\n')).hexdigest()
    return dict(item,native_codec=CODECS[item['kind']].decode(),
                source_sha256=sha(Path(__file__)),native_provider_sha256=sha(PROVIDER),
                derivative_patch_sha256=sha(PATCH),derivative_manifest_sha256=sha(PATCH.with_name('manifest.json')),
                input_capture='initialized flags/models/DP parameters captured before first native read; never deserialized',
                physical_equations_changed=False,new_physical_state=False)


def apply_build(output,donor_build,project,patched):
    if selected(project) is None:return patched
    for name in ['MOD_RIA','MOD_MvG_functions']:
        path=output/(name+'.f90')
        if path.exists():raise ValueError('Implicit RIA12 requires exact original constitutive preimages')
        path.write_bytes(source((donor_build/'swap-selected'/path.name).read_bytes(),path.name))
    spec=importlib.util.spec_from_file_location('explicit_ria12_ksat_binding',ROOT/'reference/swap-4.3.1/patches/NOMACRO-RIA-KSAT-MAPPING-01/source.py')
    correction=importlib.util.module_from_spec(spec);spec.loader.exec_module(correction)
    correction.verify_original((donor_build/'swap-selected/readswap.f90').read_bytes())
    reader=output/'readswap.f90';text=(reader if reader.exists() else donor_build/'swap-selected/readswap.f90').read_text(encoding='cp1252')
    reader.write_text(correction.source(text),encoding='cp1252')
    (output/PROVIDER.name).write_bytes(PROVIDER.read_bytes())
    return ['MOD_RIA','MOD_MvG_functions','implicit_ria12_noheat_state_native',*(n for n in patched if n not in ('MOD_RIA','MOD_MvG_functions','readswap')),'readswap']


def render_macro(text,project):
    if selected(project) is None:return text
    begin='    subroutine hybrid_macro_checkpoint(';end='    end subroutine hybrid_macro_checkpoint'
    if text.count(begin)!=1 or text.count(end)!=1:raise ValueError('Foreign implicit RIA12 native owner')
    low=text.index(begin);high=text.index(end,low)+len(end);body=text[low:high]
    anchor='      use MOD_grid, only: numnod'
    if body.count(anchor)!=1:raise ValueError('Changed implicit RIA12 grid owner')
    body=body.replace(anchor,'      use hybrid_implicit_ria12_noheat_state,only:ria12_capture_inputs,ria12_checkpoint\n'+anchor,1)
    # First executable statement, before any native input can alter a selector.
    anchor='      if (restoring) then'
    if body.count(anchor)!=1:raise ValueError('Changed implicit RIA12 restore entry')
    body=body.replace(anchor,'      call ria12_capture_inputs()\n'+anchor,1)
    for restoring,anchor in [('.true.','        read(unit,iostat=ios) trailing'),('.false.','      end if\n      close(unit)')]:
        if body.count(anchor)!=1:raise ValueError('Changed implicit RIA12 native EOF owner')
        body=body.replace(anchor,'        call ria12_checkpoint(unit,'+restoring+')\n'+anchor,1)
    return text[:low]+body+text[high:]
