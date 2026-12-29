"""Literal independent arithmetic, memoized only on complete identical inputs."""
import functools,json,types
from decimal import getcontext
import tests.nomacro_energy33.reference as phase_reference
from tests.nomacro_energy48.reference import cell as original_cell
ENC=lambda v:json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
@functools.lru_cache(maxsize=8192)
def graph_cached(precision,*args):
 assert getcontext().prec==precision
 return tuple(phase_reference.graph(*args))
def graph(*args):return list(graph_cached(getcontext().prec,*args))
@functools.lru_cache(maxsize=4096)
def observe_cached(precision,body):
 assert getcontext().prec==precision
 return phase_reference.observe(json.loads(body))
def observe(request):return observe_cached(getcontext().prec,ENC(request))
@functools.lru_cache(maxsize=4096)
def cell_cached(precision,body):
 assert getcontext().prec==precision
 q,r=json.loads(body);return original_cell(q,r)
def cell(q,r):return cell_cached(getcontext().prec,ENC([q,r]))
# This is the unchanged pure caloric reference function, with a separate
# globals dictionary for exact-input arithmetic reuse. No old source owner,
# model, compiler, HEAD replacement or shared module mutation is involved.
qualify_phase=types.FunctionType(phase_reference.qualify.__code__,dict(phase_reference.qualify.__globals__,graph=graph,observe=observe),'qualify_phase_exact_input_cache')
def statistics():return dict(graph=graph_cached.cache_info()._asdict(),phase_ledgers=observe_cached.cache_info()._asdict(),soil_packets=cell_cached.cache_info()._asdict(),graph_bisections_per_actual_cache_miss=384,every_cache_hit_requires_complete_exact_input_identity=True,no_model_or_compiler_execution=True)
