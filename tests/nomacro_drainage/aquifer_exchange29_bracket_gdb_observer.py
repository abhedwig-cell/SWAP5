"""GDB reads actual persisted V3 mark/choice arguments and returned module state."""
import gdb
import json
import os
import struct
import sys

sys.dont_write_bytecode = True
OUT = os.environ['SWAP5_AQ29_GDB_OUTPUT']
ADDRESSES = {}; TRIALS = {}; WRITTEN_MARKS = 0
PREFIX = '__hybrid_aquifer_trial_bracket_MOD_'


def memory(symbol, size):
    if symbol not in ADDRESSES:
        ADDRESSES[symbol] = int(gdb.parse_and_eval('(void*)&' + symbol))
    return bytes(gdb.selected_inferior().read_memory(ADDRESSES[symbol], size))


def scalar(symbol, code='d'):
    raw = memory(symbol, struct.calcsize('<' + code))
    return dict(value=struct.unpack('<' + code, raw)[0], raw_little_endian_hex=raw.hex())


def state():
    q = {name: scalar('__variables_MOD_' + name) for name in ['dt', 'dtmin', 'tcum', 't1900', 'fact_dt_fldect']}
    q.update({name: scalar('__hybrid_day_window_MOD_' + name) for name in ['budget_start', 'budget_total', 'budget_step']})
    q['numbit'] = scalar('__variables_MOD_numbit', 'i')
    q['bracket_phase'] = scalar(PREFIX + 'phase', 'i')
    q['original_lower'] = scalar(PREFIX + 'original_lower')
    q['mass_limited'] = scalar(PREFIX + 'aq_mass_limited', 'i')
    return q


def write(q):
    q.update(original_physical_or_numerical_state_written_by_observer=False,
             original_function_called_by_observer=False)
    with open(OUT, 'a', encoding='utf8') as stream: stream.write(json.dumps(q) + '\n')


class MarkReturned(gdb.FinishBreakpoint):
    def __init__(self, before, arguments):
        super().__init__(gdb.newest_frame(), internal=True)
        self.before, self.arguments = before, arguments

    def stop(self):
        global WRITTEN_MARKS
        after = state(); key = (self.before['dt']['raw_little_endian_hex'], self.before['tcum']['raw_little_endian_hex'])
        summary = TRIALS.setdefault(key, dict(mark_calls=0, input_rejected_true=0, returned_mass_limited_true=0))
        summary['mark_calls'] += 1
        summary['input_rejected_true'] += int(self.arguments['rejected']['value'] != 0)
        summary['returned_mass_limited_true'] += int(after['mass_limited']['value'] != 0)
        summary['last_mark_numbit'] = after['numbit']['value']
        summary['last_returned_mass_limited'] = after['mass_limited']['value']
        summary['last_original_arguments'] = self.arguments
        if WRITTEN_MARKS < 4096 and (summary['mark_calls'] <= 3 or after['mass_limited']['value'] != 0):
            write(dict(kind='actual-persisted-v3-mark', before=self.before, original_arguments=self.arguments, after=after))
            WRITTEN_MARKS += 1
        return False


class MarkEntered(gdb.Breakpoint):
    def stop(self):
        arguments = {}
        for name, register, code in [('rejected', '$rdi', 'i'), ('limit', '$rsi', 'd'), ('stock', '$rdx', 'd')]:
            pointer = int(gdb.parse_and_eval(register))
            raw = bytes(gdb.selected_inferior().read_memory(pointer, struct.calcsize('<' + code)))
            arguments[name] = dict(value=struct.unpack('<' + code, raw)[0], raw_little_endian_hex=raw.hex())
        MarkReturned(state(), arguments)
        return False


class ChoiceReturned(gdb.FinishBreakpoint):
    def __init__(self, before, summary):
        super().__init__(gdb.newest_frame(), internal=True)
        self.before, self.summary = before, summary

    def stop(self):
        write(dict(kind='actual-persisted-v3-retry-choice', before=self.before,
                   actual_prior_mark_summary=self.summary, after=state()))
        return False


class ChoiceEntered(gdb.Breakpoint):
    def stop(self):
        before = state(); key = (before['dt']['raw_little_endian_hex'], before['tcum']['raw_little_endian_hex'])
        ChoiceReturned(before, dict(TRIALS.get(key, {})))
        return False


gdb.execute('set pagination off'); gdb.execute('set confirm off')
gdb.execute('set language c'); gdb.execute('set disable-randomization off')
MarkEntered(PREFIX + 'aq_mark', internal=True)
ChoiceEntered(PREFIX + 'aq_next_trial', internal=True)
gdb.execute('run')
