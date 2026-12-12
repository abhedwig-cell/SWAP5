"""Explicit model12 liquid Jacobian with existing thermal/Snow physical owners."""
import hashlib,importlib.util,re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
POLICY='original-implicit-ria12-liquid-existing-thermal-state-v1'
CODECS={(0,'water'):b'S5RIW001',(0,'cde'):b'S5RIC001',(1,'water'):b'S5RJW001',(1,'cde'):b'S5RJC001'}
PROVIDER=Path(__file__).with_name('implicit_ria12_state_native.f90')
PATCH=ROOT/'reference/swap-4.3.1/patches/NOMACRO-IMPLICIT-RIA12-DERIVATIVE-01/source.py'


def requested(text):
    active='\n'.join(line.split('!',1)[0] for line in text.splitlines() if not line.lstrip().startswith('*'))
    from experimental_project import switches
    s=switches(active)
    rows=re.findall(r'(?mi)^[ \t]*IHWCKMODEL[ \t]*=[ \t]*([^\r\n]*)',active)
    return s.get('SWKIMPL')==1 and any(re.search(r'(?<![\w.])[+]?0*12(?![\w.])',row) for row in rows)


def selection(directory,original_output=True):
    if not directory:return None
    from ria12_active_state import selection as active_selection
    active=active_selection(directory,original_output)
    if active is not None:return active
    text=(Path(directory)/'swap.swp').read_text(encoding='cp1252')
    if not requested(text):return None
    from implicit_ria12_noheat_state import selection as noheat_domain
    noheat=noheat_domain(directory,original_output)
    if noheat is not None:return noheat
    from original_ria12_thermal import selection as domain
    from experimental_project import switches
    item=domain(directory,original_output,implicit=True)
    if item is None:raise ValueError('Implicit RIA12 requires bounded original numerical-heat liquid domain')
    return dict(item,policy=POLICY,implicit=1,mean=switches(text)['SWKMEAN'])


def describe(text,selectors,boundary,original_output):
    from ria12_active_state import text_domain as active_domain
    active=active_domain(text,original_output)
    if active is not None and active['implicit']:
        return dict(active,SWKIMPL=1,SWKMEAN=active['mean'],hydraulic_model=12,implicit_ria12_composition=True,
                    physical_state_owner='existing-original-water-CDE-numerical-heat-Snow-with-active-RIA-cache',
                    newton_failure_policy='original-implicit-nonconverged-trial-retry-v1',
                    boundary_jacobian_policy='original-implicit-exact-boundary-jacobian-v1',tolerance_changed=False)
    if not requested(text):return None
    if selectors.get('SWHEA')==0:
        from implicit_ria12_noheat_state import describe as noheat_description
        return noheat_description(text,selectors,boundary,original_output)
    fixed=dict(SWMACRO=0,SWKIMPL=1,SWSOPHY=0,SWHYST=0,SWFROST=0,SWDRA=1,SWBOTB=6,SWBBCFILE=0,SWHEA=1,SWCALT=2,SWBR=0,SWMETDETAIL=0)
    if original_output is False or any(selectors.get(k)!=v for k,v in fixed.items()) or boundary.get('SWBOTB')!=6:
        raise ValueError('Implicit RIA12 requires its explicit original-output primary thermal domain')
    if selectors.get('SWKMEAN') not in range(1,7):raise ValueError('Original implicit RIA12 mean7 is unavailable')
    return dict(policy=POLICY,SWKIMPL=1,SWKMEAN=selectors['SWKMEAN'],hydraulic_model=12,implicit_ria12_composition=True,
                physical_state_owner='existing-original-thermal-Snow-water-CDE',
                newton_failure_policy='original-implicit-nonconverged-trial-retry-v1',
                boundary_jacobian_policy='original-implicit-exact-boundary-jacobian-v1',
                physical_equations_changed=False,tolerance_changed=False)


def selected(project):
    if project.macro or not project.original_output:return None
    return selection(project.input_directory,project.original_output)


def source(raw,name,*,active=False):
    if active:
        from ria12_active_state import source as active_source
        return active_source(raw,name)
    spec=importlib.util.spec_from_file_location('explicit_implicit_ria12_derivative',PATCH)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module.source(raw,name)


def metadata(project):
    item=selected(project)
    if item is None:return None
    if item.get('active_constitutive'):
        from ria12_active_state import metadata as active_metadata
        return active_metadata(project)
    from implicit_ria12_noheat_state import POLICY as NOHEAT_POLICY,metadata as noheat_metadata
    if item['policy']==NOHEAT_POLICY:return noheat_metadata(project)
    sha=lambda p:hashlib.sha256(p.read_bytes().replace(b'\r\n',b'\n')).hexdigest()
    return dict(item,native_codec=CODECS[(item['snow'],item['kind'])].decode(),
                source_sha256=sha(Path(__file__)),native_provider_sha256=sha(PROVIDER),
                derivative_patch_sha256=sha(PATCH),derivative_manifest_sha256=sha(PATCH.with_name('manifest.json')),
                input_capture='initialized flags/models/DP parameters captured before first native read; never deserialized',
                physical_equations_changed=False,new_physical_state=False)


def apply_build(output,donor_build,project,patched):
    from ria12_active_state import selected as active_selected,apply_build as active_build
    if active_selected(project) is not None:return active_build(output,donor_build,project,patched)
    from implicit_ria12_noheat_state import POLICY as NOHEAT_POLICY,apply_build as noheat_build
    item=selected(project)
    if item is not None and item['policy']==NOHEAT_POLICY:return noheat_build(output,donor_build,project,patched)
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
    return ['MOD_RIA','MOD_MvG_functions','implicit_ria12_state_native',*(n for n in patched if n not in ('MOD_RIA','MOD_MvG_functions','readswap')),'readswap']


def render_macro(text,project):
    from ria12_active_state import selected as active_selected,render_macro as active_macro
    if active_selected(project) is not None:return active_macro(text,project)
    from implicit_ria12_noheat_state import POLICY as NOHEAT_POLICY,render_macro as noheat_macro
    item=selected(project)
    if item is not None and item['policy']==NOHEAT_POLICY:return noheat_macro(text,project)
    if selected(project) is None:return text
    begin='    subroutine hybrid_macro_checkpoint(';end='    end subroutine hybrid_macro_checkpoint'
    if text.count(begin)!=1 or text.count(end)!=1:raise ValueError('Foreign implicit RIA12 native owner')
    low=text.index(begin);high=text.index(end,low)+len(end);body=text[low:high]
    anchor='      use MOD_grid, only: numnod'
    if body.count(anchor)!=1:raise ValueError('Changed implicit RIA12 grid owner')
    body=body.replace(anchor,'      use hybrid_implicit_ria12_state,only:ria12_capture_inputs,ria12_checkpoint\n'+anchor,1)
    # First executable statement, before any native input can alter a selector.
    anchor='      if (restoring) then'
    if body.count(anchor)!=1:raise ValueError('Changed implicit RIA12 restore entry')
    body=body.replace(anchor,'      call ria12_capture_inputs()\n'+anchor,1)
    for restoring,anchor in [('.true.','        read(unit,iostat=ios) trailing'),('.false.','      end if\n      close(unit)')]:
        if body.count(anchor)!=1:raise ValueError('Changed implicit RIA12 native EOF owner')
        body=body.replace(anchor,'        call ria12_checkpoint(unit,'+restoring+')\n'+anchor,1)
    return text[:low]+body+text[high:]


def native_magic(item):
    if item.get('active_constitutive'):
        from ria12_active_state import CODECS as ACTIVE_CODECS
        return ACTIVE_CODECS[item['kind']]
    from implicit_ria12_noheat_state import POLICY as NOHEAT_POLICY,CODECS as NOHEAT_CODECS
    if item['policy']==NOHEAT_POLICY:return NOHEAT_CODECS[item['kind']]
    return CODECS[(item['snow'],item['kind'])]
