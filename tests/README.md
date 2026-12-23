# Test vectors (rewrite\tests)

Made by the emulator harness rewrite\tools\emulator.py, which runs one routine of DEADLOCK.exe v1.31 in the Unicorn CPU emulator and compares what it does with the routine's formula, a Python function written line by line from its pseudocode. The harness's design and the rounds that made these files: rewrite\review\EMULATOR_DESIGN.md. The memory a vector does not name is the exe's DATA section as the program starts; rewrite\data\data_section.json holds it (written from the exe by rewrite\tools\data_section.py), so the vectors can be run without the exe.

## Files

- `turns`: fifty whole turns played in the original game, with saved games before and after and the generator values (its own README.md). They are not vector files; the harness does not run them.
- One folder per system, named as in rewrite\pseudocode (the routine's System cell).
- `0xADDR_Name.py`: the formula file of a routine.
- `0xADDR_Name.json`: its vector file, written by the harness when the formula agrees with the exe in every run. A formula file with no vector file is a callee's formula, run only from other formulas (for example the C runtime routines 0x461e8c, 0x45f4c4 and 0x45f34c, whose Arguments cell is empty).

## Running

From rewrite\tools, with unicorn 2.1.4 and capstone installed. The exe is named by `--exe PATH`, else by the environment variable DEADLOCK_EXE.

- `python -I -X utf8 emulator.py run ..\tests\<system folder>\0xADDR_Name.py [--runs N] [--seed S] [--no-write] [--exe PATH]`: needs the exe. It runs the formula file's cases in the exe's code and in the formula, and writes the vector file when they agree in every run.
- `python -I -X utf8 emulator.py replay ..\tests\<system folder>\0xADDR_Name.json [--exe PATH]`: with the exe, it runs each vector's inputs in the exe's code again and compares with the expected outputs.
- The same replay when the exe is not there: each vector's inputs run through the formula file beside the vector file (with the callees' formula files), on the bytes of rewrite\data\data_section.json, and the outputs are compared with the expected outputs as `run` compares them, except the bytes of the machine's stack, which a vector does not hold. The routine's code is not run; the routine's Range cell in routines.tsv must hold the vector file's `routine_sha256`. A rewrite checks its own routine the same way: set up the memory from data_section.json and the inputs, run the routine, and compare with `expected`. All 338 vector files (9,618 vectors; 256 files when this was first run) replay this way with 0 differences (session 180; checked again on 2026-12-23, when the two numbers under `code_constants` were added to data_section.json: without them 80 vectors of 8 battle files stopped at 0x42c014). On 2026-12-22 the files of 0x438944, 0x435171 and 0x435205 were made again: they had been recorded while the Arguments and Returns cells of these routines were drafts and no longer replayed after the cells were finished. All 331 files then replayed in the exe's code with 0 differences.

A rewrite in another language also needs, for each vector file, what its formula file says: the answers of the stubbed routines (`STUBS`; the vector file lists only their addresses) and the writes that are not compared (`IGNORE_WRITES`). Addresses from 0x0fef0000 to 0x0fefffff in a vector are places on the harness's stack: do not compare them (for example 135 expected values of 0x42c62a).

## The formula file

- `ADDRESS`: the routine's address.
- `STUBS` (optional): `{address: answer}`. The routine at that address is not run on either side: its call and its 32-bit arguments are logged and compared, and the answer is its return value, a number or a function of the list of arguments. A stub writes no memory.
- `KEEP` (optional, default 40): how many cases go into the vector file.
- `IGNORE_WRITES` (optional): `[(address, size)]`, bytes left out of the comparison (scratch places that stand for stack locals of a caller).
- Some formula files also use `__file__` (to load a formula file beside them) and `m.harness.formula_module(address)` (another formula's module, to set a value of its caller in it, such as a stack address).
- `formula(m, *arguments)`: the arguments in the order of the Arguments cell, those typed `i..` as signed numbers. It returns the routine's result, or None when the Returns cell is none.
- `cases(random, runs)`: yields the cases (the inputs below); `random` is `random.Random(seed)`, seed 175 unless `--seed` is given.
- `m` is the memory as the formula sees it, at the machine's addresses: the exe's image, the case's values over it, and the formula's own writes over those.
  - Reads: `m.u8`, `m.i8`, `m.u16`, `m.i16`, `m.u32`, `m.i32` (address); `m.text(address)` (a zero-ended Latin-1 string); `m.bytes(address, size)`.
  - Writes: `m.set_u8`, `m.set_u16`, `m.set_u32` (address, value); `m.set_bytes(address, data)`.
  - Calls: `m.call(address, *arguments, site=0x...)` runs the callee's own formula file (found by its address in any system folder) or its stub; `site` is the call instruction in the routine under test, used for the draw list.
- The harness puts these names into every formula file before it runs (they are not imported, so a formula run outside the harness has to define them): `u32` and `i32` (the lower 32 bits, unsigned or signed), `sx8` and `sx16` (sign extension), `quotient` and `remainder` (as the processor's idiv: rounded toward zero, the remainder with the dividend's sign), and `ANY`, a call-log argument the formula does not predict (a pointer into the stack).

## The vector file

Head keys: `harness_version`, `exe_sha256`, `address`, `name`, `system`, `routine_sha256` (of the routine's bytes, as in its Range cell), `arguments_cell`, `returns_cell`, `formula_file`, `stubbed_routines`, `runs_compared`, `case_seed`, `result`, `notes` (what the harness saw on the way, such as a read of a stack byte the routine never wrote), `memory_rule`, then `vectors`, a list of `{"inputs": ..., "expected": ...}`.

### The machine both sides start from

- The exe's image at 0x400000: every section of DEADLOCK.exe at its address, the data section with its initial values and the rest 0. Memory a vector does not name holds this initial value (`memory_rule`). A rewrite that replays the vectors needs the data section's initial bytes: rewrite\data\data_section.json lists 0x470000 up to 0x4b4400 as the exe file stores them; the rest of the section, up to 0x580000, is 0. Two numbers lie outside it, among the code, and are read by the formula of 0x42bcbc and so by the battle vectors that call it: 0x42c014 (80-bit float 0.01) and 0x42c020 (32-bit float 0.5); the file gives their bytes under `code_constants`. No other byte of the code or the other sections is read by a formula in any vector.
- Each import slot holds its own unmapped trap address (0x70000000 + 4 x slot), so a call into Windows stops the run; the harness answers only lstrlenA, lstrcpyA, lstrcatA, lstrcmpA, wsprintfA, GlobalAlloc, GlobalFree, VirtualAlloc and VirtualFree.
- The stack: 1 MB at 0x0FE00000, every byte 0xCD; the stack pointer at the routine's first instruction is 0x0FEFF000, where the return address 0x70200000 lies, followed by the arguments.
- Registers at entry: eax 0xA0A0A0A0, ecx 0xC1C1C1C1, edx 0xD2D2D2D2, ebx 0xB3B3B3B3, esi 0x51515151, edi 0xD1D1D1D1, ebp 0xB9B9B9B9.
- The heap: 4 MB at 0x20000000; the case's records lie in its lower half, the blocks the fake allocators hand out in its upper half (from 0x20200000).

### inputs (a case)

The case's values are set in this order, a later one over an earlier one: the seeds, the globals, the record fields.

- `arguments`: `{name: value}`, the names of the Arguments cell; an argument not named is 0. A value is a number or `{"record": name, "offset": n}`, the address of that record plus n (n 0 when left out).
- `first_seed`: the first generator's seed, 32 bits at 0x4dd924. `second_seed`: the second generator's seed, 64 bits at 0x4b3e44, lower half first.
- `globals`: `[[address, type, value]]`, the address as hex text. The types are `u8`, `i8`, `u16`, `i16`, `u32`, `i32` and `ptr` (stored little-endian, the value cut to the type's size), `bytes` (the value is hex text, stored as it is) and `text` (a Latin-1 string, stored with a 0 byte after it). A value may be `{"record": name, "offset": n}`, the address of a record.
- `records`: `{name: {"size": n, "fields": [...]}}` (`fields` is left out or an empty list where all bytes are 0). Each record is a block of the heap, laid out in the order the case names them from 0x20000000, each start rounded up to a multiple of 16; record bytes not named are 0. A field is `[offset, type, value]` (value as for globals, or `{"record": name, "offset": n}` for a pointer to another record) or `[offset, type, [values], stride]`, one value every `stride` bytes from `offset` (stride left out: the type's size).
- `repeat` (optional): the routine is called that many times, each call on the memory the last one left; `returns` is then a list.
- `note` (optional): what the edge case tests.

### expected

- `outcome`: `returned`; `fault: ...` (an unmapped address, a division by zero, a jump outside the code); `not runnable on its own: ...` (it reached a Windows function the harness does not fake); `limit: ...` (more than 2,000,000 basic blocks, an endless loop).
- `returns`: eax cut to the size of the Returns cell's type and always written as an unsigned number, also for an `i16` or `i32` cell (-1 stands as 65535 or 4294967295); null when the Returns cell is none.
- `writes`: `[[place, hex bytes]]`, the final value of every byte the routine wrote outside its stack, neighboring bytes joined into one run (a byte written with the value it already had is listed too). A place is an address (`0x4edc80`) or, inside a record of the case, the record's name and offset (`unit0+0x36`).
- `first_seed_after`, `second_seed_after`: both seeds after the run.
- `draws`: `[[generator, site]]` in the order drawn; the generator is `first` (0x440696), `second` (0x4636fc) or `second short` (0x4636e0), and the site is the call instruction of the routine under test through which the draw was reached.
- `calls`: `[[stub address, [arguments]]]`, the stubbed calls in order; an argument that points into a record of the case is shown as `name+0xNN`, one the formula does not predict (a pointer into the stack) as `any`.
