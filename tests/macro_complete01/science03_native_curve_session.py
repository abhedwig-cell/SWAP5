"""One paid, test-only native curve owner; immutable context, no budget reset."""
import ctypes as ct
import json,os
from pathlib import Path
import mpmath as mp
from run_science03 import COMPILER,sha
from run_science03_pooled_geometry_integral import quad

def native_word(value):return quad(mp.nstr(mp.mpf(value),90))
def upper_word(value):
    value=mp.mpf(value);out=native_word(value)
    if out<value:
        mantissa,exponent=mp.frexp(out)
        out+=mp.ldexp(mp.mpf(1),exponent-113)
    return out
def encoded(value):return mp.nstr(value,90).encode('ascii')

class NativeCurveSession:
    def __init__(self,build,limit=20000):
        self.build=json.loads(Path(build).read_text()) if not isinstance(build,dict) else build
        self.initial_limit=int(limit);assert 0<=self.initial_limit<=20000
        self.spent=0;self.failed=False;self.trace=[];self.handle=ct.c_void_p()
        assert sha(self.build['library'])==self.build['library_sha256']
        unit=self.build['basis_unit'];assert sha(unit['input'])==unit['input_sha256']
        self.directory=os.add_dll_directory(str(COMPILER.parent));self.api=ct.CDLL(self.build['library'])
        ci=ct.c_int;P=ct.POINTER;char=P(ct.c_char)
        self.api.science03_curve_create.argtypes=[ct.c_char_p,ci,ci,P(ct.c_void_p),P(ci),P(ci),P(ci),P(ci)]
        self.api.science03_curve_create.restype=None
        args=[ct.c_void_p,ct.c_char_p,ci,ct.c_char_p,ci,ci,P(ci),P(ci),char,char,char]
        for name in ('science03_curve_query','science03_curve_bound'):
            fn=getattr(self.api,name);fn.argtypes=args;fn.restype=None
        self.api.science03_curve_destroy.argtypes=[P(ct.c_void_p)];self.api.science03_curve_destroy.restype=None
        path=str(unit['input']).encode('utf-8');status=ci();work=ci();order1=ci();order2=ci()
        self.api.science03_curve_create(path,len(path),self.initial_limit,ct.byref(self.handle),ct.byref(status),ct.byref(work),ct.byref(order1),ct.byref(order2))
        self.creation=dict(operation='prepare',status=status.value,work=work.value,orders=[order1.value,order2.value],input_sha256=unit['input_sha256'])
        self._record(self.creation,self.initial_limit)
        assert bool(self.handle.value)==(status.value==1)

    def _record(self,row,limit):
        assert 0<=row['work']<=limit+1
        self.spent+=row['work'];self.trace.append(row)
        assert self.spent<=self.initial_limit+1
        if row['status']==2:self.failed=True

    def _call(self,name,first,second,limit):
        assert self.handle.value and not self.failed
        limit=int(limit);assert 0<=limit<=self.initial_limit-self.spent
        a,b=encoded(first),encoded(second);status=ct.c_int();work=ct.c_int()
        value=ct.create_string_buffer(64);error=ct.create_string_buffer(64);echo=ct.create_string_buffer(64)
        getattr(self.api,name)(self.handle,a,len(a),b,len(b),limit,ct.byref(status),ct.byref(work),value,error,echo)
        row=dict(operation='bound' if name.endswith('bound') else 'query',status=status.value,work=work.value,
            native_centre=str(quad(echo.value.decode('ascii') or '0')),value=str(quad(value.value.decode('ascii') or '0')),allowance=str(quad(error.value.decode('ascii') or '0')),
            native_second=str(second))
        self._record(row,limit);assert mp.mpf(row['native_centre'])==first
        return row

    def query(self,delta,limit,delta_error=0):
        delta=mp.mpf(delta);centre=native_word(delta)
        error=upper_word(abs(delta-centre)+mp.mpf(delta_error))
        return self._call('science03_curve_query',centre,error,limit)

    def bound(self,centre,radius,limit):
        centre=mp.mpf(centre);native=native_word(centre)
        radius=upper_word(mp.mpf(radius)+abs(centre-native))
        return self._call('science03_curve_bound',native,radius,limit)

    def close(self):
        if self.handle.value:self.api.science03_curve_destroy(ct.byref(self.handle))
        assert not self.handle.value
        if self.directory is not None:self.directory.close();self.directory=None

    def __enter__(self):return self
    def __exit__(self,*args):self.close()
