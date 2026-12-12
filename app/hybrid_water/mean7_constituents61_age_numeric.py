"""Bounded prototype transform of the real AGE provider; no production activation."""
import hashlib
PARENT='01dfcbbf058257d39b9132d473d3994ea0cc595e6bacccf1fe71da0366af280e'
H=lambda b:hashlib.sha256(b).hexdigest()


def changes():
 signature='  subroutine advance_b111_age_tracer_substep(committed,f,candidate,receipt)\n'
 declaration='    type(b111_age_tracer_substep_receipt_t),intent(out)::receipt\n'
 initialize='    receipt=b111_age_tracer_substep_receipt_t()\n'
 amount='      new_amount=committed%age_amount(i)+(agefluxb-agefluxt)+(-agerot-agedrtot+ageprod)*f%dt_day*f%dz_cm(i)\n'
 success='    receipt%status=B111_AGE_SUBSTEP_OK\n'
 anchor='  logical function valid_forcing(f) result(ok)\n'
 helper='''  subroutine mean7age61_add(value,carry,increment)
    real(real64),intent(inout)::value,carry
    real(real64),intent(in)::increment
    real(real64)::adjusted,running
    adjusted=increment-carry
    running=value+adjusted
    carry=(running-value)-adjusted
    value=running
  end subroutine

'''
 return [(signature,signature.replace('receipt)','receipt,roundoff_before,roundoff_after)')),
 (declaration,declaration+'''    real(real64),intent(in),optional::roundoff_before(:)
    real(real64),intent(out),optional::roundoff_after(:)
    real(real64),allocatable::trial_roundoff(:)
'''),
 (initialize,initialize+'''    if(present(roundoff_after))roundoff_after=0d0
    if(present(roundoff_before).neqv.present(roundoff_after))return
    if(present(roundoff_before))then
      if(size(roundoff_after)/=size(roundoff_before))return
      roundoff_after=roundoff_before
      if(.not.allocated(committed%age_amount))return
      if(size(roundoff_before)/=size(committed%age_amount))return
      if(.not.all(ieee_is_finite(roundoff_before)))return
      trial_roundoff=roundoff_before
    end if
'''),
 (amount,'''      if(present(roundoff_before))then
        new_amount=committed%age_amount(i)
        call mean7age61_add(new_amount,trial_roundoff(i),agefluxb-agefluxt)
        call mean7age61_add(new_amount,trial_roundoff(i),(-agerot-agedrtot+ageprod)*f%dt_day*f%dz_cm(i))
      else
'''+amount+'''      end if
'''),
 (success,success+'    if(present(roundoff_after))roundoff_after=trial_roundoff\n'),
 (anchor,helper+anchor)]


def source(text):
 text=text.decode('utf8') if isinstance(text,bytes) else text
 text=text.replace('\r\n','\n')
 if H(text.encode())!=PARENT:raise ValueError('Foreign complete AGE61 numerical prototype parent')
 for before,after in changes():
  if text.count(before)!=1 or after in text:raise ValueError('Foreign AGE61 numerical prototype preimage')
  text=text.replace(before,after,1)
 return text


def parent(text):
 text=text.replace('\r\n','\n');actual=text
 for before,after in reversed(changes()):
  if text.count(after)!=1:raise ValueError('Foreign complete AGE61 numerical prototype')
  text=text.replace(after,before,1)
 if H(text.encode())!=PARENT or source(text)!=actual:raise ValueError('Changed AGE61 beyond optional numerical carry prototype')
 return text
