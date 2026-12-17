# Sequential accepted-step output

`mod_operational_b2_step_output` is an APP I/O helper, connected at the existing
native initialization and accepted material-output locations. The caller supplies
the unchanged header and13 actual accepted values. No physical computation,
state or admission gate is changed.

- `open_operational_step_output(filename,header,status)` opens a new file once.
- `append_operational_step_output(record,status)` writes the same native G0 CSV
  format, accepting13 finite real64 values only.
- `flush_operational_step_output(status)` synchronizes the open Fortran unit.
- `close_operational_step_output(status)` flushes and closes it.

Open occurs at native B2 initialization; append occurs only at the existing
accepted material-output location. Each complete native day flushes the step
unit before publishing its daily result. I/O errors refuse the run. OFF returns
before opening the step file. The final complete day is flushed, and normal
Fortran process termination closes the unit. No rejected trial calls append.

The focused control writes10000 accepted records, including signed zero and
subnormal positive values. Old per-row open/append/close, sequential daily
flush, and sequential ERROR STOP without explicit final close produce exactly
the same2,940,172bytes/SHA at O0/O2. Sixteen records after the last daily flush
are preserved in the deliberate ERROR STOP control. Duplicate initialization
and nonfinite record refusal add no rows or files.

Measured O2 I/O-only time on the task's compressed NTFS storage is2.199s for
per-row open/close versus0.125s sequential. This is a local I/O benchmark,
not a full1035-day or regional throughput result. The connected dispatch and
daily adapter compile at O0/O2; the native two-day lineage/event/duplicate
controls pass with unchanged daily bytes. A coherent field-image comparison
of actual accepted boundary bytes remains required before promotion.
