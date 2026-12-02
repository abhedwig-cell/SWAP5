"""Read-only prospective AQ29 old-binary 28-term observer; no inferior calls or writes.
The producer/native/BUILD identities remain efe54107a920d83d94690126c2853491b07d0a43.
An outer diagnostic must verify the original artifact, binary and day1053 before use.
No observation produced by this source alone constitutes a complete run PASS.
"""
import gdb,json,os,struct
OUT=os.environ['SWAP5_AQ29_TERMS_OUTPUT']
COUNT=0
MAX_RECORDS=128

def scalar(symbol,code='d'):
    address=int(gdb.parse_and_eval('(void*)&'+symbol))
    raw=bytes(gdb.selected_inferior().read_memory(address,struct.calcsize('<'+code)))
    return dict(raw_little_endian_hex=raw.hex(),value=struct.unpack('<'+code,raw)[0])

def vector(symbol,count):
    address=int(gdb.parse_and_eval('(void*)&'+symbol))
    raw=bytes(gdb.selected_inferior().read_memory(address,count*8))
    return dict(raw_little_endian_hex=raw.hex(),values=list(struct.unpack('<'+str(count)+'d',raw)))

def formation_inputs():
    count=scalar('__mod_grid_MOD_numnod','i')
    n=count['value'];assert 1<=n<=1000
    return dict(numnod=count,dz=vector('__mod_grid_MOD_dz',n),
     theta=vector('__variables_MOD_theta',n),thetm1=vector('__variables_MOD_thetm1',n),
     instantaneous={key:scalar(symbol) for key,symbol in {
      'nraidt':'__mod_meteo_MOD_nraidt','nird':'__mod_irrigation_MOD_nird',
      'qssdisum':'__mod_irrigation_MOD_qssdisum','qrosum':'__mod_re_global_MOD_qrosum',
      'qdrtot':'__mod_drain_MOD_qdrtot',
      **{key:'__variables_MOD_'+key for key in ['pond','pondm1','runon','runots','qbot','epd','reva']}
     }.items()})

class Returned(gdb.FinishBreakpoint):
    def __init__(self,address):
        super().__init__(gdb.newest_frame(),internal=True)
        self.address=address
    def stop(self):
        global COUNT
        raw=bytes(gdb.selected_inferior().read_memory(self.address,28*8))
        record=dict(kind='actual-original-28-exported-binary64-terms',index=COUNT,
                    terms_raw_little_endian_hex=raw.hex(),terms=list(struct.unpack('<28d',raw)),
                    formation_inputs=formation_inputs(),
                    state={n:scalar('__variables_MOD_'+n) for n in ['dt','tcum','t1900','ivolbeg']},
                    budget={n:scalar('__hybrid_day_window_MOD_'+n) for n in ['budget_start','budget_total','budget_step']},
                    original_function_called_by_observer=False,inferior_state_written=False)
        with open(OUT,'a',encoding='utf8') as f:f.write(json.dumps(record)+'\n')
        COUNT+=1
        if COUNT>=MAX_RECORDS:
            # Stop the debugger at the declared cap; outer runner records this
            # as a censored diagnostic, never a successful model day.
            return True
        return False
class Entered(gdb.Breakpoint):
    def stop(self):
        Returned(int(gdb.parse_and_eval('$rdi')))
        return False

gdb.execute('set pagination off');gdb.execute('set confirm off')
gdb.execute('set language c');gdb.execute('set disable-randomization off')
Entered('__hybrid_ria12_aquifer_terminal_water_MOD_terminal_water_terms',internal=True)
gdb.execute('run')
