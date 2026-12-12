"""Inverse-exact one-branch discriminator from the accepted actual54 caller."""


def render(source):
    edits=[
      ('subroutine science54_headcalc()', 'subroutine science55_headcalc()'),
      (" call science54_record('caller-restored.bin')\n call RootExtraction(2)\n call science54_record('root-revalidated.bin')",
       " call science54_record('caller-restored.bin')\n call science54_record('dirty-root-entering-retry.bin')"),
      (" call science54_record('revalidated-retry.bin')",
       " call science54_record('original-unrevalidated-retry.bin')\n"
       " open(newunit=u,file='original-unrevalidated-retry.txt',status='new',action='write')\n"
       " write(u,*)fldecdt,numbit,dt,maxit\n close(u)")]
    result=source
    for old,new in edits:
        assert result.count(old)==1,old
        result=result.replace(old,new,1)
    inverse=result
    for old,new in reversed(edits):
        assert inverse.count(new)==1
        inverse=inverse.replace(new,old,1)
    assert inverse==source
    # Keep the qualified original head observer's external I/O symbol and exact
    # serializer. No new numerical source or hidden state access is introduced.
    assert result[result.index('subroutine science54_record(name)'):]==source[source.index('subroutine science54_record(name)'):]
    return result,edits
