"""Inverse-exact qualification caller extension; no public guard or source fix."""


def render(source):
    edits = [
        (' integer::i,u', ' integer::i,u,oldmax'),
        (' swkimpl=1;maxit=1;', ' oldmax=maxit\n swkimpl=1;maxit=1;'),
        (' stop 0\nend subroutine', ''' ! Same original caller timestep reduction, with its real refusal signal.
 call TimeControl(5)
 maxit=oldmax
 if(fldecdt.or.maxit/=30.or.dt/=(.01d0/3d0))error stop 544
 call original_headcalc()
 if(fldecdt)error stop 545
 call science54_record('revalidated-retry.bin')
 ! Same accepted origin, unchanged hydraulic/root/oxygen configuration and dt.
 call SoilWaterStateVar(2)
 call RootExtraction(2)
 call science54_record('clean-direct-origin.bin')
 call original_headcalc()
 if(fldecdt)error stop 546
 call science54_record('clean-direct-result.bin')
 open(newunit=u,file='actual-retry.txt',status='new',action='write')
 write(u,*)fldecdt,numbit,dt,maxit
 close(u)
 stop 0
end subroutine''')]
    body = source
    for old,new in edits:
        assert body.count(old) == 1, old
        body = body.replace(old,new,1)
    inverse = body
    for old,new in reversed(edits):
        assert inverse.count(new) == 1
        inverse = inverse.replace(new,old,1)
    assert inverse == source
    return body, edits
