"""GDB observation only: read original candidate terms without writing state."""
import gdb
import json
import os
import struct
import sys

sys.dont_write_bytecode = True
OUT = os.environ['SWAP5_AQ29_GDB_OUTPUT']
ADDRESSES = {}
SAMPLES = {}
TOTAL_CALLS = 0
FIELDS = {
    **{key: '__variables_MOD_' + key for key in
       ('dt', 'dtmin', 'tcum', 't1900', 'fact_dt_fldect')},
    **{key: '__hybrid_day_window_MOD_' + key for key in
       ('budget_start', 'budget_total', 'budget_step')},
}


def scalar(symbol):
    if symbol not in ADDRESSES:
        ADDRESSES[symbol] = int(gdb.parse_and_eval('(void*)&' + symbol))
    raw = bytes(gdb.selected_inferior().read_memory(ADDRESSES[symbol], 8))
    return struct.unpack('<d', raw)[0], raw.hex()


def memory(symbol, size):
    if symbol not in ADDRESSES:
        ADDRESSES[symbol] = int(gdb.parse_and_eval('(void*)&' + symbol))
    return bytes(gdb.selected_inferior().read_memory(ADDRESSES[symbol], size))


class TermsReturned(gdb.FinishBreakpoint):
    def __init__(self, pointer, fields):
        super().__init__(gdb.newest_frame(), internal=True)
        self.pointer, self.fields = pointer, fields

    def stop(self):
        raw = bytes(gdb.selected_inferior().read_memory(self.pointer, 28 * 8))
        record = dict(kind='original-returned-complete-receipt', original_candidate_scalars=self.fields,
                      actual_original_28_double_terms_hex=raw.hex(),
                      actual_original_28_double_terms=list(struct.unpack('<28d', raw)),
                      original_physical_state_written_by_observer=False,
                      original_function_called_by_observer=False)
        with open(OUT, 'a', encoding='utf8') as stream:
            stream.write(json.dumps(record) + '\n')
        return False


class OriginalRetry(gdb.Breakpoint):
    def stop(self):
        dt, _ = scalar(FIELDS['dt'])
        if dt > 1e-6 or struct.unpack('<i', memory('__variables_MOD_fldecdt', 4))[0] == 0:
            return False
        fields = {key: dict(value=scalar(symbol)[0], raw_little_endian_hex=scalar(symbol)[1])
                  for key, symbol in FIELDS.items()}
        nodes = struct.unpack('<i', memory('__mod_grid_MOD_numnod', 4))[0]
        assert nodes == 34
        arrays = {key: memory('__variables_MOD_' + key, 8 * nodes).hex()
                  for key in ('h', 'hm1', 'theta', 'thetm1')}
        with open(OUT, 'a', encoding='utf8') as stream:
            stream.write(json.dumps(dict(kind='original-next-retry', original_candidate_scalars=fields,
                                         original_34_node_arrays_hex=arrays,
                                         original_physical_state_written_by_observer=False)) + '\n')
        return False


class TermsEntered(gdb.Breakpoint):
    def stop(self):
        global TOTAL_CALLS
        TOTAL_CALLS += 1
        dt, _ = scalar(FIELDS['dt'])
        if dt > 1e-6 and TOTAL_CALLS > 3:
            return False
        fields = {key: dict(value=scalar(symbol)[0], raw_little_endian_hex=scalar(symbol)[1])
                  for key, symbol in FIELDS.items()}
        key = (fields['dt']['raw_little_endian_hex'], fields['tcum']['raw_little_endian_hex'])
        count = SAMPLES.get(key, 0)
        SAMPLES[key] = count + 1
        if count < 3 and sum(SAMPLES.values()) < 400:
            # Original explicit-shape Fortran terms(28) uses a reference in RDI
            # on this genuine x86-64 System V executable. Read after its return.
            TermsReturned(int(gdb.parse_and_eval('$rdi')), fields)
        return False


gdb.execute('set pagination off')
gdb.execute('set confirm off')
gdb.execute('set language c')
gdb.execute('set disable-randomization off')
TermsEntered('__hybrid_ria12_aquifer_terminal_water_MOD_terminal_water_terms', internal=True)
OriginalRetry('timecontrol_', internal=True)
gdb.execute('run')
