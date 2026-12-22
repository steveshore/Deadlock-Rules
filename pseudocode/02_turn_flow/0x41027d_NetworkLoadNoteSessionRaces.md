# 0x41027d NetworkLoadNoteSessionRaces
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41027d |
| Name | NetworkLoadNoteSessionRaces |
| Range | 0x41027d-0x4102b6 57 sha256:ebcf1d2e1960112ae59a6d159d368975923adc3c65f37e46b620121f78cb3626 |
| System | 2 |
| File | 02_turn_flow/0x41027d_NetworkLoadNoteSessionRaces.md |
| Status | written |
| Build order | 0 |
| Tracker | 421 |
| Rules | T8 |
| Arguments | cdecl, no arguments |
| Returns | none |
| Reads | 0x4ed50c:player records of 0x25e bytes, slots 0 to 6 (the address is used as a number): record + 1 (u8 player type, 0 none), + 2 (i8 race) |
| Writes | 0x4b4250-0x4b426c:i32 session races, one per slot 0 to 6 (the race picked in the lobby, -1 for an empty slot) |
| Random | none |
| Calls | none |
| Called by | 0x410565 NetworkLoadSavedGameAndClaimColony |
| Data | none |
| Tests |  |

## What it does

Before a network saved game is loaded, notes the race of each session slot 0 to 6 as the lobby set it: the slot's race (player + 2, sign-extended) when its player type (+ 1) is not 0, else -1.

## How it is used

Called first by the network load 0x410565, before the save is read (0x438579); 0x4102b6 then uses the list to put each saved colony into the slot that picked its race, and 0x410565 reads it again afterwards.

## Pseudocode

```
frame push ebx                                                  ; 0x41027d
ptr session_races = 0x4b4250     # 7 signed 32-bit numbers, one per slot ; 0x41027e
ptr players = 0x4ed50c     # player records of 0x25e bytes      ; 0x410283
i32 slot = 0                                                    ; 0x410288
while slot < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4102ae-0x4102b2
{
    if u8[players + slot * 0x25e + 1] != 0     # player type: a colony is in this slot ; 0x41028a-0x410295
    {
        i32[session_races + slot * 4] = sx8(i8[players + slot * 0x25e + 2])     # its race ; 0x410297-0x4102a5
    }
    else
    {
        i32[session_races + slot * 4] = -1     # empty slot   ; 0x4102a7
    }
    slot = slot + 1                                             ; 0x4102ae
}
frame pop ebx; ret                                              ; 0x4102b4-0x4102b5
```
