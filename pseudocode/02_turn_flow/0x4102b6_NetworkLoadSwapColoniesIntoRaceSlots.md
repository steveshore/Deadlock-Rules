# 0x4102b6 NetworkLoadSwapColoniesIntoRaceSlots
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4102b6 |
| Name | NetworkLoadSwapColoniesIntoRaceSlots |
| Range | 0x4102b6-0x4103a4 238 sha256:9687b9407b4631b7b5ca48c44c7352dc9765f4e2545254289f90106139d1e72c |
| System | 2 |
| File | 02_turn_flow/0x4102b6_NetworkLoadSwapColoniesIntoRaceSlots.md |
| Status | written |
| Build order | 0 |
| Tracker | 422 |
| Rules | T8 |
| Arguments | cdecl, no arguments |
| Returns | none |
| Reads | 0x4b4250-0x4b426c:i32 session races, one per slot 0 to 6 (-1 empty); 0x4ed50c:player records of 0x25e bytes, slots 0 to 6 (the address is used as a number): record + 1 (u8 player type, 0 none), + 2 (i8 race) |
| Writes | 0x4b426c-0x4b4288:i32 saved races, one per slot 0 to 6 as loaded (-1 for an empty slot); 0x4ed50c player records (whole 0x25e-byte records swapped); [ebp-0x260] (0x25e-byte swap buffer) |
| Random | none |
| Calls | 0x45f2dc |
| Called by | 0x410565 NetworkLoadSavedGameAndClaimColony |
| Data | none |
| Tests |  |

## What it does

After a network saved game is loaded, notes each loaded slot's race (or -1 when empty) in the saved races list, then for each session slot 0 to 6 with a race whose record now holds another race, swaps whole player records with the first slot (0 to 6) whose record has that race, so each saved colony moves to the slot that picked its race in the lobby. Neither race test looks at the player type, and the records keep their old player numbers; the renumbering is done after it (0x4103a4).

## How it is used

Called by the network load 0x410565 right after the save is read (0x438579); the saved races list 0x4b426c is read by the owner renumbering 0x4103a4. A session race found in no record leaves the slot as it is.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x260; push ebx; push esi; push edi     ; 0x4102b6-0x4102c1
ptr players = 0x4ed50c     # player records of 0x25e bytes (the loaded save's) ; 0x4102c2
ptr saved_races = 0x4b426c     # 7 signed 32-bit numbers, one per slot ; 0x4102c7
i32 slot = 0                                                    ; 0x4102cc
while slot < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4102f2-0x4102f6
{
    if u8[players + slot * 0x25e + 1] != 0     # player type: a saved colony is in this slot ; 0x4102ce-0x4102d9
    {
        i32[saved_races + slot * 4] = sx8(i8[players + slot * 0x25e + 2])     # its race ; 0x4102db-0x4102e9
    }
    else
    {
        i32[saved_races + slot * 4] = -1     # empty slot     ; 0x4102eb
    }
    slot = slot + 1                                             ; 0x4102f2
}
i32 target = 0     # the session slot to fill                  ; 0x4102f8
while target < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x410393-0x410397
{
    i32 wanted_race = i32[0x4b4250 + target * 4]     # session race of this slot, -1 empty ; 0x4102fa
    if wanted_race != -1 and sx8(i8[players + target * 0x25e + 2]) != wanted_race     # the record now in the slot (type not tested) has another race ; 0x4102fa-0x41031a
    {
        i32 source = 0                                          ; 0x41031c
        while source < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41038d-0x410391
        {
            if sx8(i8[players + source * 0x25e + 2]) == wanted_race     # first record with that race, type not tested ; 0x41031e-0x410330
            {
                # swap_buffer: 0x25e bytes in the local [ebp-0x260]
                call 0x45f2dc(address of swap_buffer, players + target * 0x25e, 0x25e)     # C runtime copy ; 0x410332-0x41034c
                call 0x45f2dc(players + target * 0x25e, players + source * 0x25e, 0x25e)     # C runtime copy ; 0x41034f-0x41036b
                call 0x45f2dc(players + source * 0x25e, address of swap_buffer, 0x25e)     # C runtime copy ; 0x41036e-0x410388
                break                                           ; 0x41038b
            }
            source = source + 1                                 ; 0x41038d
        }
    }
    target = target + 1                                         ; 0x410393
}
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret    ; 0x41039d-0x4103a3
```
