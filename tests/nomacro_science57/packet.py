"""Literal independent pure E13 packet decoder; no closed owner executed."""
from tests.nomacro_energy13.driver import FIELDS
def packet_from_bytes(b):
    lines=iter(b.decode().splitlines());p,n=map(int,next(lines).split());values=next(lines).split()
    q=dict(zip(('tref','tmin','tmax'),map(float,values[:3])))
    q.update(properties_available=values[3]=='T',conduction_role=int(values[4]),solid_role=int(values[5]),
      phase_owner=next(lines),conduction_owner=next(lines))
    shapes=dict(phase=[p],cp=[p],href=[p],t0=[n],t1=[n],solid=[n],m0=[p,n],m1=[p,n],face=[p,n+1],
      source_in=[p,n],source_out=[p,n],source_t=[p,n],boundary_t=[p,2],transfer=[p,p,n],conduction=[n+1],heat=[n],
      inventory_known=[p,2],source_t_known=[p,n],boundary_t_known=[p,2],solid_known=[n],conduction_known=[n+1],heat_known=[n],transfer_known=[n])
    for key,kind in FIELDS.items():
        converter=int if kind[0]=='i' else (lambda x:x=='T') if kind[0]=='l' else float
        data=list(map(converter,next(lines).split()));shape=shapes[key]
        def unfold(offset,dims,stride):
            if not dims:return data[offset]
            return [unfold(offset+i*stride,dims[1:],stride*dims[0]) for i in range(dims[0])]
        assert len(data)==__import__('math').prod(shape);q[key]=unfold(0,shape,1)
    assert next(lines,None) is None;return q
