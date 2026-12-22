# 0x4374c9 SaveFileGameHeaderBlockWrite
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4374c9 |
| Name | SaveFileGameHeaderBlockWrite |
| Range | 0x4374c9-0x4375a8 223 sha256:7429e91c67db558352d3613e80a234e23400030f6a07cf2f117c2e8b1989d766 |
| System | 16 |
| File | 16_files/0x4374c9_SaveFileGameHeaderBlockWrite.md |
| Status | written |
| Build order | 0 |
| Tracker | 1180 |
| Rules | Appendix Save file layout; F25.4 |
| Arguments | stdcall ret 4; file:u32@[ebp+8] (handle of the open save file, from the save 0x43846e) |
| Returns | i32@eax the result of WriteFile: not 0 when the write succeeded, 0 when it failed |
| Reads | 0x4ed500:u32 turn number; 0x4ed504:u32 game seed; 0x4ed508:u32 unused (0 in a new game); 0x47fb48:u32 player count; 0x47fb4c:u32 City Centers to win option; 0x47fb54:u32 Fast Production option; 0x47fb50:u32 Random Events option; 0x47fb58:u32 computer skill level; 0x571da4-0x571db4:u16 serial counters (8 values); 0x571da0:u32 world flags, bit 0 an ion storm is running; 0x4dd920:u32 local player; 0x571db4:u32 continent count; 0x5720d8:u32 message log count; 0x47fb78:u32 Auto End on; 0x47fb74:u32 Send Message recipients mask; 0x47fb7c:u32 Auto End seconds; 0x47fb80:u32 Last Player on; 0x47fb84:u32 Last Player seconds; 0x47fb88:u32 racial abilities option; 0x47fb5c:u32 computer flags; 0x57e874-0x57e882:u16 reached the City Center target last turn (7 values, one per player slot) |
| Writes | none (the header is built in the stack and written to the file) |
| Random | none |
| Calls | 0x45f2dc; 0x465851 |
| Called by | 0x43846e SavedGameFileWrite |
| Data | none |
| Tests |  |

## What it does

Writes the game header, block 2 of the save file (spec .506906): copies the turn number, game seed, setup options, serial counters, world flags, local player, continent and message log counts, timer settings, computer flags and the 7 reached-the-target 16-bit values into a 0x6a-byte stack buffer at the offsets of the Appendix map and writes it at once.

## How it is used

The second block the save 0x43846e writes, after the id block 0x4373dc; a result of 0 makes the save fail. Its reader is 0x4375a8, which does not read back the last field (+0x5c, F25.4).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x70; push ebx     # 0x70 bytes of locals ; 0x4374c9-0x4374cf
ptr header = address of local_0x70     # the 0x6a-byte game header is built in the stack at [ebp-0x70] ; 0x4374d0
u32[header + 0x00] = u32[0x4ed500]     # turn number ; 0x4374d3-0x4374d8
u32[header + 0x04] = u32[0x4ed504]     # game seed ; 0x4374da-0x4374df
u32[header + 0x08] = u32[0x4ed508]     # unused, 0 in a new game ; 0x4374e2-0x4374e7
u32[header + 0x0c] = u32[0x47fb48]     # player count ; 0x4374ea-0x4374ef
u32[header + 0x10] = u32[0x47fb4c]     # City Centers to win option ; 0x4374f2-0x4374f7
u32[header + 0x14] = u32[0x47fb54]     # Fast Production option ; 0x4374fa-0x4374ff
u32[header + 0x18] = u32[0x47fb50]     # Random Events option ; 0x437502-0x437507
u32[header + 0x1c] = u32[0x47fb58]     # computer skill level ; 0x43750a-0x43750f
call 0x45f2dc(header + 0x20, 0x571da4, 0x10)     # C runtime memcpy (cdecl): the 8 serial counter 16-bit values ; 0x437512-0x437522
u32[header + 0x30] = u32[0x571da0]     # world flags, bit 0 an ion storm is running ; 0x437525-0x43752a
u32[header + 0x34] = u32[0x4dd920]     # local player ; 0x43752d-0x437532
u32[header + 0x38] = u32[0x571db4]     # continent count ; 0x437535-0x43753a
u32[header + 0x3c] = u32[0x5720d8]     # message log count ; 0x43753d-0x437542
u32[header + 0x40] = u32[0x47fb78]     # Auto End on ; 0x437545-0x43754a
u32[header + 0x44] = u32[0x47fb74]     # Send Message recipients mask ; 0x43754d-0x437552
u32[header + 0x48] = u32[0x47fb7c]     # Auto End seconds ; 0x437555-0x43755a
u32[header + 0x4c] = u32[0x47fb80]     # Last Player on ; 0x43755d-0x437562
u32[header + 0x50] = u32[0x47fb84]     # Last Player seconds ; 0x437565-0x43756a
u32[header + 0x54] = u32[0x47fb88]     # racial abilities option ; 0x43756d-0x437572
u32[header + 0x58] = u32[0x47fb5c]     # computer flags ; 0x437575-0x43757a
call 0x45f2dc(header + 0x5c, 0x57e874, 0xe)     # C runtime memcpy (cdecl): the 7 reached-the-target-last-turn 16-bit values ; 0x43757d-0x43758d
i32 written = WriteFile 0x465851(file = argument 1, header, 0x6a, address of local_0x4 bytes_written, 0)     # nonzero on success; the count written is not checked ; 0x437590-0x43759c
return written                                                   ; 0x4375a5
frame pop ebx; mov esp, ebp; pop ebp; ret 4     # returns written in eax ; 0x4375a1-0x4375a5
```
