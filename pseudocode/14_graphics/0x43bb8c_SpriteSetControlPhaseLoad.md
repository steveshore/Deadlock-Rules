# 0x43bb8c SpriteSetControlPhaseLoad
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43bb8c |
| Name | SpriteSetControlPhaseLoad |
| Range | 0x43bb8c-0x43bc64 216 sha256:ccf77899e4cf76a7337a375c3273842cf38ef3819d10cdbe225daf320eaa35e3 |
| System | 14 |
| File | 14_graphics/0x43bb8c_SpriteSetControlPhaseLoad.md |
| Status | written |
| Build order | 5 |
| Tracker | 1279 |
| Rules | UI U10.1 |
| Arguments | cdecl; none |
| Returns | none (eax as the last call left it; no caller reads it) |
| Reads | 0x47fb48:i32 player count; 0x4ed50c+0x2:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4dcec8-0x4dd35c:u32 group wanted flags (293 values, one per sprite group 0 to 292; read back to build the list) |
| Writes | 0x4dcec8-0x4dd35c:u32 group wanted flags (all cleared, then 1 for each wanted group); 0x4dd35c-0x4dd7f0:u32 phase group list (cleared, then the wanted groups in rising order; passed to 0x44cf46) |
| Random | none |
| Calls | 0x45f34c; 0x44cf46 SpriteSetLoadFreeingOldSets; 0x430287 DebugLogMessageWrite |
| Called by | 0x4357dc CombatReportCommand; 0x43be42 ToolbarListAndSpriteSetLoadForView |
| Data | races.csv; sprite_groups.json#loading |
| Tests |  |

## What it does

Loads the Control Phase (world map) sprite set: it marks groups 104, 111, 118 and 125 plus the race of every player, and group 18, then lists the marked groups in rising order and loads them through SpriteSetLoadFreeingOldSets 0x44cf46. On failure it writes 'Could not load Control Phase sprites.' to DEBUG.TXT through 0x430287.

## How it is used

Called when the world map view opens (0x43be42 with view 1) and by the Combat Report 0x4357dc after the replayed battles, just before the Settlement Phase set 0x43ba6c.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi        ; 0x43bb8c-0x43bb91
ptr wanted = 0x4dcec8     # group wanted flags: u32[293], one per sprite group 0 to 292 ; 0x43bb92
ptr players = 0x4ed50c     # player records, 0x25e bytes each   ; 0x43bb97
i32 count = 0                                                    ; 0x43bb9c
call 0x45f34c(wanted, 0, 0x494)     # C runtime memset: every flag cleared ; 0x43bb9e-0x43bbab
call 0x45f34c(0x4dd35c, 0, 0x494)     # C runtime memset: the phase group list u32[293] cleared ; 0x43bbae-0x43bbbf
i32 player = 0                                                   ; 0x43bbc2
while player < i32[0x47fb48] player_count (signed)               ; 0x43bbc4, 0x43bc1f-0x43bc25
    i32 race = sx8(i8[players + player * 0x25e + 2])     # player record + 2 race ; 0x43bbc6-0x43bbcc
    u32[wanted + 0x1a0 + race * 4] = 1     # group 104 + race    ; 0x43bbd1
    race = sx8(i8[players + player * 0x25e + 2])                 ; 0x43bbdc-0x43bbe2
    u32[wanted + 0x1bc + race * 4] = 1     # group 111 + race    ; 0x43bbe7
    race = sx8(i8[players + player * 0x25e + 2])                 ; 0x43bbf2-0x43bbf8
    u32[wanted + 0x1d8 + race * 4] = 1     # group 118 + race    ; 0x43bbfd
    race = sx8(i8[players + player * 0x25e + 2])                 ; 0x43bc08-0x43bc0e
    u32[wanted + 0x1f4 + race * 4] = 1     # group 125 + race    ; 0x43bc13
    player = player + 1                                          ; 0x43bc1e
end
u32[wanted + 0x48] = 1     # group 18                            ; 0x43bc27
i32 group_number = 0                                             ; 0x43bc2e
while group_number < 0x125 (signed)     # tested at the end of each pass; the first pass always runs; groups 0 to 292 ; 0x43bc30
    if u32[wanted + group_number * 4] != 0                       ; 0x43bc30-0x43bc34
        u32[0x4dd35c + count * 4] = group_number     # phase group list, rising order ; 0x43bc36
        count = count + 1                                        ; 0x43bc3d
    end
    group_number = group_number + 1                              ; 0x43bc3e
end     # loop test                                              ; 0x43bc3f-0x43bc44
u32 loaded = SpriteSetLoadFreeingOldSets 0x44cf46(0x4dd35c, count)     # stdcall ; 0x43bc46-0x43bc4c
if loaded == 0                                                   ; 0x43bc51-0x43bc53
    DebugLogMessageWrite 0x430287(0x47f209 'Could not load Control Phase sprites.')     # a DEBUG.TXT line only ; 0x43bc55-0x43bc5a
end
frame pop edi; pop esi; pop ebx; pop ebp; ret     # eax as the last call left it; no caller reads it ; 0x43bc5f-0x43bc63
```
