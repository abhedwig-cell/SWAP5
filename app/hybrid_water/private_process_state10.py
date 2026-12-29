"""Owner-local state support for the pinned original crop/root/heat routines.

This is an application adapter, not a physical implementation. The supported
declaration grammar fails closed. Generated state types never store addresses.
Allocation status, lower/upper bounds and typed values are retained separately.
"""
import hashlib
import json
import re
from pathlib import Path

POLICY = 'original-private-crop-root-heat-v1'


def require_project(project):
    # This profile qualifies original water/crop/heat ownership. Active soil-N
    # has additional owners. Uncorrected microscopic lookup arrays have an
    # undefined legacy dry-end/tail and are not an admissible native payload.
    if not project.input_directory or not project.original_output or project.macro:
        raise ValueError('Private owner policy requires explicit original-output nonmacro input')
    from experimental_project import crop_entries
    root=Path(project.input_directory);control=(root/'swap.swp').read_text(encoding='cp1252')
    nutrient=re.findall(r'(?mi)^\s*SWCROPSNM\s*=\s*(\d+)\b',control)
    if nutrient and (len(nutrient)!=1 or int(nutrient[0])!=0):
        raise ValueError('Private water/crop/heat policy does not admit active soil-N owners')
    crop=re.findall(r'(?mi)^\s*SWCROP\s*=\s*(\d+)\b',control)
    if crop==['0']:return
    for name,_ in crop_entries(control):
        text=(root/(name+'.crp')).read_text(encoding='cp1252')
        drought=re.findall(r'(?mi)^\s*SWDROUGHT\s*=\s*(\d+)\b',text)
        if len(drought)!=1 or int(drought[0])!=1:
            raise ValueError('Private owner profile requires the qualified original Feddes root domain')
OWNERS = (
    ('interface_plant', 'plant_interface'),
    ('variables', 'MOD_re_global'),
    ('fixed', 'MOD_fixed'),
    ('wofostnut', 'MOD_wofost_nut'),
    ('wofost', 'MOD_wofost'),
    ('MOD_cropdevelopment', 'MOD_cropdevelopment'),
    ('oxygenstress', 'O2_pars'),
    ('RWU_micro', 'mod_RWU_micro'),
    ('rootextraction', 'MOD_rootextraction'),
    ('temperature', 'MOD_SoilTemperature'),
)
# A SAVE statement without a list applies to every eligible local. Arguments,
# parameters and imported constants remain in their original owner/scope.
BLANKET = {'wofost': ('totass', 'assim')}
EXCLUDE = {('plant_interface', 'unit_crp'): 'live input file unit; reconstructed by original crop initialization'}


def split_items(s):
    depth = 0
    begin = 0
    result = []
    for i, c in enumerate(s):
        depth += (c == '(') - (c == ')')
        if c == ',' and depth == 0:
            result.append(s[begin:i].strip()); begin = i + 1
    result.append(s[begin:].strip())
    return result


def rename_identifiers(source, mapping):
    # Input keys, diagnostics and paths inside literals are part of the original
    # I/O contract. Never rename them when promoting an identically named local.
    token = r"'(?:''|[^'])*'|\"(?:\"\"|[^\"])*\"|![^\n]*|\b[A-Za-z_]\w*\b"
    def replace(match):
        value=match[0]
        return mapping.get(value.lower(),value) if value[0] not in "'\"!" else value
    return re.sub(token,replace,source)


def statements(s):
    """Declarations in this pinned source do not use quoted exclamation marks."""
    pending = ''
    for line in s.splitlines():
        line = line.split('!', 1)[0].strip()
        if not line:
            continue
        pending += ' ' + line.lstrip('&').strip().rstrip('&')
        if line.endswith('&'):
            continue
        yield pending.strip()
        pending = ''
    if pending:
        raise ValueError('Unfinished original source continuation')


def declarations(s):
    fields = []
    in_type = False
    for line in statements(s):
        if re.match(r'^type\s+(?!\()(\w+)\s*$', line, re.I):
            in_type = True; continue
        if re.match(r'^end\s*type\b', line, re.I):
            in_type = False; continue
        if in_type or re.match(r'^(use|public|private|implicit|save)\b', line, re.I):
            continue
        if re.match(r'^real\(8\)\s+GAir,GAirdry$', line, re.I):
            line = 'real(8) :: GAir,GAirdry'
        if not re.match(r'^(real|integer|logical|character|type)\b', line, re.I):
            continue
        if '::' not in line:
            raise ValueError('Unsupported original declaration: ' + line)
        left, right = line.split('::', 1)
        if re.search(r'\bparameter\b', left, re.I):
            continue
        if re.search(r'\bpointer\b|\btarget\b', left, re.I):
            raise ValueError('Address-bearing owner state needs an explicit contract: ' + line)
        if re.search(r'\bintent\s*\(', left, re.I):
            continue
        for item in split_items(right):
            value = item.split('=', 1)[0].strip()
            m = re.fullmatch(r'(\w+)\s*(\(.*\))?', value)
            if not m:
                raise ValueError('Unsupported owner field: ' + value)
            name, shape = m.groups()
            dim = re.search(r'\bdimension\s*\(([^()]*)\)', left, re.I)
            dimensions = shape[1:-1] if shape else (dim[1] if dim else '')
            rank = len(split_items(dimensions)) if dimensions else 0
            alloc = bool(re.search(r'\ballocatable\b', left, re.I))
            clean = re.sub(r',\s*save\b', '', left, flags=re.I).strip()
            initializer=item.split('=',1)[1].strip() if '=' in item else None
            fields.append(dict(name=name, declaration=clean + ' :: ' + value,
                               allocatable=alloc, rank=rank,initializer=initializer))
    return fields


def module_region(s, module):
    m = re.search(r'(?im)^\s*module\s+' + re.escape(module) + r'\s*$', s)
    if not m:
        raise ValueError('Missing original owner ' + module)
    e = re.search(r'(?im)^\s*end\s*module\s+' + re.escape(module) + r'\s*$', s[m.end():])
    if not e:
        raise ValueError('Missing original owner end ' + module)
    return m.start(), m.end() + e.end()


def promote(s, module, filename):
    """Move only persistent locals into the SAME original module, with unique names."""
    promoted = []
    records = []
    routines = list(re.finditer(r'(?im)^\s*subroutine\s+(\w+)\s*(\([^\n]*\))?[^\n]*$', s))
    # Reverse replacements keep outer procedure offsets usable for nested heat.
    for head in reversed(routines):
        name = head[1]
        end = re.search(r'(?im)^\s*end\s*subroutine\s+' + re.escape(name) + r'\b[^\n]*', s[head.end():])
        if end is None:
            continue
        stop = head.end() + end.end()
        routine = s[head.start():stop]
        # A nested routine is processed by its own pass; do not capture its locals twice.
        spec_end = re.search(r'(?im)^\s*(select\s+case|if\s*\(|do\b|call\b|return\b|\w+(?:\([^\n]*?\))?\s*=)', routine[head.end()-head.start():])
        if spec_end is None:
            continue
        top = head.end()-head.start()+spec_end.start()
        spec = routine[:top]
        blanket = name.lower() in BLANKET.get(filename, ())
        selected = []
        for line in spec.splitlines():
            if '::' in line and (re.search(r'\bsave\b', line.split('::')[0], re.I) or blanket):
                if re.search(r'\b(intent|parameter)\b', line.split('::')[0], re.I):
                    continue
                selected.extend(declarations(line))
        if not selected:
            continue
        mapping = {f['name'].lower(): 'hps_' + name.lower() + '_' + f['name'].lower() for f in selected}
        kept = []
        for line in routine.splitlines(keepends=True):
            if '::' in line and (re.search(r'\bsave\b', line.split('::')[0], re.I) or blanket and line in spec):
                if not re.search(r'\b(intent|parameter)\b', line.split('::')[0], re.I):
                    continue
            if re.fullmatch(r'\s*save\s*', line, re.I):
                continue
            kept.append(line)
        routine = ''.join(kept)
        routine=rename_identifiers(routine,mapping)
        for field in selected:
            old = field['name']; new = mapping[old.lower()]
            field = dict(field, name=new,
                         declaration=re.sub(r'\b' + re.escape(old) + r'\b', new, field['declaration'], flags=re.I))
            # Preserve explicit local initializers (warning and analytic constants).
            original = next(l for l in spec.splitlines() if '::' in l and re.search(r'\b'+re.escape(old)+r'\b', l.split('::')[1], re.I))
            init = re.search(r'\b'+re.escape(old)+r'\s*=\s*([^!\n,]+)', original, re.I)
            decl = field['declaration'] + (' = ' + init[1].strip() if init else '')
            promoted.append(decl)
            records.append(dict(procedure=name, original_name=old, promoted_name=new, field=field))
        s = s[:head.start()] + routine + s[stop:]
    # Two local SAVEs are I/O or a one-time warning, not physical memory.
    leftovers = []
    for l in s.splitlines():
        if re.match(r'^\s*save\s+\w', l, re.I): leftovers.append(l.strip())
    allowed = ['save    nba'] if filename == 'wofostnut' else []
    if leftovers != allowed:
        raise ValueError(('Unclassified local SAVE', filename, leftovers))
    return s, promoted, records


def copy_fields(fields, destination, origin, active_extents=None):
    result = []
    for f in fields:
        a = destination + f['name']; b = origin + f['name']
        if active_extents and f['name'] in active_extents:
            n = active_extents[f['name']]
            result.append(f'{a}={b}(1:{n})' if not origin else f'{a}=0d0\n{a}(1:{n})={b}')
            continue
        if f['allocatable']:
            bounds = ','.join(f'lbound({b},{i}):ubound({b},{i})' for i in range(1, f['rank']+1))
            result += [f'if(allocated({a}))deallocate({a})', f'if(allocated({b}))then',
                       f'allocate({a}({bounds}))', f'{a}={b}', 'end if']
        else:
            result.append(f'{a}={b}')
    return '\n'.join(result)


def initialization(fields, types, prefix=''):
    result=[]
    for f in fields:
        n=prefix+f['name'];decl=f['declaration']
        if f['allocatable']:
            result.append(f'if(allocated({n}))deallocate({n})')
            continue
        derived=re.match(r'type\s*\(\s*(\w+)\s*\)',decl,re.I)
        if derived:
            result.extend(initialization(types[derived[1].lower()],types,n+'%'))
            continue
        value=f.get('initializer')
        if value is None:
            kind=re.match(r'(real|integer|logical|character)\b',decl,re.I)
            if not kind:raise ValueError('Unclassified original initialization '+decl)
            value={'real':'0d0','integer':'0','logical':'.false.','character':"''"}[kind[1].lower()]
        result.append(n+'='+value)
    return result


def original_types(source):
    return {m[1].lower():declarations(m[2]) for m in re.finditer(
        r'(?ims)^\s*type\s+(\w+)\s*\n(.*?)^\s*end\s*type\s+\1\b',source)}


def codec(fields, module, types, active_extents=None):
    if active_extents:
        return projected_codec(fields, module, types, active_extents)
    prefix = 'hps_' + module.lower()
    decl = '\n'.join('  '+f['declaration'] for f in fields)
    header = f'''\n  public :: {prefix}_capture,{prefix}_rollback,{prefix}_write,{prefix}_read,{prefix}_apply,{prefix}_initialize
  type :: hps_state_t
{decl}
  end type
  type(hps_state_t),save :: hps_origin,hps_pending
  logical,save :: hps_has_origin=.false.,hps_has_pending=.false.
'''
    capture = copy_fields(fields, 'hps_origin%', '')
    rollback = copy_fields(fields, '', 'hps_origin%')
    apply = copy_fields(fields, '', 'hps_pending%')
    writing = []; reading = []
    for f in fields:
        n=f['name']; target='candidate%'+n
        if f['allocatable']:
            rank=f['rank']; bounds=','.join(f'lower({i}):upper({i})' for i in range(1,rank+1))
            writing += [f'write(unit)allocated({n})', f'if(allocated({n}))then',
                        f'write(unit)lbound({n}),ubound({n})', f'write(unit){n}', 'end if']
            reading += ['read(unit,iostat=ios)present_value','if(ios/=0)return','if(present_value)then',
                        f'read(unit,iostat=ios)lower(1:{rank}),upper(1:{rank})','if(ios/=0)return',
                        f'if(any(abs(int(lower(1:{rank}),8))>10000000_8).or.any(abs(int(upper(1:{rank}),8))>10000000_8))return',
                        f'if(any(upper(1:{rank})<lower(1:{rank})-1))return',
                        f'if(product(int(upper(1:{rank}),8)-int(lower(1:{rank}),8)+1_8)>10000000_8)return',
                        f'allocate({target}({bounds}),stat=ios)','if(ios/=0)return',
                        f'read(unit,iostat=ios){target}','if(ios/=0)return','end if']
        else:
            writing.append(f'write(unit){n}')
            reading += [f'read(unit,iostat=ios){target}','if(ios/=0)return']
    clear_pending='\n'.join('if(allocated(hps_pending%'+f['name']+'))deallocate(hps_pending%'+f['name']+')' for f in fields if f['allocatable'])
    zeros='\n'.join(initialization(fields,types))
    body=f'''
subroutine {prefix}_initialize()
{zeros}
end subroutine
subroutine {prefix}_capture()
{capture}
hps_has_origin=.true.
end subroutine
subroutine {prefix}_rollback()
if(.not.hps_has_origin)error stop 'No private owner origin'
{rollback}
hps_has_origin=.false.
end subroutine
subroutine {prefix}_write(unit)
integer,intent(in)::unit
{chr(10).join(writing)}
end subroutine
subroutine {prefix}_read(unit,ok)
integer,intent(in)::unit
logical,intent(out)::ok
type(hps_state_t)::candidate
integer::ios,lower(2),upper(2)
logical::present_value
ok=.false.;hps_has_pending=.false.
{chr(10).join(reading)}
{clear_pending}
hps_pending=candidate
hps_has_pending=.true.;ok=.true.
end subroutine
subroutine {prefix}_apply()
if(.not.hps_has_pending)error stop 'No staged private owner'
{apply}
hps_has_pending=.false.
end subroutine
'''
    return header, body


def transform(source, module, filename):
    oxygen_recomputed = []
    if filename == 'oxygenstress':
        # Reuse the accepted source-owned promotion of the six once-computed
        # arrays and their initialization flag. Other blanket-SAVE locals are
        # assigned on each invocation; waterfilm's saved quadrature result is
        # overwritten by QROMBD/TRAPZD(n=1) before it is read.
        from oxygen_lookup_state import render
        source = render(source)
        oxygen_recomputed = ['OxygenStress per-call locals excluding the six preprocessing arrays and ini',
                             'waterfilmthickness:s (fresh first quadrature before use)']
    begin,end=module_region(source,module)
    owner=source[begin:end]
    c=re.search(r'(?im)^\s*contains\b', owner)
    spec=owner[:c.start()] if c else owner[:re.search(r'(?im)^\s*end\s*module', owner).start()]
    original=declarations(spec)
    if filename == 'oxygenstress':
        original=[f for f in original if not f['name'].lower().startswith('hybrid_')]
    excluded=[dict(field=f['name'],reason=EXCLUDE[(module,f['name'].lower())]) for f in original if (module,f['name'].lower()) in EXCLUDE]
    original=[f for f in original if (module,f['name'].lower()) not in EXCLUDE]
    owner,promoted,records=promote(owner,module,filename)
    fields=original+[r['field'] for r in records]
    assert len({f['name'].lower() for f in fields})==len(fields)
    header,body=codec(fields,module,original_types(owner))
    if module=='MOD_cropdevelopment':
        header+='\n logical,save::hps_crop_restored=.false.\n public::hps_crop_mark_restored\n'
        body+='\nsubroutine hps_crop_mark_restored()\nhps_crop_restored=.true.\nend subroutine\n'
        anchor='            if (fl_initialize .OR. fl_start_croprotation) then'
        if owner.count(anchor)!=1:raise ValueError('Changed original crop cold initialization boundary')
        owner=owner.replace(anchor,'            if ((fl_initialize.and..not.hps_crop_restored) .OR. fl_start_croprotation) then')
        anchor='               if (.NOT. fl_initialize) then'
        if owner.count(anchor)!=1:raise ValueError('Changed original crop event reset boundary')
        owner=owner.replace(anchor,'               if (.NOT.fl_initialize.or.hps_crop_restored) then')
        anchor='         vcover = 1.d0 - dexp(-1.d0 * kdir * kdif * lai)'
        if owner.count(anchor)!=1:raise ValueError('Changed original crop daily continuation boundary')
        owner=owner.replace(anchor,anchor+'\n         hps_crop_restored=.false.')
    c=re.search(r'(?im)^\s*contains\b', owner)
    if c:
        owner=owner[:c.start()]+'\n'+'\n'.join(promoted)+header+owner[c.start():]
        e=re.search(r'(?im)^\s*end\s*module',owner)
        owner=owner[:e.start()]+body+owner[e.start():]
    else:
        e=re.search(r'(?im)^\s*end\s*module',owner)
        owner=owner[:e.start()]+'\n'+'\n'.join(promoted)+header+'\ncontains\n'+body+owner[e.start():]
    return source[:begin]+owner+source[end:],dict(module=module,fields=fields,promoted_locals=records,excluded=excluded,recomputed_scratch=oxygen_recomputed)


def apply_build(output, selected, patched):
    output=Path(output);selected=Path(selected);inventory=[]
    for filename,module in OWNERS:
        original=(selected/(filename+'.f90')).read_text(encoding='cp1252')
        # Build on the already selected application transformations. Inventory
        # only original owner fields; checkpoint staging is separate adapter memory.
        emitted=output/(filename+'.f90')
        current=emitted.read_text(encoding='cp1252') if filename in patched else original
        transformed,row=transform(original,module,filename)
        a,b=module_region(original,module);na,nb=module_region(transformed,module)
        ca,cb=module_region(current,module)
        if current[ca:cb]!=original[a:b]:
            if filename == 'oxygenstress':
                # The existing lookup renderer is exactly the parent above.
                from oxygen_lookup_state import render
                expected=render(original)
                if current != expected:
                    raise ValueError('Additional oxygen transformation needs reconciliation')
                current=original
                ca,cb=module_region(current,module)
        if current[ca:cb]!=original[a:b]:
            # Preserve existing management adapters. Add only our exact owner
            # declarations/procedures and local promotions, without a second copy.
            # For these sources the only original persistent local is the warning;
            # shared blanket SAVE helpers are transformed by the same routine.
            current,_,_=promote(current,module,filename)
            header,body=codec(row['fields'],module,original_types(original))
            if module=='MOD_cropdevelopment':
                # The same two ownership edits as transform(), while retaining
                # the existing interception management correction literally.
                header+='\n logical,save::hps_crop_restored=.false.\n public::hps_crop_mark_restored\n'
                body+='\nsubroutine hps_crop_mark_restored()\nhps_crop_restored=.true.\nend subroutine\n'
                from donor_sources import replace
                current=replace(current,'            if (fl_initialize .OR. fl_start_croprotation) then',
                                '            if ((fl_initialize.and..not.hps_crop_restored) .OR. fl_start_croprotation) then')
                current=replace(current,'               if (.NOT. fl_initialize) then',
                                '               if (.NOT.fl_initialize.or.hps_crop_restored) then')
                anchor='         vcover = 1.d0 - dexp(-1.d0 * kdir * kdif * lai)'
                current=replace(current,anchor,anchor+'\n         hps_crop_restored=.false.')
            additions=[]
            for record in row['promoted_locals']:
                n=record['promoted_name']
                match=re.search(r'(?im)^.*::\s*'+re.escape(n)+r'\b[^\n]*',transformed)
                assert match;additions.append(match[0])
            ca,cb=module_region(current,module);owner=current[ca:cb]
            c=re.search(r'(?im)^\s*contains\b',owner)
            if not c:raise ValueError('Changed owner missing contains: '+module)
            owner=owner[:c.start()]+'\n'+'\n'.join(additions)+header+owner[c.start():]
            e=re.search(r'(?im)^\s*end\s*module',owner)
            owner=owner[:e.start()]+body+owner[e.start():]
            transformed=current[:ca]+owner+current[cb:]
        emitted.write_text(transformed,encoding='cp1252')
        row['original_source_LF_sha256']=hashlib.sha256(original.encode('cp1252')).hexdigest()
        row['generated_source_sha256']=hashlib.sha256(emitted.read_bytes()).hexdigest()
        inventory.append(row)
        if filename in patched:patched.remove(filename)
    schema=hashlib.sha256(json.dumps(inventory,sort_keys=True).encode()).hexdigest()
    imports='\n'.join('use '+m+',only:'+','.join('hps_'+m.lower()+'_'+a for a in ('capture','rollback','write','read','apply','initialize')) for _,m in OWNERS)
    calls=lambda action:'\n'.join('call hps_'+m.lower()+'_'+action+'()' for _,m in OWNERS)
    writes='\n'.join('call hps_'+m.lower()+'_write(unit)' for _,m in OWNERS)
    reads='\n'.join('call hps_'+m.lower()+'_read(unit,ok)\nif(.not.ok)return' for _,m in OWNERS)
    coordinator=f'''module private_process_state10
{imports}
use MOD_cropdevelopment,only:hps_crop_mark_restored
implicit none
private
public::private_capture,private_rollback,private_write,private_read,private_apply,private_initialize
logical,save::staged=.false.,storage_initialized=.false.
contains
subroutine private_initialize()
if(storage_initialized)return
{calls('initialize')}
storage_initialized=.true.
end subroutine
subroutine private_capture()
if(.not.storage_initialized)error stop 'Private owner storage was not initialized'
{calls('capture')}
end subroutine
subroutine private_rollback()
if(.not.storage_initialized)error stop 'Private owner storage was not initialized'
{calls('rollback')}
end subroutine
subroutine private_write(unit)
integer,intent(in)::unit
if(.not.storage_initialized)error stop 'Private owner storage was not initialized'
write(unit)'S5PVT010','{schema}'
{writes}
write(unit)'S5PVEND1'
end subroutine
subroutine private_read(unit,ok)
integer,intent(in)::unit
logical,intent(out)::ok
integer::ios
character(8)::magic
character(64)::schema
staged=.false.;ok=.false.
if(.not.storage_initialized)error stop 'Private owner storage was not initialized'
read(unit,iostat=ios)magic,schema
if(ios/=0)return
if(magic/='S5PVT010'.or.schema/='{schema}')return
{reads}
read(unit,iostat=ios)magic
ok=ios==0.and.magic=='S5PVEND1'
staged=ok
end subroutine
subroutine private_apply(cold)
logical,intent(in),optional::cold
if(.not.storage_initialized)error stop 'Private owner storage was not initialized'
if(.not.staged)error stop 'Private process restore has no complete staged image'
{calls('apply')}
if(present(cold))then
 if(cold)call hps_crop_mark_restored()
end if
staged=.false.
end subroutine
end module
'''
    (output/'private_process_state10.f90').write_text(coordinator)
    # All owner procedures must be available before the coordinator and native
    # application adapters compile. Recompile actual clients against new modules.
    ordered=[name for name,_ in OWNERS]
    patched[:0]=ordered+['private_process_state10']
    result=dict(policy=POLICY,schema=schema,owners=inventory,qualified=False)
    (output/'PRIVATE_PROCESS_INVENTORY10.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


def native_adapter(output):
    """Append a staged owner section to the existing native application codec."""
    from donor_sources import replace
    output=Path(output)
    # FL_CROPCALENDAR in the legacy end file denotes payload presence, whereas
    # the private owner image retains the actual calendar flag. A checkpoint
    # in a fallow gap must still carry defined crop state for the next crop.
    path=output/'swapoutput.f90';source=path.read_text(encoding='cp1252')
    start=source.index('   subroutine inoutend (task)')
    end=source.index('      case (2)',start)
    body=source[start:end]
    body=replace(body,'                                     swdra, swhyst, swsnow, sw_end, sw_endtype, sw_endfilter',
                      '                                     swdra, swhyst, swsnow, sw_end, sw_endtype, sw_endfilter, swcrop')
    body=replace(body,'      logical              :: rw_status, found',
                      '      logical              :: rw_status, found, hps_crop_payload')
    body=replace(body,'               if (fl_cropcalendar) then',
                      '               hps_crop_payload = fl_cropcalendar\n'
                      '               if(rw==2)hps_crop_payload=swcrop==1\n'
                      '               if (fl_cropcalendar.or.(rw==2.and.hps_crop_payload)) then')
    marker='call my_rwslog(unit_ini, rw, fl_cropcalendar, "FL_CROPCALENDAR")'
    if body.count(marker)!=2:raise ValueError('Changed original crop payload markers')
    body=body.replace(marker,'call my_rwslog(unit_ini, rw, hps_crop_payload, "FL_CROPCALENDAR")')
    body=replace(body,'if (.NOT. fl_cropcalendar) call swap_error',
                      'if (.NOT. hps_crop_payload) call swap_error')
    source=source[:start]+body+source[end:];path.write_text(source,encoding='cp1252')
    path=output/'macropore.f90';source=path.read_text(encoding='cp1252')
    m=re.search(r'(?ims)^\s*subroutine hybrid_macro_checkpoint\b.*?^\s*end subroutine hybrid_macro_checkpoint',source)
    if not m:raise ValueError('Private owner state requires the existing native checkpoint')
    body=m[0]
    body=replace(body,'      implicit none','      use private_process_state10,only:private_read,private_write\n      implicit none')
    body=replace(body,'      logical, intent(in) :: restoring','      logical :: private_ok10\n      logical, intent(in) :: restoring')
    body=replace(body,'        read(unit,iostat=ios) trailing',"        call private_read(unit,private_ok10)\n        if(.not.private_ok10)error stop 'Invalid complete private process state'\n        read(unit,iostat=ios) trailing")
    body=replace(body,'      end if\n      close(unit)','        call private_write(unit)\n      end if\n      close(unit)')
    source=source[:m.start()]+body+source[m.end():];path.write_text(source,encoding='cp1252')
    path=output/'swap.f90';source=path.read_text(encoding='cp1252')
    source=replace(source,'use MOD_wofost,only:hybrid_apply_wofost',
                   'use private_process_state10,only:private_apply,private_initialize\nuse MOD_wofost,only:hybrid_apply_wofost')
    source=replace(source,'if (iTask == 1) then','if (iTask == 1) then\n   call private_initialize()')
    # Crop/root/heat continuation is required by the day's weather/ET owner.
    # Restore before Meteo(2), then let croprotation perform its real daily
    # transition without reinitializing a completely restored active crop.
    source=replace(source,'         call TimeControl(2)',
                   '         call TimeControl(2)\n         if(swinco==3.and.fl_initialize)call private_apply(.true.)')
    path.write_text(source,encoding='cp1252')


def validate_bundle(bundle, metadata):
    if metadata is None:return
    if metadata.get('policy') not in (POLICY,'compact-module-state-v1','compact-module-state-v2'):raise ValueError('Unknown private process policy')
    if metadata.get('policy') in ('compact-module-state-v1','compact-module-state-v2'):
        expected_compact=hashlib.sha256(Path(__file__).with_name('compact_module_state14.py').read_bytes()).hexdigest()
        if metadata.get('compact_generator_sha256')!=expected_compact:raise ValueError('Compact owner generator changed; rebuild')
    expected=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    if metadata.get('generator_sha256')!=expected:raise ValueError('Private owner generator changed; rebuild')
    inv=Path(bundle)/'PRIVATE_PROCESS_INVENTORY10.json'
    if hashlib.sha256(inv.read_bytes()).hexdigest()!=metadata['inventory_sha256']:
        raise ValueError('Private owner inventory differs from build')


ROOT_ACTIVE_EXTENTS16 = {name: 'numnod' for name in (
    'hroot', 'mflux', 'mroot', 'qpotrot', 'qredwet', 'qreddry', 'qredsol', 'qredfrs', 'qredrwu')}


def projected_codec(fields, module, types, extents):
    """Use the same typed codec with explicit fixed-array slice metadata."""
    import copy
    selected = {f['name']: f for f in fields if f['name'] in extents}
    if set(selected) != set(extents) or len(set(extents.values())) != 1:
        raise ValueError('Projection requires one explicit shared active extent')
    n = next(iter(extents.values()))
    if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*', n):
        raise ValueError('Active extent must be an explicit Fortran identifier')
    projected = copy.deepcopy(fields)
    for f in projected:
        if f['name'] in extents:
            if f['allocatable'] or f['rank'] != 1 or not re.fullmatch(r'real\(8\),\s*dimension\(macp\)\s*::\s*'+f['name'], f['declaration'], re.I):
                raise ValueError('Unsupported projected fixed-array declaration')
            f.update(declaration='real(8), allocatable :: '+f['name']+'(:)', allocatable=True)
    header, body = codec(projected, module, types)
    prefix = 'hps_' + module.lower()
    header = header.replace('type :: hps_state_t', 'type :: hps_state_t\n  integer :: hps_extent=0')
    header += f'\n public::{prefix}_live_ready,{prefix}_origin_ready,{prefix}_pending_ready,{prefix}_payload_bytes\n'
    # Initialization belongs to the real original declarations, not snapshots.
    body = body.replace('\n'.join(initialization(projected, types)), '\n'.join(initialization(fields, types)), 1)
    for dest, origin in [('hps_origin%', ''), ('', 'hps_origin%'), ('', 'hps_pending%')]:
        body = body.replace(copy_fields(projected, dest, origin), copy_fields(fields, dest, origin, extents), 1)
    body = body.replace(f'subroutine {prefix}_capture()\n', f'subroutine {prefix}_capture()\nif(.not.{prefix}_live_ready())error stop "Invalid projected live state"\nhps_origin%hps_extent={n}\n')
    body = body.replace("if(.not.hps_has_origin)error stop 'No private owner origin'", f'if(.not.{prefix}_origin_ready())error stop "Invalid projected origin"')
    body = body.replace("if(.not.hps_has_pending)error stop 'No staged private owner'", f'if(.not.{prefix}_pending_ready())error stop "Invalid projected pending"')
    body = body.replace('integer,intent(in)::unit\n', f'integer,intent(in)::unit\nif(.not.{prefix}_live_ready())error stop "Invalid projected live write"\nwrite(unit){n}\n', 1)
    body = body.replace('ok=.false.;hps_has_pending=.false.\n', f'ok=.false.;hps_has_pending=.false.\nread(unit,iostat=ios)candidate%hps_extent\nif(ios/=0)return\nif(candidate%hps_extent/={n}.or.{n}<1.or.{n}>macp)return\n', 1)
    for name in extents:
        old = f'write(unit)allocated({name})\nif(allocated({name}))then\nwrite(unit)lbound({name}),ubound({name})\nwrite(unit){name}\nend if'
        assert old in body
        body = body.replace(old, f'write(unit).true.\nwrite(unit)1,{n}\nwrite(unit){name}(1:{n})')
        anchor = f'allocate(candidate%{name}(lower(1):upper(1)),stat=ios)'
        assert anchor in body
        body = body.replace(anchor, f'if(lower(1)/=1.or.upper(1)/=candidate%hps_extent)return\n'+anchor)
    body = body.replace('hps_pending=candidate', f'if(.not.{prefix}_image_ready(candidate))return\nhps_pending=candidate')
    shape = '\n'.join(f'if(.not.allocated(image%{name}))return\nif(lbound(image%{name},1)/=1.or.size(image%{name})/={n})return' for name in extents)
    tails = '\n'.join(f'do i={n}+1,macp\nif(transfer({name}(i),0_8)/=0_8)return\nenddo' for name in extents)
    body += f'''
logical function {prefix}_live_ready()result(ok)
integer::i
ok=.false.
if({n}<1.or.{n}>macp)return
{tails}
ok=.true.
end function
logical function {prefix}_image_ready(image)result(ok)
type(hps_state_t),intent(in)::image
ok=.false.
if({n}<1.or.{n}>macp.or.image%hps_extent/={n})return
{shape}
ok=.true.
end function
logical function {prefix}_origin_ready()result(ok)
ok=.false.
if(.not.hps_has_origin)return
ok={prefix}_image_ready(hps_origin)
end function
logical function {prefix}_pending_ready()result(ok)
ok=.false.
if(.not.hps_has_pending)return
ok={prefix}_image_ready(hps_pending)
end function
integer(8) function {prefix}_payload_bytes()result(bytes)
bytes=int(storage_size(hps_origin),8)/8_8
{chr(10).join('if(allocated(hps_origin%'+f['name']+'))bytes=bytes+8_8*size(hps_origin%'+f['name']+')' for f in projected if f['allocatable'])}
end function
'''
    return header, body


def apply_active_projection(output, inventory, specifications):
    """Project declared owners through the existing codec and coordinator."""
    import copy
    output=Path(output); result=copy.deepcopy(inventory); checks=[]; origins=[]; roles={}
    for module, spec in specifications.items():
        row=next(r for r in result['owners'] if r['module']==module)
        path=output/(spec['filename']+'.f90'); source=path.read_text(encoding='cp1252')
        types=original_types(source); oldheader,oldbody=codec(row['fields'],module,types)
        header,body=codec(row['fields'],module,types,spec['extents'])
        assert source.count(oldheader)==source.count(oldbody)==1
        source=source.replace(oldheader,header).replace(oldbody,body)
        if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*', module):
            raise ValueError('Invalid projected owner module identifier')
        # The first proven context is the existing immutable MOD_grid extent.
        # Additional bindings require an explicit qualified specification.
        if set(spec['extents'].values()) != {'numnod'}:
            raise ValueError('Unqualified active extent binding')
        start,end=module_region(source,module)
        owner=source[start:end]
        declaration=re.compile(r'(?im)^(\s*module[ \t]+'+re.escape(module)+r'[ \t]*\n)')
        assert len(declaration.findall(owner))==1, 'Ambiguous projected owner declaration'
        owner=declaration.sub(lambda m:m[0]+'   use MOD_grid, only: numnod\n',owner,count=1)
        source=source[:start]+owner+source[end:]
        path.write_text(source,encoding='cp1252'); row['active_extents']=spec['extents'];row['generated_source_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
        prefix='hps_'+module.lower(); checks.append(prefix+'_pending_ready');origins.append(prefix+'_origin_ready');roles[module]=spec['extents']
    # Keep compact14 renderer literal; add only v2's thermal origin preflight.
    path=output/'temperature.f90'; source=path.read_text(encoding='cp1252')
    extra='''
logical function hps_origin_ready16()result(ok)
integer::idx
ok=.false.
if(.not.hps_has_origin14)return
if(.not.hps_column_valid14(hps_origin14))return
idx=hps_bank_index14(hps_origin14%parameter_set_id)
if(idx==0)return
ok=hps_outer_parameters_match14(hps_parameter_bank14(idx)%values)
end function
'''
    pos=source.lower().index('end module mod_soiltemperature');source=source[:pos]+extra+source[pos:]
    source=source.replace(' public::hps_column_state14_t', ' public::hps_origin_ready16\n public::hps_column_state14_t',1);path.write_text(source,encoding='cp1252')
    next(r for r in result['owners'] if r['module']=='MOD_SoilTemperature')['generated_source_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    coordinator=output/'private_process_state10.f90';text=coordinator.read_text()
    imports='\n'.join('use '+m+',only:hps_'+m.lower()+'_pending_ready,hps_'+m.lower()+'_origin_ready' for m in specifications)
    text=text.replace('implicit none\nprivate', imports+'\nuse MOD_SoilTemperature,only:hps_origin_ready16\nimplicit none\nprivate',1)
    anchor="if(.not.staged)error stop 'Private process restore has no complete staged image'"
    text=text.replace(anchor,anchor+'\n'+'\n'.join(f'if(.not.{c}())error stop "Invalid projected pending before any apply"' for c in checks))
    anchor='subroutine private_rollback()'
    begin=text.index(anchor); pos=text.index('call ',begin)
    text=text[:pos]+'if(.not.hps_origin_ready16())error stop "Invalid thermal origin before any rollback"\n'+'\n'.join(f'if(.not.{c}())error stop "Invalid projected origin before any rollback"' for c in origins)+'\n'+text[pos:]
    schema=hashlib.sha256(json.dumps(dict(parent=result['schema'],active_extents=roles),sort_keys=True).encode()).hexdigest()
    text=text.replace(result['schema'],schema).replace('S5PVT014','S5PVT016');coordinator.write_text(text)
    result.update(policy='compact-module-state-v2',schema=schema,active_extent_projection=roles)
    (output/'PRIVATE_PROCESS_INVENTORY10.json').write_text(json.dumps(result,indent=2)+'\n');return result
