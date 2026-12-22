# 0x4375a8 SaveFileGameHeaderBlockRead
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4375a8 |
| Name | SaveFileGameHeaderBlockRead |
| Range | 0x4375a8-0x43768a 226 sha256:70435049b8f95a93951f0517bf78b24b90ed1a1f5caabcd0adc25c2dad7bafba |
| System | 16 |
| File | 16_files/0x4375a8_SaveFileGameHeaderBlockRead.md |
| Status | written |
| Build order | 0 |
| Tracker | 1181 |
| Rules | Appendix Save file layout; F25.4 |
| Arguments | stdcall ret 8; file:u32@[ebp+8] (handle of the open save file); restore_local_player:u32@[ebp+0xc] (1 from Load Game 0x438833, 0 from the network rejoin load 0x410578, passed on by the load 0x438579) |
| Returns | i32@eax 1 when the header was read and copied back; 0 when ReadFile failed (nothing is changed then) |
| Reads | none (the 0x6a bytes come from the file) |
| Writes | 0x4ed500:u32 turn number; 0x4ed504:u32 game seed; 0x4ed508:u32 unused (0 in a new game); 0x47fb48:u32 player count; 0x47fb4c:u32 City Centers to win option; 0x47fb54:u32 Fast Production option; 0x47fb50:u32 Random Events option; 0x47fb58:u32 computer skill level; 0x571da4-0x571db4:u16 serial counters (8 values); 0x571da0:u32 world flags, bit 0 an ion storm is running; 0x4dd920:u32 local player (only when argument 2 is not 0); 0x571db4:u32 continent count; 0x5720d8:u32 message log count; 0x47fb78:u32 Auto End on; 0x47fb74:u32 Send Message recipients mask; 0x47fb7c:u32 Auto End seconds; 0x47fb80:u32 Last Player on; 0x47fb84:u32 Last Player seconds; 0x47fb88:u32 racial abilities option; 0x47fb5c:u32 computer flags |
| Random | none |
| Calls | 0x465827; 0x45f2dc |
| Called by | 0x438579 SavedGameFileRead |
| Data | none |
| Tests |  |

## What it does

Reads the 0x6a-byte game header, block 2 of the save file (spec .506906), into the stack and copies each field back to its place in memory; the local player (+0x34) only when argument 2 is not 0, and the 7 reached-the-target 16-bit values (+0x5c) never (F25.4).

## How it is used

The first block reader the load 0x438579 calls after it opened the file and checked the id block with 0x43746c (call at 0x438640, after 0x44195c, 0x4371aa and 0x44265d); a result of 0 makes the load fail.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x70; push ebx     # 0x70 bytes of locals ; 0x4375a8-0x4375ae
ptr header = address of local_0x70     # the 0x6a-byte game header is read into the stack at [ebp-0x70] ; 0x4375af
i32 read_ok = ReadFile 0x465827(file = argument 1, header, 0x6a, address of local_0x4 bytes_read, 0)     # the count read is not checked ; 0x4375b2-0x4375be
if read_ok == 0 ; 0x4375c3-0x4375c5
    return 0     # jumps to the frame exit ; 0x4375c7-0x4375c9
end
u32[0x4ed500] = u32[header + 0x00]     # turn number ; 0x4375ce-0x4375d0
u32[0x4ed504] = u32[header + 0x04]     # game seed ; 0x4375d5-0x4375d8
u32[0x4ed508] = u32[header + 0x08]     # unused ; 0x4375dd-0x4375e0
u32[0x47fb48] = u32[header + 0x0c]     # player count ; 0x4375e5-0x4375e8
u32[0x47fb4c] = u32[header + 0x10]     # City Centers to win option ; 0x4375ed-0x4375f0
u32[0x47fb54] = u32[header + 0x14]     # Fast Production option ; 0x4375f5-0x4375f8
u32[0x47fb50] = u32[header + 0x18]     # Random Events option ; 0x4375fd-0x437600
u32[0x47fb58] = u32[header + 0x1c]     # computer skill level ; 0x437605-0x437608
call 0x45f2dc(0x571da4, header + 0x20, 0x10)     # C runtime memcpy (cdecl): the 8 serial counter 16-bit values ; 0x43760d-0x43761d
u32[0x571da0] = u32[header + 0x30]     # world flags, bit 0 an ion storm is running ; 0x437620-0x437623
if argument 2 != 0     # Load Game passes 1, the network rejoin load passes 0 ; 0x437628-0x43762c
    u32[0x4dd920] = u32[header + 0x34]     # local player ; 0x43762e-0x437631
end
u32[0x571db4] = u32[header + 0x38]     # continent count ; 0x437636-0x437639
u32[0x5720d8] = u32[header + 0x3c]     # message log count ; 0x43763e-0x437641
u32[0x47fb78] = u32[header + 0x40]     # Auto End on ; 0x437646-0x437649
u32[0x47fb74] = u32[header + 0x44]     # Send Message recipients mask ; 0x43764e-0x437651
u32[0x47fb7c] = u32[header + 0x48]     # Auto End seconds ; 0x437656-0x437659
u32[0x47fb80] = u32[header + 0x4c]     # Last Player on ; 0x43765e-0x437661
u32[0x47fb84] = u32[header + 0x50]     # Last Player seconds ; 0x437666-0x437669
u32[0x47fb88] = u32[header + 0x54]     # racial abilities option ; 0x43766e-0x437671
u32[0x47fb5c] = u32[header + 0x58]     # computer flags; header + 0x5c (the 7 reached-the-target 16-bit values) is not read back ; 0x437676-0x437679
return 1 ; 0x43767e
frame pop ebx; mov esp, ebp; pop ebp; ret 8 ; 0x437683-0x437687
```
