"""Original all12 active temperature/vapor state; inactive owners stay separate."""
import hashlib,importlib.util,math,re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
POLICY='original-ria12-active-signed-physical-pressure-state-v2'
REFERENCE_CORRECTION='NOMACRO-RIA12-SIGNED-PHYSICAL-PRESSURE-VAPOR-01'
CODECS={'water':b'S5RAPW01','cde':b'S5RAPC01','cde_aquifer':b'S5RAQC01'}
PROVIDER=Path(__file__).with_name('ria12_active_native.f90')
AQUIFER_PROVIDER=Path(__file__).with_name('ria12_active_aquifer_native.f90')
PATCH=ROOT/'reference/swap-4.3.1/patches/NOMACRO-RIA12-ACTIVE-CONSTITUTIVE-01/source.py'


def selection(directory,original_output=True):
    if not directory:return None
    text=(Path(directory)/'swap.swp').read_text(encoding='cp1252')
    return text_domain(text,original_output)


def text_domain(text,original_output=True):
    active='\n'.join(line.split('!',1)[0] for line in text.splitlines() if not line.lstrip().startswith('*'))
    def tokens(key):return re.findall(r'(?mi)^[ \t]*'+re.escape(key)+r'[ \t]*=[ \t]*([^\r\n]*)',active)
    models=tokens('IHWCKMODEL')
    if not any(re.search(r'(?<![\w.])[+]?0*12(?![\w.])',row) for row in models):return None
    flags={}
    for key in ['HeatOn','VaporCond']:
        values=tokens(key)
        if len(values)!=1:raise ValueError('Missing/ambiguous original RIA '+key)
        token=values[0].strip().upper()
        if token not in ('.FALSE.','FALSE','.F.','F','.TRUE.','TRUE','.T.','T'):
            raise ValueError('Invalid original RIA logical input '+key)
        flags[key]=token in ('.TRUE.','TRUE','.T.','T')
    if not any(flags.values()):return None
    if original_output is False:raise ValueError('Active RIA requires explicit original-output native state')
    if len(models)!=1 or re.fullmatch(r'[+-]?[0-9]+(?:[ \t]+[+-]?[0-9]+)*[ \t]*',models[0]) is None:
        raise ValueError('Missing/ambiguous original active RIA model selectors')
    models=list(map(int,models[0].split()))
    if not models or any(model!=12 for model in models):
        raise ValueError('Mixed RIA columns retain the original max-model dispatch reference-defect decision')
    if tokens('SWAP_SOILS_DB'):raise ValueError('Active RIA requires inline original parameters')
    from experimental_project import switches
    s=switches(active)
    fixed=dict(SWMACRO=0,SWSOPHY=0,SWHYST=0,SWFROST=0,
               SWMETDETAIL=0,SWMONTH=0,SWODAT=0,SWRES=1)
    from ria12_detailed_weather import text_domain as detailed_weather_domain
    detailed=detailed_weather_domain(text,original_output)
    if detailed is not None:fixed.pop('SWMETDETAIL')
    # Original read_solute_cde reads its private SWBR only for SWSOLU=1.
    # Water-only inputs may retain or omit that inactive card. Active CDE
    # uses the existing aquifer ledger, native state and private selector owner.
    aquifer_allowed=(None,0,1) if s.get('SWSOLU')==0 else (0,1)
    if any(s.get(k)!=v for k,v in fixed.items()) or s.get('SWBR') not in aquifer_allowed or s.get('SWSOLU') not in (0,1) or s.get('SWINCO') not in (1,2) or s.get('SWKIMPL') not in (0,1):
        raise ValueError('Active RIA requires its bounded original primary daily water/CDE state domain')
    aquifer=s.get('SWSOLU')==1 and s.get('SWBR')==1
    if aquifer and (s.get('SWDRA')!=1 or s.get('SWSNOW')!=0):
        raise ValueError('Active RIA aquifer requires its existing drainage1 no-Snow CDE state owner')
    if s.get('SWKMEAN') not in range(1,7):
        raise ValueError('Active RIA mean7 needs its distinct original explicit input-data qualification; implicit mean7 is excluded by the original reader')
    if s.get('SWHEA')==0:
        if s.get('SWSNOW')!=0:
            raise ValueError('Original Snow requires soil heat transport')
        if s.get('SWDRA') not in (0,1) or s.get('SWBOTB') not in (5,6,8):
            raise ValueError('Active RIA NoHeat requires its existing original drainage/bottom state owners')
        heat_method=0
    elif s.get('SWHEA')==1 and s.get('SWCALT') in (1,2) and s.get('SWSNOW') in (0,1) and s.get('SWDRA')==1 and s.get('SWBOTB')==6:heat_method=s['SWCALT']
    else:raise ValueError('Active RIA requires its original constant, analytical or numerical temperature state owner')
    for key in ['NPRINTDAY','PERIOD']:
        values=tokens(key)
        if len(values)!=1 or re.fullmatch(r'[+]?[0]*1[ \t]*',values[0]) is None:
            raise ValueError('Active RIA requires original daily '+key+'=1')
    values=tokens('FLPRINTDT')
    if len(values)>1 or values and values[0].strip().upper() not in ('.FALSE.','FALSE','.F.','F'):
        raise ValueError('Active RIA requires original daily output')
    values=tokens('RIA_SWRC_wcsat')
    if len(values)!=1:raise ValueError('Missing/ambiguous original RIA parameters')
    try:saturation=[float(v.replace('D','e').replace('d','e')) for v in values[0].split()]
    except ValueError:raise ValueError('Invalid original RIA saturation parameters') from None
    layers=len(saturation)
    if not layers or len(models) not in (1,layers) or any(not math.isfinite(v) or not 0<v<=1 for v in saturation):
        raise ValueError('Foreign original active RIA parameter layer domain')
    table=re.search(r'(?mi)^\s*ISUBLAY\s+ISOILLAY\s+HSUBLAY\s+NCOMP\s*\n(.*?)^\* End of table',text,re.S)
    if table is None:raise ValueError('Missing original active RIA geometry')
    physical={int(line.split('!')[0].split()[1]) for line in table[1].splitlines() if line.split('!')[0].strip()}
    if physical!=set(range(1,layers+1)):raise ValueError('Active RIA parameter and geometry layers differ')
    return dict(policy=POLICY,active_constitutive=True,models=[12]*layers,kind='cde_aquifer' if aquifer else 'cde' if s['SWSOLU'] else 'water',
                implicit=s['SWKIMPL'],mean=s['SWKMEAN'],heat=s['SWHEA'],heat_method=heat_method,snow=s['SWSNOW'],
                drainage=s['SWDRA'],bottom=s['SWBOTB'],HeatOn=flags['HeatOn'],VaporCond=flags['VaporCond'],
                physical_equations_changed=False,new_physical_state=False,cache_definedness_is_metadata=True,
                reference_correction=REFERENCE_CORRECTION,native_semantic_version=2,
                actual_pressure_state_or_inputs_normalized=False,consistent_original_equations_unchanged=True)


def selected(project):
    if project.macro or not project.original_output:return None
    return selection(project.input_directory,project.original_output)


def source(raw,name):
    spec=importlib.util.spec_from_file_location('original_active_ria_source',PATCH)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module.source(raw,name)


def metadata(project):
    item=selected(project)
    if item is None:return None
    sha=lambda p:hashlib.sha256(p.read_bytes().replace(b'\r\n',b'\n')).hexdigest()
    result=dict(item,native_codec=CODECS[item['kind']].decode(),source_sha256=sha(Path(__file__)),
                native_provider_sha256=sha(PROVIDER),constitutive_patch_sha256=sha(PATCH),
                constitutive_manifest_sha256=sha(PATCH.with_name('manifest.json')),
                input_capture='Actual flags/DP inputs and fixed original cache captured before native read; never deserialized',
                dynamic_cache_capture='Exact original cache only after actual original temperature refresh; explicit definedness preserved')
    from ria12_active_mean_limits import metadata as mean_limits_metadata
    limits=mean_limits_metadata(project)
    if limits is not None:result['mean_zero_limits']=limits
    if item['kind']=='cde_aquifer':
        result['original_aquifer_input_binding']=dict(policy='original-reader-five-real64-aquifer-input-bits-before-native-hydration-v1',
            input_keys=['DAQUIF','POROS','KFSAT','DECSAT','CDRAINI'],native_marker='S5AQIN01',
            source_sha256=sha(AQUIFER_PROVIDER),physical_equations_changed=False)
    return result


def apply_build(output,donor_build,project,patched):
    if selected(project) is None:return patched
    for name in ['MOD_RIA','MOD_MvG_functions']:
        path=output/(name+'.f90')
        if path.exists():raise ValueError('Active RIA requires exact original constitutive preimages')
        path.write_bytes(source((donor_build/'swap-selected'/path.name).read_bytes(),path.name))
    path=ROOT/'reference/swap-4.3.1/patches/NOMACRO-RIA-KSAT-MAPPING-01/source.py'
    spec=importlib.util.spec_from_file_location('active_ria_ksat_binding',path)
    correction=importlib.util.module_from_spec(spec);spec.loader.exec_module(correction)
    correction.verify_original((donor_build/'swap-selected/readswap.f90').read_bytes())
    reader=output/'readswap.f90'
    text=(reader if reader.exists() else donor_build/'swap-selected/readswap.f90').read_text(encoding='cp1252')
    reader.write_text(correction.source(text),encoding='cp1252')
    (output/PROVIDER.name).write_bytes(PROVIDER.read_bytes())
    result=['MOD_RIA','MOD_MvG_functions','ria12_active_native',*(n for n in patched if n not in ('MOD_RIA','MOD_MvG_functions','readswap')),'readswap']
    if selected(project)['kind']=='cde_aquifer':
        (output/AQUIFER_PROVIDER.name).write_bytes(AQUIFER_PROVIDER.read_bytes())
        solute=output/'solute.f90';text=solute.read_text(encoding='cp1252')
        anchor='submodule (MOD_Solute) MOD_Solute_CDE\n'
        if text.count(anchor)!=1:raise ValueError('Foreign original aquifer input namespace')
        text=text.replace(anchor,anchor+'      use hybrid_ria12_active_aquifer_inputs,only:ria12_aquifer_inputs_capture\n',1)
        anchor="          call rdsdor ('cdraini',0.0d0,100.0d0,cdrain)\n"
        if text.count(anchor)!=1:raise ValueError('Foreign original aquifer input reader')
        text=text.replace(anchor,anchor+'          call ria12_aquifer_inputs_capture([daquif,poros,kfsat,decsat,cdrain])\n',1)
        solute.write_text(text,encoding='cp1252')
        result.insert(result.index('solute'),'ria12_active_aquifer_native')
    return result


def render_macro(text,project):
    if selected(project) is None:return text
    begin='    subroutine hybrid_macro_checkpoint(';end='    end subroutine hybrid_macro_checkpoint'
    if text.count(begin)!=1 or text.count(end)!=1:raise ValueError('Foreign active RIA native owner')
    low=text.index(begin);high=text.index(end,low)+len(end);body=text[low:high]
    anchor='      use MOD_grid, only: numnod'
    if body.count(anchor)!=1:raise ValueError('Changed active RIA grid owner')
    body=body.replace(anchor,'      use hybrid_ria12_active_native,only:ria12_active_capture,ria12_active_checkpoint\n'+anchor,1)
    anchor='      if (restoring) then'
    if body.count(anchor)!=1:raise ValueError('Changed active RIA restore entry')
    body=body.replace(anchor,'      call ria12_active_capture()\n'+anchor,1)
    for restoring,anchor in [('.true.','        read(unit,iostat=ios) trailing'),('.false.','      end if\n      close(unit)')]:
        if body.count(anchor)!=1:raise ValueError('Changed active RIA native EOF owner')
        body=body.replace(anchor,'        call ria12_active_checkpoint(unit,'+restoring+')\n'+anchor,1)
    if selected(project)['kind']=='cde_aquifer':
        anchor='      use hybrid_ria12_active_native,only:ria12_active_capture,ria12_active_checkpoint\n'
        if body.count(anchor)!=1:raise ValueError('Foreign active RIA aquifer native imports')
        body=body.replace(anchor,anchor+'      use hybrid_ria12_active_aquifer_inputs,only:ria12_aquifer_inputs_checkpoint\n',1)
        for restoring in ['.true.','.false.']:
            anchor='        call ria12_active_checkpoint(unit,'+restoring+')'
            if body.count(anchor)!=1:raise ValueError('Foreign active RIA aquifer checkpoint placement')
            body=body.replace(anchor,'        call ria12_aquifer_inputs_checkpoint(unit,'+restoring+')\n'+anchor,1)
    return text[:low]+body+text[high:]


def validate(bundle,reference,project):
    item=selected(project)
    if item is None:return
    from ria12_active_mean_limits import validate as validate_mean_limits
    validate_mean_limits(bundle,reference,project)
    original=reference/'build/swap-selected'
    if item['heat_method']==1 and item['snow']:
        from original_output_thermal import domain_source
        if (bundle/'original_output_thermal_domain.f90').read_bytes()!=domain_source(project):
            raise ValueError('Foreign actual analytical RIA Snow output-domain provider')
    if (bundle/'MOD_RIA.f90').read_bytes()!=source((original/'MOD_RIA.f90').read_bytes(),'MOD_RIA.f90'):
        raise ValueError('Foreign actual active RIA constitutive source')
    if (bundle/PROVIDER.name).read_bytes()!=PROVIDER.read_bytes():
        raise ValueError('Foreign actual active RIA native provider')
    if item['kind']=='cde_aquifer':
        if (bundle/AQUIFER_PROVIDER.name).read_bytes()!=AQUIFER_PROVIDER.read_bytes():
            raise ValueError('Foreign original reader aquifer input binding provider')
        reader=(bundle/'solute.f90').read_text(encoding='cp1252')
        anchor="          call rdsdor ('cdraini',0.0d0,100.0d0,cdrain)\n          call ria12_aquifer_inputs_capture([daquif,poros,kfsat,decsat,cdrain])\n"
        if reader.count(anchor)!=1:raise ValueError('Missing actual original aquifer reader input capture')
    if not item['implicit'] and (bundle/'MOD_MvG_functions.f90').read_bytes()!=source((original/'MOD_MvG_functions.f90').read_bytes(),'MOD_MvG_functions.f90'):
        raise ValueError('Foreign actual explicit active RIA conductivity source')
