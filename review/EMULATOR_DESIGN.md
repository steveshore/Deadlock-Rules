# Emulator harness: design (review step 3; top-level reviewer, session 175)

Reviewer levels, used in all review notes: a top-level reviewer is the most capable model available, a mid-level reviewer is a strong general model, a light reviewer is a fast, low-cost model.

The review's emulator test (REVIEW_DESIGN.md, step 3) runs the game's own machine code for a routine in the Unicorn CPU emulator on many inputs and compares the outputs with the routine's formula function, written in Python from its pseudocode. The inputs and outputs become the rewrite's test vectors (Rewrite plan T2 and T3). Tools: rewrite\tools\emulator.py (the harness) and rewrite\tools\emulator_runnable.py (which high-risk routines can run on their own). Needs unicorn 2.1.4 and capstone; imports pseudocode.py.

Run (cd rewrite\tools, full Python path, -I -X utf8):
- `emulator.py run ..\tests\<system folder>\0xADDR_Name.py [--runs N] [--seed S] [--no-write]`: runs the formula file's cases on both sides, stops at the first difference (prints the inputs, the exe's outputs and each difference), else writes the vector file beside it.
- `emulator.py replay ..\tests\<system folder>\0xADDR_Name.json`: runs a vector file's inputs in the emulator again and compares with its expected outputs.
- `emulator_runnable.py [risk.tsv]`: writes rewrite\review\runnable.tsv for the high class of risk.tsv.
- The exe: the environment variable DEADLOCK_EXE, else the work folder copy. Each run takes about half a second.

## 1. Loading
- The whole image is mapped at 0x400000 from the file through pseudocode.PE: the header, CODE, DATA with its initial values (the rest zero), and the other sections.
- Stack: 1 MB at 0x0FE00000, filled with 0xCD. Heap: 4 MB at 0x20000000; the lower half holds the case's records, the upper half the blocks the fake allocators give.
- Before each run only the pages written since the last run are restored.
- Every import slot points at its own unmapped trap address. A call there stops the emulator, and the harness looks the import up in FAKE_IMPORTS.
  - Faked now: lstrlenA, lstrcpyA, lstrcatA, lstrcmpA, wsprintfA (%d %u %x %X %c %s with flags and width), GlobalAlloc, GlobalFree, VirtualAlloc, VirtualFree.
  - Any other import ends the run with the outcome "not runnable on its own: it reaches the Windows function X (call site)".
- Calls into other game routines run the real code. A formula file may name `STUBS = {address: answer}`. The routine's start is then patched to jump to a trap, the call and its arguments are logged, and the stub gives the answer and removes its arguments as its Arguments cell says.
- The fs segment is not set up. Only the C runtime's start-up and exception code uses it (44 instructions, none in game routines).

## 2. Calling
- The Arguments cell is parsed for `stdcall ret N` or cdecl and for `name:type@[ebp+N]`. Register arguments (`@eax`) are parsed as well, but no row has one, so that path is not tested.
- The stack frame is the return address (an unmapped sentinel) followed by the arguments. The registers start with fixed junk values.
- The case sets both seeds, `globals` as [address, type, value], and `records`. Records are named blocks in the heap with [offset, type, value] or [offset, type, [values], stride] fields. A pointer argument is `{"record": name}`.
- `"repeat": n` calls the routine n times on the memory it left, which gives draw streams (T2).
- Collected per run:
  - eax, masked by the Returns cell's type;
  - every byte written outside the stack, not only the places in the Writes cell;
  - both seeds after the run;
  - the draws, as [generator, call site in the routine under test], kept by a shadow call stack;
  - the stubbed calls.
- Notes at no extra cost: a read of a stack byte the routine never wrote, bytes removed that differ from `ret N`, and ebx, esi, edi or ebp not kept.
- Outcomes: returned, fault (unmapped memory, division), not runnable, limit (2,000,000 blocks).

## 3. The comparison
- There is one formula file per routine, beside its vectors: `rewrite\tests\<system folder>\0xADDR_Name.py`. It holds `ADDRESS`, an optional `STUBS`, `KEEP`, `IGNORE_WRITES`, `formula(m, *arguments)` and `cases(random, runs)`.
- `m` is a model memory at the machine's addresses: the exe image, then the case's values, then the formula's writes.
  - It reads and writes with `m.u8`, `i8`, `u16`, `i16`, `u32` and `i32` (address), and with `m.set_u8`, `set_u16` and `set_u32`.
  - It calls with `m.call(address, *arguments, site=0x...)`. That runs the callee's formula file or its stub and logs draws. So a formula follows its pseudocode line by line, with the same instruction addresses in comments.
- Helpers are injected: `u32`, `i32`, `sx8`, `sx16`, `quotient` and `remainder` (as idiv), and `ANY` for a stack pointer in a call log.
- Compared:
  - the outcome;
  - the return value;
  - the final bytes of every place either side wrote;
  - the draw list;
  - the stubbed calls.
- Edge cases carry a `note`. Random cases come from `random.Random(175)`. The first difference stops the run.

## 4. Vector format
- The vector file is `rewrite\tests\<system folder>\0xADDR_Name.json`. The system folder comes from the routine's System cell, as in rewrite\pseudocode.
- Its head keys are `harness_version`, `exe_sha256`, `address`, `name`, `system`, `routine_sha256`, `arguments_cell`, `returns_cell`, `formula_file`, `stubbed_routines`, `runs_compared`, `case_seed`, `result`, `notes` and `memory_rule`. The `routine_sha256` is checked against the Range cell and the exe before running.
- Then come the `vectors`, two lines each:
  - `inputs`: the case, with the seeds always explicit;
  - `expected`: `outcome`, `returns`, `writes` as [place, hex bytes] with `record+0xNN` places, `first_seed_after`, `second_seed_after`, `draws` and `calls`.
- Kept: the noted edge cases first (at most half of `KEEP`, default 40), then evenly spaced random ones. Files are 7 to 32 KB.
- Open: vector ids. DESIGN.md of the pseudocode names Tests ids `T3-0xADDR-NN`. pseudocode.py --check calls every empty Tests cell a difference as soon as one id exists under rewrite\tests, so the files carry no ids yet, and the Tests cells stay empty (queued for Steve, session 175).

## 5. Can a routine run on its own
emulator_runnable.py decides this statically, from the Calls column; the run has the last word.
- A routine reaches Windows when it is the stub of an import with no fake, or when it calls a routine that does.
- **Whole:** nothing it reaches does.
- **With stubs:** its own instructions call no such import stub. The real code runs down to boundary routines, which are stubbed. A boundary routine reaches Windows and is either outside rule systems 1 to 12 or is a rules routine with its own Windows call (marked).
- **Not runnable:** its own instructions call an import with no fake.
- A call through a pointer is marked, because the static list may be short.

The 70 high routines of session 175 split as 21 whole, 45 with stubs and 4 not runnable (rewrite\review\runnable.tsv).
- Not runnable:
  - 0x42aff0 calls LoadStringA;
  - 0x436b07 calls DialogBoxParamA;
  - 0x43817a calls ReadFile;
  - 0x439737 calls CreateDialogParamA, DestroyWindow, SetDlgItemInt and SetDlgItemTextA.
- The usual stubs are:
  - EventMessagePost 0x437021;
  - DebugLogMessageWrite 0x430287;
  - UnitListValidateAll 0x422029;
  - SendCommand 0x446945 and the other send routines;
  - MessageBoxShow 0x45a5fc;
  - MemoryAllocationTableAllocate 0x41f1a0.
- The four computer-player turn routines (0x411652 to 0x411f14) each run 265 to 293 routines. The battle and setup ones (0x42c88a, 0x42fbd6, 0x441680) run 60 to 117. They are runnable by the rule, but each needs a whole game state as its input.

## Proofs (session 175)
All agree with the pseudocode and replay with 0 differences:

| Routine | Runs | Notes |
| --- | --- | --- |
| 0x440696 FirstGeneratorNext | 439 | 7 streams of 20 draws, 32 one-bit seeds |
| 0x4636fc SecondGeneratorNext | 809 | with the carry cases |
| 0x440678 RandomBelowLimit | 411 | limit 0 and negative limits |
| 0x443e91 ShippingPricePerUnit | 420 | |
| 0x4239d9 UnitRankFromExperience | 413 | |
| 0x451067 UnitExperienceGain | 457 | EventMessagePost stubbed; the message calls compared |
| 0x43c4a4 ResourceBonusSquareAdd | 417 | the draw site 0x43c4b7 |

Nine deliberate errors put into the formulas were each caught within 49 runs: a wrong shift, a dropped carry, Python % in place of idiv, a wrong clamp, a wrong wrap, a wrong draw site, a missing mask, a wrong message number and a wrong limit.

In 0x443e91, a tier of 4 gives the note "reads a stack byte it never wrote: instruction 0x443f13", as the pseudocode's remark on tiers above 3 says.

## Round 1 (session 175, four mid-level reviewer lots, brief s175\BRIEF_vectors.md)
- The 19 high routines that run whole all agree with their pseudocode, and so do 19 callees run as their own formula files (vector files beside each). There were no pseudocode differences.
- Fixed in emulator.py: a write to unmapped memory used to crash the collection of written bytes. Now such a byte is left out, and the outcome is the fault.
- Formula files of C runtime routines with no Name cell are named here and have no vector file. They cannot be called on their own, because their Arguments cell is empty:
  - 0x461e8c_CRuntimeFormatIntoText (sprintf: %s, %d, %% only);
  - 0x45f4c4_CRuntimeCopyTextUpToLength (strncpy);
  - 0x45f34c_CRuntimeMemoryFill (memset).
- Stubs build their answer from their arguments, because a stub does not see the case. Examples:
  - 0x412f75 ComputerPlayerBuildingSiteScore: the answer comes from the territory address through a table.
  - 0x41a076: the answer comes from the destination.
  - 0x423b25 AttackOfMapUnit: the answer is (address >> 5) % 37 + 1.
- Case `globals` take only [address, type, value]. A table is set as single entries.
- Vector files grow past 32 KB when the cases set whole world rows or records: 0x43c563 222 KB, 0x438ca2 192 KB, 0x43eba3 106 KB, and several of 37 to 73 KB.
- Limits seen on the way:
  - 0x41e9c2 has room for 112 candidates and no bound, so a 113th would overwrite the count at [ebp - 0xc]. This is now written in its frame line.
  - 0x42aa11 has no end when every play count of the range is above 10,000.
  - A player count of 0 in 0x4140a9 faults on both sides.

## Round 2 (session 175, four mid-level reviewer lots, brief s175\BRIEF_vectors2.md)
- All 19 routines of the lots agree with their pseudocode: random events, riots, artifacts, spies, computer-player diplomacy, world growth, interface. So do 15 callees run as their own formula files. There were no pseudocode differences.
- Fixed in emulator.py: the shadow call stack dropped a returned frame only at the next routine start, and only when that start's stack pointer was not lower. A callee's draws after an earlier call with fewer arguments were then credited to the earlier call site. Three lots found this on their own.
  - Now, at every block, a frame whose entry stack pointer is below the current one is dropped.
  - The six routines it had stopped (0x4153dd, 0x415775, 0x438ed2, 0x448774, 0x448560, 0x4481bb) then agree.
  - All 83 vector files replay with 0 differences under the fix.
- The allocator stub 0x41f1a0 is a function answer: the block 0x20200000 for up to 64 bytes, else 0 (lot G, 0x42b204).
- A finding on the way (lot E), checked in the code and written in the spec (Appendix .540015 and F15.5):
  - Event slots 25 to 49 are the bytes of the Skirineen deal log 0x574c5c.
  - The event step runs slots 0 to 24 only.
- Vector files reach 677 KB (0x438ed2) when the cases set whole worlds.

## Round 3 (session 175, four mid-level reviewer lots, brief s175\BRIEF_vectors3.md; resumed once after a usage limit)
- All 9 routines of the lots agree with their pseudocode, including 0x42a312 TerritoryProductionBarsApply (625 runs, with the forecast argument 0 and the 16-bit wraps). So do about 40 callees. The lots were riots and defections, the game reset, unit missions, sprite scripts, building sends, task-force splits, unit moves and production bars.
- One pseudocode difference (lot L), fixed in the code's favor: 0x429ad6 BuildingBarKindsSet reads the five technology known-by fields sign-extended (movsx at 0x429b8d, 0x429b9c, 0x429bab, 0x429bba, 0x429bc9). The pseudocode read them as unsigned 16-bit values.
  - Bit 15 therefore also answers for owner bits 16 to 31, which has no effect for players 0 to 6.
  - The pseudocode lines and the Reads cell now say so, and the vectors are written.
- Network library calls through pointers (0x44195c): each case points them at game routines that are never reached, with the same argument count, and stubs those routines, so both sides log the calls.
- Routines whose only input is the memory they clear get few runs and small KEEP values. Their vector files are still large: 0x44195c is 5.0 MB, 0x4289b2 1.1 MB. rewrite\tests is 16 MB after round 3.

## Round 4 (session 175, four mid-level reviewer lots, brief s175\BRIEF_vectors4.md)
- All 11 routines of the lots agree with their pseudocode. So do about 90 callees, each with its own vector file. The lots covered task-force actions, the colony summary, mission results (every mission kind) and battles.
- The battle ticks (0x42fa99, 0x42f9eb) and everything they reach run as real code on both sides. So each battle's seed steps, unit fates, field and messages are compared.
- Stubs answer from their arguments, as before. The same stub answers are used across files:
  - 0x41e1c4 and 0x412293 (unit moves);
  - 0x423b25 (attack);
  - 0x4239ff and 0x423a76 (strength).
- Results written into a caller's stack: a calling formula may pass a Python list in that place to stand for the stack slot (0x41d281, 0x41d20c, 0x4506ff). Scratch places for stack locals need `IGNORE_WRITES` in every caller.
- Two lots wrote the same callee file (0x41e24f). The second lot then kept its answer equal to the first, and the vectors replay with 0 differences. Lots should glob for an existing file right before writing a callee.
- Found on the way:
  - The 0x41eaf4 search repeats until the block limit when its four conditions hold (NEXT_SESSION.md Next (8d)).
  - 0x43f2bc WholeSquareRoot does not end for values of 46340 × 46340 or more.
- A deliberate floor-division error in 0x42c88a's formula was not caught: it only matters for a negative labor product, which the price table never gives.
- rewrite\tests: 236 vector files, 21 MB.

## Round 5 (session 176, three mid-level reviewer lots, brief s176\BRIEF_vectors5.md)
- The last five high routines with vectors to make all agree with their pseudocode: the four computer-player turns 0x411652 SenatorBobTurn (422 runs), 0x411957 WilliamTheCoolTurn (419), 0x411d33 SpyderTheSpoilerTurn (449), 0x411f14 TechademusTurn (460), and 0x441680 NewGamePlayersAndWorldSetup (448). So do 15 callees with their own vector files. There were no pseudocode differences.
- What these tests prove is the routine's own code: its tests of the turn, treasury, enemy and war state, its draws, its writes and the order and arguments of its calls. The large callees (the opening and build-up scripts, the ministers' phase 0x412eef, the black market 0x415cb8, the budget 0x412aa2, the world build 0x439737, the dialogs, the network wait 0x4424e5, the route search 0x422f48, the home settlement 0x4414c8) are stubbed on both sides, and their logged calls and arguments are compared.
- Branches the cases cannot reach in 0x441680: a quit set during the run (a stub cannot write memory) and the network side (inside the stubbed 0x4424e5 and 0x45cd1c; the routine has no network test of its own).
- Deliberate errors put into the formulas were caught within 97 runs, but one: dropping the "no override, put the saved research list back" step of 0x411652 and 0x411957 (0x4116e0-0x4116ea, 0x4119ba-0x4119c4) cannot be seen, since only stubbed callees read the list and the routine restores it at the end.
- Two lots wrote 0x412ea9 and 0x41452b at about the same time; the file on disk agrees and replays, and both turn tests that use it replay with 0 differences.
- rewrite\tests: 256 vector files, all replaying with 0 differences. The 66 runnable high routines now all have vectors; the four not runnable (0x42aff0, 0x436b07, 0x43817a, 0x439737) are checked by the blind readings.

## Round 6 (session 180, seven mid-level reviewer lots, brief s180\BRIEF_vectors.md)
- The cold readers' requests (rewrite\review\cold: system 9 C2, system 12 C3, system 14 C2): all 39 routines agree with their pseudocode, and so do 36 callees run as their own formula files. Battle set-up 0x42b985, 0x42bb67, 0x42bcbc, 0x42c62a, 0x42c024, 0x42c2bd; battle runners 0x42ee56, 0x42ef7e, 0x42f142, 0x42f24a, 0x42f3cd, 0x42f5ee; computer players 0x412aa2, 0x412795, 0x416fcd, 0x416c7c, 0x417800, 0x41483c, 0x4163b4, 0x411ab0, 0x411b81; world picture 0x43e0b1, 0x43e296, 0x43e5b1, 0x43e9e9, 0x43ea14, 0x43ed8d, 0x43f039; drawing 0x454d8d, 0x432064, 0x432622, 0x432438, 0x4327ad; settlement ground 0x448f8b, 0x44916e, 0x449506, 0x4496e9, 0x4497d7, 0x449bd3 (165 to 540 runs each).
- Whole battles: 0x42f5ee runs from the territory's unit lists through the set-up and the ticks to the results with no set-up routine stubbed (only messages, sound, sprites, view, route search, room test and validation). Aircraft battles take about 40,000 blocks; ground and sea battles 375,000 to 860,000 and pass the 2,000,000-block limit when the enemy is aircraft they cannot reach, or in two-ship and Militia duels, so the random cases are mostly aircraft and warheads. 0x42f3cd runs with --runs 148. A Militia keeps the stack address of its template in the battle unit, so the formulas set 0x42c62a's template address to the exe's at their call depth.
- Three findings, checked in the code (s180\checkB\checked.md): the border-battle scan of 0x42f5ee also never ends when a covert unit names the attacking side (spec .620249); 0x42f24a's remark at 0x42f331 was wrong for an invading colony numbered at or above the player count (only a damaged save); 0x42ee56 reads the record pointer again for each field, which matters only at a record count of 32 (never reached). The pseudocode was corrected.
- Imports with no fake: SetDlgItemInt is handled by pointing its import slot 0x580244 at a stubbed routine that takes 4 arguments with ret 0x10; the stub's logged calls are compared.
- Buffers: drawing cases use a 16 x 48 surface and small clip boxes; the world picture runs on 1 x 1 to 3 x 1 worlds and pictures up to 300 pixels; the settlement ground on pictures 3 x 3 to 60 x 70 with 4 spare rows compared. One world picture vector file is 1.07 MB, mostly draw lists.
- rewrite\tests: 331 vector files (75 routines added in this round).

## Replay without the exe (session 180; Steve's decision of 2026-12-17)
- rewrite\data\data_section.json holds the DATA section's initial bytes 0x470000-0x4b4400 (file offset 0x56400; the rest of the section up to 0x580000 is 0), made and checked by rewrite\tools\data_section.py.
- emulator.py --exe PATH names the exe. Without it, `run` stops with a message, and `replay` runs each vector through the formula file beside it on the data file: the formula side needs no code bytes, so the recorded exe outputs of each vector are compared with the formula's. The machine's stack bytes are not compared in that mode (a vector holds none).
- Proof (session 180): all 256 vector files of that time (7,484 vectors) replayed with 0 differences with the exe hidden; with an all-zero data file 50 of 78 files differ, and a vector altered by hand was caught.

## Not built yet
- A stub that must answer with memory, such as the allocator 0x41f1a0, needs a function that hands out the same fake-heap block on both sides. The STUBS form allows a function, but this one is not written.
- The faked imports wsprintfA and lstr* are implemented, but no proof routine ran them.
- The clock imports (timeGetTime, GetLocalTime) stop the run. A clock given by the case would be the extension.
