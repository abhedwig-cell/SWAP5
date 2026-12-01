"""Original active RIA means at exact dry zero K; preserve positive expressions."""
import hashlib
from pathlib import Path
import re

POLICY='original-active-ria12-exact-zero-conductivity-mean-limits-v1'
FUNCTIONS_LF_SHA256='c33ee3145daf0f0276448433090128104890d2bf5f71d79146d98639e524a661'
VALUE_ANCHOR='      ! unweighted arithmic mean\n'
VALUE_GUARD='''      ! Original nonnegative geometric/harmonic mean continuous zero limit.
      ! Never divide by zero, and never replace actual K by a positive floor.
      if (swkmean >= 3 .and. swkmean <= 6 .and. kup >= 0d0 .and. klow >= 0d0) then
         if (kup == 0d0 .or. klow == 0d0) then
            hcomean = 0d0
            return
         end if
      end if
'''
CHAIN='''      real(8) function ria12_mean_chain(prefactor,swkmean,kmain,ksub,dzmain,dzsub)
      ! Composite dK/dh * hgrad * partial(mean)/partial(K).
      ! Actual original RIA dry plateaus have K=0 and dK/dh=0. Their
      ! composite head derivative is zero even when a bare geometric K
      ! partial is infinite. Keep the original positive-K operation order.
      implicit none
      integer, intent(in) :: swkmean
      real(8), intent(in) :: prefactor,kmain,ksub,dzmain,dzsub
      if (swkmean >= 3 .and. swkmean <= 6 .and. kmain >= 0d0 .and. ksub >= 0d0) then
         if (ksub == 0d0) then
            ria12_mean_chain=0d0
            return
         end if
         if (kmain == 0d0) then
            if (prefactor == 0d0) then
               ria12_mean_chain=0d0
               return
            end if
            if (swkmean == 5) then
               ria12_mean_chain=2d0*prefactor
               return
            else if (swkmean == 6) then
               ria12_mean_chain=prefactor/(dzmain/(dzmain+dzsub))
               return
            end if
         end if
      end if
      ria12_mean_chain=prefactor*dkmean(swkmean,kmain,ksub,dzmain,dzsub)
      end function ria12_mean_chain

'''
PREFIX=re.compile(r'dkdh\([^()]*\) \* hgrad\([^()]*\)')


def selected(project):
    from ria12_active_state import selected as active
    item=active(project)
    return item if item is not None and item['mean'] in (3,4,5,6) else None


def render_functions(raw):
    ending=b'\r\n' if b'\r\n' in raw else b'\n'
    normalized=raw.replace(b'\r\n',b'\n')
    if hashlib.sha256(normalized).hexdigest()!=FUNCTIONS_LF_SHA256:
        raise ValueError('Foreign complete original conductivity-mean source')
    anchor=VALUE_ANCHOR.encode();guard=VALUE_GUARD.encode()
    if normalized.count(anchor)!=1:raise ValueError('Changed original mean entry')
    result=normalized.replace(anchor,guard+anchor,1)
    if result.replace(guard+anchor,anchor,1)!=normalized:raise ValueError('Mean value inverse failed')
    return result.replace(b'\n',ending)


def close(text,opening):
    depth=0
    for pos in range(opening,len(text)):
        if text[pos]=='(':depth+=1
        elif text[pos]==')':
            depth-=1
            if depth==0:return pos
    raise ValueError('Unbalanced original mean call')


def inverse_headcalc(text):
    if 'ria12_mean_chain' not in text:return text
    if text.count(CHAIN)!=1:raise ValueError('Changed complete dry-mean chain body')
    result=text.replace(CHAIN,'',1);calls=[]
    for match in re.finditer(r'ria12_mean_chain\(',result):
        opening=match.end()-1;end=close(result,opening)
        prefix=PREFIX.match(result,opening+1)
        if prefix is None or result[prefix.end():prefix.end()+2]!=', ':
            raise ValueError('Foreign dry-mean composite call')
        args=result[prefix.end()+2:end]
        if not args.startswith('swkmean,'):raise ValueError('Changed original mean selector')
        calls.append((match.start(),end+1,prefix[0]+' * dkmean('+args+')'))
    if len(calls)!=8:raise ValueError('Changed eight original Jacobian mean sites')
    for start,end,before in reversed(calls):result=result[:start]+before+result[end:]
    return result


def render_headcalc(text):
    if 'ria12_mean_chain' in text:raise ValueError('Dry-mean source applied twice')
    calls=[]
    for match in PREFIX.finditer(text):
        continuation=' * dkmean('
        if text[match.end():match.end()+len(continuation)]!=continuation:continue
        opening=match.end()+len(continuation)-1;end=close(text,opening)
        args=text[opening+1:end]
        if not args.startswith('swkmean,'):raise ValueError('Changed original Jacobian mean selector')
        calls.append((match.start(),end+1,'ria12_mean_chain('+match[0]+', '+args+')'))
    if len(calls)!=8:raise ValueError('Missing eight original mean chain sites')
    result=text
    for start,end,after in reversed(calls):result=result[:start]+after+result[end:]
    anchor='      function dkmean('
    if result.count(anchor)!=1:raise ValueError('Changed original internal mean derivative')
    result=result.replace(anchor,CHAIN+anchor,1)
    if inverse_headcalc(result)!=text:raise ValueError('Complete mean Jacobian inverse failed')
    return result


def apply_build(output,donor_build,project,patched):
    if selected(project) is None:return patched
    functions=output/'functions.f90'
    if functions.exists() or 'functions' in patched:raise ValueError('Foreign selected mean provider')
    functions.write_bytes(render_functions((donor_build/'swap-selected/functions.f90').read_bytes()))
    head=output/'headcalc.f90'
    if not head.is_file() or 'headcalc' not in patched:raise ValueError('Missing active RIA head owner')
    head.write_text(render_headcalc(head.read_text(encoding='cp1252')),encoding='cp1252')
    return [*patched,'functions']


def validate(bundle,reference,project):
    if selected(project) is None:return
    expected=render_functions((reference/'build/swap-selected/functions.f90').read_bytes())
    if (bundle/'functions.f90').read_bytes()!=expected:raise ValueError('Foreign complete active RIA mean provider')
    head=(bundle/'headcalc.f90').read_text(encoding='cp1252')
    if render_headcalc(inverse_headcalc(head))!=head:raise ValueError('Foreign complete active RIA mean Jacobian')


def metadata(project):
    if selected(project) is None:return None
    return dict(policy=POLICY,source_sha256=hashlib.sha256(Path(__file__).read_bytes().replace(b'\r\n',b'\n')).hexdigest(),
                original_functions_LF_sha256=FUNCTIONS_LF_SHA256,original_positive_K_expressions_and_multiplication_order_unchanged=True,
                zero_K_or_actual_pressure_normalized=False,new_physical_state=False,native_codec_unchanged=True)

# NEVER MERGE actual source identity negative
