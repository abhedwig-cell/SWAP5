"""Model2-only texture input and its actual active-layer mathematical domain.

Keep the hydraulic37 reference and original weighted redistribution unchanged.
Read the authentic silt/clay fields when tillage model2 consumes them, including
without heat. Other tillage models acquire no new texture requirement. Zero clay
is refused on affected layers without an invented epsilon or extrapolation.
"""
import hashlib
import original_tillage_hydraulic_reference as hydraulic

ORIGINAL_SHA=hydraulic.ORIGINAL_SHA
REFERENCE_SHA='b7798e9a377756835da18f8c2958794983c7b4f70237082053b315c539939190'


def helpers():
    return ('\r\n'.join([
      '',
      '   subroutine Read_Tillage_Model2_Texture',
      '      ! Called inside the existing Read_Tillage RDinit context.',
      '      ! Models1/3 do not consume these fields and must not require them.',
      '      if (i_n_model /= 2) return',
      "      call RDfdor('psilt',0.0d0,1.0d0,psilt,NumLay,NumLay)",
      "      call RDfdor('pclay',0.0d0,1.0d0,pclay,NumLay,NumLay)",
      '   end subroutine Read_Tillage_Model2_Texture',
      '',
      '   logical function Tillage_Model2_Texture_Ready() result(ok)',
      '      use, intrinsic :: ieee_arithmetic, only: ieee_is_finite',
      '      ! Only affected horizons enter Change_MvGpars and its silt/clay ratio.',
      '      ! A zero-clay horizon below the affected range is not excluded.',
      '      ok=.true.',
      '      if (i_n_model /= 2) return',
      '      ok=.false.',
      '      if (MaxNumSoilHo < 1 .or. MaxNumSoilHo > NumLay) return',
      '      if (.not.all(ieee_is_finite(psilt(1:MaxNumSoilHo)))) return',
      '      if (.not.all(ieee_is_finite(pclay(1:MaxNumSoilHo)))) return',
      '      if (any(psilt(1:MaxNumSoilHo) < 0d0).or.any(psilt(1:MaxNumSoilHo) > 1d0)) return',
      '      if (any(pclay(1:MaxNumSoilHo) <= 0d0).or.any(pclay(1:MaxNumSoilHo) > 1d0)) return',
      '      ok=.true.',
      '   end function Tillage_Model2_Texture_Ready',
    ])+'\r\n').encode('cp1252')


def patches():
    selected=b"         if (rdinqr('i_n_model')) call RDsinr ('i_n_model', 1, 3, i_n_model)\r\n"
    depth=b'      call det_MNSH\r\n'
    start=b'   real(8)              :: wcs_last, Epsilon\r\n'
    end=b'   end subroutine Read_Tillage\r\n'
    return [
      (selected,selected+b'         call Read_Tillage_Model2_Texture\r\n'),
      (depth,depth+b'      if (.not.Tillage_Model2_Texture_Ready()) &\r\n'+
       b"         call swap_error('DoTillage', 'Model2 requires defined positive clay on affected horizons')\r\n"),
      (start,start+b'   if (.not.Tillage_Model2_Texture_Ready()) &\r\n'+
       b"      call swap_error('Change_MvGpars', 'Model2 requires defined positive clay on affected horizons')\r\n"),
      (end,end+helpers()),
    ]


def apply(base):
    result=base
    for old,new in patches():
        assert result.count(old)==1 and new not in result
        result=result.replace(old,new,1)
    inverse=result
    for old,new in reversed(patches()):inverse=inverse.replace(new,old,1)
    assert inverse==base
    return result


def reference(original):
    result=apply(hydraulic.reference(original))
    assert hashlib.sha256(result).hexdigest()==REFERENCE_SHA
    return result


def source(original):
    reference(original)
    base=hydraulic.source(original);result=apply(base)
    assert result.count(hydraulic.REFERENCE_SHA.encode())==6
    result=result.replace(hydraulic.REFERENCE_SHA.encode(),REFERENCE_SHA.encode())
    magics=[(b'SW5THI01',b'SW5TXI01'),(b'SW5THP01',b'SW5TXP01'),(b'S5THJ001',b'S5TXJ001')]
    for old,new in magics:
        assert result.count(old)==2 and new not in result;result=result.replace(old,new)
    inverse=result.replace(REFERENCE_SHA.encode(),hydraulic.REFERENCE_SHA.encode())
    for old,new in magics:inverse=inverse.replace(new,old)
    for old,new in reversed(patches()):inverse=inverse.replace(new,old,1)
    assert inverse==base
    return result

# NEVER MERGE hydraulic tillage source ownership negative
