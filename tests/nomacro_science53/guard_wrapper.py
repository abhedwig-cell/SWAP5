"""Exact caller derivation: restore derived roots, then compare actual retries."""


def render(source):
    edits = [
        (' use MOD_grid,only:numnod,dz,zbotcp',
         ' use original_root_revalidation53,only:revalidate_original_root53\n'
         ' use MOD_grid,only:numnod,dz,zbotcp'),
        (' integer::i,u', ' integer::i,u,oldmax,status'),
        (' swkimpl=1;maxit=1;', ' oldmax=maxit\n swkimpl=1;maxit=1;'),
        (" call science53_record('caller-restored.bin')",
         " call science53_record('caller-restored.bin')\n"
         " call revalidate_original_root53(status)\n"
         " if(status/=0)error stop 533\n"
         " call science53_record('guard-restored.bin')"),
        (' stop 0\nend subroutine', ''' ! Refusals of unsupported policy and dirty physical state must be inert.
 swkimpl=0
 call revalidate_original_root53(status)
 if(status/=53101)error stop 534
 swkimpl=1
 call science53_record('unsupported-policy-after.bin')
 h(1)=h(1)+1d0
 call science53_record('dirty-guard-before.bin')
 call revalidate_original_root53(status)
 if(status/=53103)error stop 535
 call science53_record('dirty-guard-after.bin')
 call SoilWaterStateVar(2)
 call revalidate_original_root53(status)
 if(status/=0)error stop 536
 ! Real caller reduction preserves the actual refusal signal and policy.
 call TimeControl(5)
 maxit=oldmax
 if(fldecdt.or.maxit/=30)error stop 537
 call original_headcalc()
 if(fldecdt)error stop 538
 call science53_record('guard-retry.bin')
 ! Clean direct reference at exactly the same origin, configuration and dt.
 call SoilWaterStateVar(2)
 call revalidate_original_root53(status)
 if(status/=0)error stop 539
 call science53_record('clean-direct-origin.bin')
 call original_headcalc()
 if(fldecdt)error stop 540
 call science53_record('clean-direct-result.bin')
 stop 0
end subroutine''')]
    body = source
    for old, new in edits:
        assert body.count(old) == 1, old
        body = body.replace(old, new, 1)
    reverse = body
    for old, new in reversed(edits):
        assert reverse.count(new) == 1
        reverse = reverse.replace(new, old, 1)
    assert reverse == source
    return body, edits
