"""Exact accepted legacy CDE parent, read from real canonical emitter literals."""
import hashlib
ORIGINAL_SHA256='6e451efc04fd555c8ed6eaa4425de1a31e6032d8ab2b806495d94033ade1fa86'
ACCEPTED_PARENT_SHA256='1a769b34177db432e968909be7ef052b6516fcbf9e16fcc2e7ac39bce18696d4'
ACTUAL_EMITTER_SOURCE='e3ec4954002fdb4e2e33f6315ccd156981a76cdf'
ACTUAL_EMITTER_FILE_SHA256='d8ec151f7b3f7708ec08a604fdaeeaf71f8fa3dab19935c21769370148455428'
TIMESTEP_EDIT=('            dtsolu  = min(dtsolu,(dt-tcumsol))\n            dtsolu  = max(dtsolu,dtmin)', '            dtsolu  = max(dtsolu,dtmin)\n            dtsolu  = min(dtsolu,(dt-tcumsol))')
EDITS=[('      module subroutine calc_AgeTracer(task)\n         integer, intent(in) :: task\n      end subroutine calc_AgeTracer', '      module subroutine hybrid_solute_checkpoint(unit,restoring)\n         integer,intent(in)::unit\n         logical,intent(in)::restoring\n      end subroutine hybrid_solute_checkpoint\n      module subroutine calc_AgeTracer(task)\n         integer, intent(in) :: task\n      end subroutine calc_AgeTracer'), ('   public :: solute_CDE, calc_AgeTracer', '   public :: solute_CDE, calc_AgeTracer, hybrid_solute_checkpoint'), ('end submodule MOD_Solute_CDE', "module subroutine hybrid_solute_checkpoint(unit,restoring)\n   use ieee_arithmetic,only:ieee_is_finite\n   use MOD_grid,only:dz\n   integer,intent(in)::unit\n   logical,intent(in)::restoring\n   integer::ios\n   if(restoring)then\n      read(unit,iostat=ios) cmsy(1:numnod),csurf,sampro\n      if(ios/=0)error stop 'Incomplete Hupsel conserved solute state'\n      if(.not.all(ieee_is_finite(cmsy(1:numnod))).or..not.all(ieee_is_finite([csurf,sampro]))) &\n         error stop 'Nonfinite Hupsel conserved solute state'\n      if(any(cmsy(1:numnod)<0d0).or.csurf<0d0.or.sampro<0d0)error stop 'Negative Hupsel solute state'\n      if(abs(sum(cmsy(1:numnod)*dz(1:numnod))+csurf-sampro)>1d-10)error stop 'Unbalanced Hupsel solute state'\n   else\n      write(unit) cmsy(1:numnod),csurf,sampro\n   end if\nend subroutine hybrid_solute_checkpoint\nend submodule MOD_Solute_CDE"), ('           csurf   = 0.0d0\n           samini  = sampro', '           samini  = sampro'), ('               csurf  = csurf + cfluxt                         ! mg cm-2\n               isqtop = qtop*(1.0d0-ArMpSs)*cpond              ! mg cm-2 d-1', '               if (pond==0d0.and.ArMpSs==0d0) then\n                  cfluxt = -csurf\n                  csurf = 0d0\n                  isqtop = cfluxt/dtsolu\n               else\n                  csurf = csurf + cfluxt\n                  isqtop = qtop*(1.0d0-ArMpSs)*cpond\n               end if')]

def source(original):
 if isinstance(original,bytes):original=original.decode('cp1252')
 text=original.replace('\r\n','\n')
 if hashlib.sha256(text.encode('cp1252')).hexdigest()!=ORIGINAL_SHA256:raise ValueError('Foreign actual original CDE source')
 end=text.index('      end subroutine solute_CDE',text.index('dtsolu  = min'))
 before,after=TIMESTEP_EDIT
 if text[:end].count(before)!=1:raise ValueError('Changed original bounded CDE timestep preimage')
 text=text[:end].replace(before,after,1)+text[end:]
 for before,after in EDITS:
  if text.count(before)!=1:raise ValueError('Changed original accepted CDE parent preimage')
  text=text.replace(before,after,1)
 if hashlib.sha256(text.encode('cp1252')).hexdigest()!=ACCEPTED_PARENT_SHA256:raise ValueError('Reconstructed CDE differs from actually accepted complete parent')
 return text
