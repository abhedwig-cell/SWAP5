"""Opt-in exact native paired phi common subexpression; frozen copies only."""
from pathlib import Path


def patch_transfer(path, enabled=False):
    p = Path(path).absolute()
    if p.is_symlink() or p.stat().st_nlink != 1:
        raise ValueError('independent source required')
    for q in p.parents:
        if (q / '.git').exists() or q.is_symlink() or getattr(q, 'is_junction', lambda: False)():
            raise ValueError('Git/linked source refused')
    raw = p.read_bytes()
    if not enabled:
        return
    nl = '\r\n' if b'\r\n' in raw else '\n'
    s = raw.decode().replace('\r\n', '\n')
    if 'native_phi_pair' in s:
        raise ValueError('already patched')

    def once(a, b):
        nonlocal s
        if s.count(a) != 1:
            raise ValueError(('paired phi anchor', a[:80], s.count(a)))
        s = s.replace(a, b, 1)

    once(' pure real(real64) function phi(zeta,scalar)result(value)\n', ''' ! Same native phi arithmetic. Share only the deterministic common term;
 ! each Gauss accumulation below retains its original arithmetic and order.
 pure subroutine native_phi_pair(zeta,momentum,scalar_value)
  real(real64),intent(in)::zeta
  real(real64),intent(out)::momentum,scalar_value
  real(real64)::term
  if(zeta<0)then
   momentum=(1-16*zeta)**(-.25d0)
   scalar_value=momentum**2
  else
   term=0
   if(zeta<2000)term=2d0/3*zeta*(6-.35d0*zeta)*exp(-.35d0*zeta)
   momentum=1+zeta+term
   scalar_value=1+zeta*sqrt(1+2d0/3*zeta)+term
  endif
 end subroutine
 pure real(real64) function phi(zeta,scalar)result(value)
''')
    once('  real(real64)::a,b,mid,half,z,correction,decay\n',
         '  real(real64)::a,b,mid,half,z,correction,decay,pm,pc\n')
    once('''     value(1)=value(1)+half*w(j)*phi(z*inv_l,scalar)*correction
     if(both)then
      correction=1
      if(length>0)correction=1-c2*decay
      value(2)=value(2)+half*w(j)*phi(z*inv_l,.true.)*correction
     endif
''', '''     if(both)then
      call native_phi_pair(z*inv_l,pm,pc)
      if(scalar)pm=pc
      value(1)=value(1)+half*w(j)*pm*correction
      correction=1
      if(length>0)correction=1-c2*decay
      value(2)=value(2)+half*w(j)*pc*correction
     else
      value(1)=value(1)+half*w(j)*phi(z*inv_l,scalar)*correction
     endif
''')
    p.write_bytes(s.replace('\n', nl).encode())
