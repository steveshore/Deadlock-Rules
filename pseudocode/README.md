# Pseudocode of DEADLOCK.exe v1.31 (GOG)

One file per routine of the original program, with its facts and its pseudocode, for writing the new version.
The exact form is set out in DESIGN.md (approved by Steve in sessions 116 and 117). This file holds the conventions that every routine file follows, and how to work with the tool.

## What is where

- `routines.tsv`: the index, and the master copy of every routine's facts. It has one row per routine (2,063, one for each tracker Function row), sorted by address. Columns are described in DESIGN.md section 1.
  - Generated columns (Address, Range, System, File, Build order, Tracker, Calls, Called by, and Rules before ` + `) are written by `--scan` and never by hand.
  - Hand-written columns (Name, Status, Arguments, Returns, Reads, Writes, Random, Data, Tests, and Rules after ` + `) are written by the session that writes the routine.
- `<system folder>\0x<address>_<Name>.md`: one file per named routine. The folders are named like the docs files in `rewrite\docs` (for example `13_interface`).
- `<system folder>\README.md`: made by `pseudocode.py --readme` (never typed): the system's entry routines, call tree and random draws in call order, and a link to `BUILD_ORDER.md`.
- `<system folder>\BUILD_ORDER.md`: made by `pseudocode.py --readme` with the README (never typed): the system's routines by build order, grouped by Status. System 13 also has `main_screen.md`, the main screen's entry routines.
- `layouts\`: the record-layout pages, one per record (territory, player, battle unit and the others), each field with its offset, size and the routines that read and write it; made by `rewrite\tools\layouts.py` (DESIGN.md section 8). Start at `layouts\README.md`.
- `names.lock`: one line `0x<address> <Name>` per named routine. A name never changes once it is chosen, and the address stays the key.
- `DESIGN.md`: the design. Where this file and DESIGN.md differ, DESIGN.md wins.

## Status

| Status | Meaning | Needs a file |
| --- | --- | --- |
| `to do` | not yet written | no (a named one may have a file in progress) |
| `written` | pseudocode written and `--check` clean | yes |
| `drafted` | the generated draft is the final body: exact lines, not read line by line. Only for routines of systems 0, 13, 14 and 15 that are tied to no rule and draw no random number (DESIGN.md section 7.1). No routine has this status now: the last 299 were finished by hand on 2026-12-18 | yes |
| `library` | library code that the new version replaces with its own (DLL loaders, stubs) | no |
| `C runtime` | Borland C runtime, replaced by the new version's language | no |
| `not needed` | code the new version does not need (debug code nothing reaches, the GOG patch) | no |

## Writing a routine

1. Pick the routine. Build order 0 routines call nothing that is still to be written; writing in build order means every callee named in the Calls cell is already done, if all systems are written together: the numbers run through all of them (BUILD_ORDER.md). Routines that call each other in a circle share a number, and a routine called only through a pointer or a table does not count.
2. `--new 0x<address> <Name>` sets the name and writes the file. The file holds the fact table, the headings, and the routine's instructions as `asm ...` lines.
3. Fill the hand-written cells of its routines.tsv row: Arguments, Returns, Reads, Writes, Random and Data. Write `none` when a cell has nothing. Tests stays empty until `rewrite\tests` has vectors.
4. Write "What it does" in one or two plain sentences, and replace every `asm` line with pseudocode. Add "How it is used" only when it says something the Called by cell does not (DESIGN.md section 7.2).
5. Set Status to `written`, run `--scan` (it fills File and refreshes the fact table), then run `--check`. Write findings into the spec, UI doc and tracker first, as always.

Never edit the fact table in a routine file: edit routines.tsv and run `--scan`.

## Batches

From session 125 the routines are written in batches by helper sessions (DESIGN.md section 7.3). The session picks one build order level of one system, splits it into lots of at most 12 routines or about 2,000 bytes, runs `--draft ADDR... --to <lot folder>` for each, and gives every helper this brief with its lot:

> You write the pseudocode of the routines listed below, from DEADLOCK.exe v1.31. Read `rewrite\pseudocode\README.md` first (Names and wording, Conventions) and one finished routine file as a pattern.
> For each routine: read its instructions (`d.sh func 0x<address>`), its facts (`facts.py 0x<address>`), the pushes at its call sites, and the whole spec paragraph of each rule it is tied to. Then finish its draft body in `<lot folder>\bodies\0x<address>.md`: check every line against its instruction, put the jumps into `while` and `if` blocks, give the registers typed names, and remove every `draft` mark. Keep every address citation.
> Write `<lot folder>\cells.json`: per address the Name (full words, no shorthand), Arguments, Returns, Reads, Writes, Random, Data (`none` when there is none; a formula_tables.json object as `formula_tables.json#tables.<name>`), "What it does" (one or two sentences) and "How it is used" (only when it adds to the list of callers; else empty); optionally "Rules added", a rule id the generated Rules cell lacks (written after ` + `).
> Write `<lot folder>\findings.md`: what the code does that the spec does not say or says differently; where the disassembly looks wrong; and each routine you did not write because it is hard (long arithmetic, several random draws, overflow or rounding that matters). Leave a hard routine as it is.
> Write only inside `<lot folder>`. Do not write to the spec, the UI doc, the tracker or any other file. Do not guess: what you cannot settle from the code goes into `findings.md`.

Then `--apply <lot folder>` for each lot, `--scan`, `--check`, one routine of each lot read against its instructions, the findings checked in the code and written to the documents, and one report to Steve.

## Names and wording

- Names and descriptions are explicit: full words, no abbreviations or programmer shorthand (Steve, session 119). For example, `RandomBelowLimit`, not `RandBelow`; "32-bit number", not "dword".
- A name says what the routine is or does, thing first and action second where that reads naturally: `FirstGeneratorNext`, `FirstGeneratorSetSeed`.
- Every result range and limit is given in numbers: "0 to 32,767", "from 0 up to, but not including, the limit".
- A short form is added only where it helps the new version, and then as an extra column beside the explicit one, never in its place.

### Words used in the pseudocode

- **seed**: the number a random-number generator keeps and changes on every draw.
- **32-bit, 64-bit**: the size of a number in bits. A 32-bit number holds 0 to 4,294,967,295 unsigned, or -2,147,483,648 to 2,147,483,647 signed.
- **lower32(x), upper32(x)**: the lower and upper 32 bits of a 64-bit number.
- **wraps**: the result keeps only its lower 32 bits (or the width named), as the processor does.
- **signed, unsigned**: whether the top bit counts as a minus sign.
- **carry**: the 1 that passes from the lower half into the upper half when the lower half overflows.
- **frame**: the routine's set-up and return instructions (saving registers, the stack frame, `ret N`, which also removes N bytes of arguments from the stack).
- **cdecl, stdcall**: the caller removes the arguments (cdecl), or the routine does (stdcall, `ret N`).

## Conventions of the pseudocode

The pseudocode is one fenced block under `## Pseudocode`.

### Addresses

- Every line ends in `; 0x4125c1`, a range `; 0x4125c1-0x4125d0`, or a list of both `; 0x4125c1, 0x4125d8-0x4125e0`.
  - A cited address must be an instruction start of this routine.
  - A range covers every instruction of the routine from its first address through its last (both are instruction starts).
- Every instruction of the routine is covered by some line. Nothing is left untranslated.
- Lines that need no address: blank lines, `{`, `}`, `else`, `end...`, and comment lines starting with `#` or `//`.
- The routine's set-up and return instructions (frame pointer, saved registers, `ret N`) go on lines starting with `frame`. The value returned stands on a `return` line; a comment on the `frame` line only repeats it.

### Types and arithmetic

- The types are `u8 i8 u16 i16 u32 i32 ptr`. Every variable has a type at first use: `i32 n = i32[ebp + 8]`.
- Widths change only through `sx8 sx16 zx8 zx16 trunc8 trunc16`.
- Arithmetic is 32-bit and wraps around, unless a line says otherwise. A 16-bit or 8-bit operation is written with its truncation.
- Division:
  - `idiv` rounds toward zero, and its remainder takes the sign of the dividend; say which result is kept.
  - `sar` rounds toward minus infinity.
  - `imul` and `mul` name the half they keep.
- Comparisons say signed or unsigned when the code's jump makes it matter (`jl` signed, `jb` unsigned).
- Bytes read as signed or unsigned: every read keeps the extension of its instruction (`movsx` gives `sx8`, `movzx` gives `zx8`) and every comparison keeps the signed or unsigned of its jump, even where one line mixes them; never make the reads of a field agree. Both readings give the same number for 0 to 127, so a mix changes a result only when the byte can hold 128 to 255 (a negative number when read signed). The record-layout pages (`layouts\`) name the type a routine reads a field with when the routines differ. Two cases occur in the written routines:
  - A range test written unsigned on a signed byte, so that -1 (none) and every other negative value fall outside the range: the continent number, `sx8(i8[territory + 0x22]) < 0x20 (unsigned)` (0x420462) counts continents 0 to 31 only; the battle field cell tests (`scan_column < 18 (unsigned)` in 0x42e239, the row and column tests of 0x42dd0c) treat column or row -1 as off the field.
  - Battle field columns and rows (battle unit +0xc, +0xd and +0x19 to +0x1c; battle building +0x6, +0x7). Ground units and ships stay on the field, columns 0 to 26 and rows 0 to 17, because the cell tests above are unsigned. Attacking aircraft on a settlement field start as far east as column 31 (0x42b985), a warhead enters at column 32 (0x42d7ae) and is kept within rows 0 to 18, and 126 and 127 mark a unit destroyed after the battle or off the field (0x42e3da). Only aircraft go below 0: nothing keeps an aircraft on the field (spec .264187), so one that overshoots the west or north edge holds -1, -2 and so on (255, 254 read unsigned). This shows in two places: the aircraft's steering target test (0x42e049) and the power plant blast's upper bounds (0x42d137, spec .240272) are unsigned, so a negative position counts as far away. The moved test of 0x42e5ab (the old byte read unsigned, the new one signed) decides nothing for aircraft, which always move.

### Memory

- Memory is written as `u16[0x4bfdd0]` or `i8[terr + 0x27]`. The first use names it as in Reads or Writes: `u32[0x57e838] battle_paused`.
- Reads, Writes and Data must name every absolute data address the routine's instructions hold (check 6). Three forms are accepted:
  - the address itself;
  - a range `0xA-0xB` (A up to, but not including, B);
  - base plus offset `0xA+0xN`.
- Addresses inside the code section, import slots and pointers to strings need not be named.

### The stack

- The stack is memory at addresses, like any other memory. A local variable or buffer lives at its frame address (`[ebp - 0x40]`); `address of counts` is that address, and a read or write through it is written as memory: `u32[address of counts + territory * 16 + category * 4]` (0x41c995).
- A result returned through a pointer argument is a write to memory at the address the caller passed: `ptr kind_out = argument 3` then `u32[kind_out] = 0` (0x4140a9). The caller passes the address of one of its locals or buffers and reads that memory after the call.
- A buffer on the caller's stack that a callee fills is named in the caller at its first use, with its size and frame address: the 0x78-byte summary at `local_0x78` that 0x43f3b8 fills in 0x41f9a0, read back as `u16[ebp + resource * 4 - 0x2c]`; the 0x700 bytes of counts at `[ebp - 0x718]` in 0x41c995.
- An index past the end of a local array reads or writes the memory beyond it, which may be another local; the line or a comment says which: in 0x41afa1, `shares[4]` is the stack slot `[ebp - 0x30]`, which also holds `trade_bar`. A local that the code reads before it sets it keeps whatever its stack slot held, and a comment says so (`value` in 0x412f75).

### Calls

- A call is written by name and address, `CostOfType(player, type, 1, buf)  ; 0x4125d3`.
  - The line that cites a call site must show the callee's address or Name.
  - An import call shows the function's name, as in `MessageBoxA(...)`.
- A tail jump (`jmp` to another routine) is written as `return Callee(...)`, and must show the callee too.
- A call of a routine still to do ends with the mark `# to do` before its address; pseudocode.py --scan keeps the marks (DESIGN.md section 9), so never type or remove one by hand.

### Random draws

- A random draw is a call of the draw routine by its name, one per line, in code order: `FirstGeneratorNext()  ; 0x412345`.
- The draw routines (spec F30) are:
  - first generator (seed 0x4dd924): FirstGeneratorNext 0x440696;
  - second generator (the runtime library's 64-bit seed, lower 32 bits at 0x4b3e44, upper 32 bits at 0x4b3e48): SecondGeneratorNext 0x4636fc, SecondGeneratorNextShort 0x4636e0, RandomBelowLimit 0x440678 and RandomShort 0x44066c.
- The seeds are set by FirstGeneratorSetSeed 0x4406b8 and SecondGeneratorSetSeed 0x4636cc. These are not draws.
- The Random cell lists every call to a draw routine by its site:
  - `second generator x1 @0x440683`, or `first generator x2 @0x412345,0x41235a`, where the count equals the number of sites;
  - `first generator xN @0x412345 loop` for a draw in a loop;
  - `none` for no draw.
- A generator written inline (the battle LCG, F20) is not a call. Its seed belongs in Reads and Writes.

### Control flow

- Loops and branches are structured (`while`, `if`). A label is used only where the code jumps into or out of a loop, or where the structure would hide the order of the instructions.
- A loop tested at its end, whose first pass always runs, is written before its body like any loop, with the comment `# tested at the end of each pass; the first pass always runs`, and its line cites the test's instructions at the end of the loop: `while rank < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x413503-0x413507` (0x412f75). Its test may use a variable that the body sets first: `while placed != 0 and workers_left != 0` in 0x417800 (0x41796f-0x417977), where `placed` is set at the top of each pass.
- A loop tested before each pass says so (`# tested before each pass`, or `# tested before the first pass and at the end of each pass` when the code repeats the test at the end); where the code jumps into the loop at its test, the comment names the jump (`the jump at 0x41c9cd enters the loop at this test`, 0x41c995).

## The tool (`rewrite\tools\pseudocode.py`)

Run it from `rewrite\tools`:

```
python -I -X utf8 pseudocode.py --check --exe <DEADLOCK.exe> --inventory <inventory.tsv>
    --spec <spec.txt> --ui <ui.txt> --spec-index <spec_index.tsv> --tracker-rev <rev>
    --out ..\pseudocode\routines.tsv
```

- `--scan`: rewrites the generated columns from the exe and the tracker, and refreshes the fact tables of the routine files. With `--asm code.asm` it also compares the scan with objdump's listing.
- `--new ADDR NAME`: names a routine and writes its file.
- `--draft ADDR...`: replaces the `asm` scaffold of named `to do` routines with draft lines and fills their empty Arguments, Reads, Writes and Random cells with draft cells (DESIGN.md section 6). Every draft line starts with `draft` and every draft cell with `draft: `; `--check` refuses both in a `written` routine, so each is read against the instructions and its mark removed by hand. A body that holds any line that is not `asm`, `draft`, a `# table` comment or blank is left as it is.
  - Draft words: `argument N` is `[ebp + 8 + 4 x (N - 1)]`, `local_0xN` is `[ebp - 0xN]` (a width word before it when the instruction reads fewer than 4 bytes: `u8 argument 2`); `L_<address>:` labels every jump target; names known from written routines' Reads and Writes cells are added after `#`.
  - `--draft ADDR... --to DIR` writes the draft bodies to `DIR\bodies\` (for the helper to finish), an untouched copy to `DIR\drafts\`, and the draft cells, with each routine's generated facts and whether it may be drafted, to `DIR\draft_cells.json` instead; it needs no name and changes nothing else.
- `--apply DIR`: puts a finished lot into the index and the routine files (names, cells, prose, bodies, Status) from `DIR\cells.json` and `DIR\bodies\`. A name that is taken, or a second name for a routine, is refused.
- `--check`: checks everything against a fresh scan and writes nothing. It exits 1 on a difference.
  - A callee still `to do` is a warning.
  - A `drafted` routine keeps its `draft` marks; it is checked as DESIGN.md section 7.1 says.
  - With `--final`, every `to do` routine is a difference.

What `--check` tests:

1. The rows equal the tracker's Function rows.
2. The generated columns equal a fresh scan, and the tracker rows and rule ids exist.
3. A written routine has its file, its fact table equals its row, and its hand-written cells are filled. A drafted routine has its file, its name and "What it does", and may be drafted (system, rules, no draw).
4. Addresses are cited and every instruction is covered.
5. Every call is shown on its line.
6. Every data address is named.
7. Random matches the draw calls.
8. Data objects and test ids exist.
9. Names are valid and unique, and agree with names.lock.
10. It reports `to do` counts by system.

It also flags a routine file that matches no row.
