# 0x4103a4 NetworkLoadRenumberOwners
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4103a4 |
| Name | NetworkLoadRenumberOwners |
| Range | 0x4103a4-0x410510 364 sha256:4bc9b6af244aa4a9e42ec4d941bf307b2026870c40e837a1b3013909ef2e0fa1 |
| System | 2 |
| File | 02_turn_flow/0x4103a4_NetworkLoadRenumberOwners.md |
| Status | written |
| Build order | 0 |
| Tracker | 423 |
| Rules | T8 + F25.4 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x4b426c-0x4b4288:i32 race of each saved slot 0 to 6 before the colonies were swapped (-1 empty slot), written by 0x4102b6; 0x4ed50c player records (0x25e bytes, players 0 to 6): player + 1 (i8 player type), + 2 (i8 race); 0x47fb68:i16 territory count; 0x4f241e territory records, 0x6ce bytes each, from record 1 at 0x4f2aec through the record numbered by the territory count: territory + 0x7e (u8 world cell count, 0 no territory), + 0x20 (i8 owner, -1 none); 0x56545e-0x571d9e unit records, 560 of 0x5c bytes: + 0x6 (u8 unit type, 0 record free), + 0x8 (i8 owner); 0x498be4-0x499184 technology table (40-byte records 0 to 35): + 0 (i16 known-by-player bits), + 2 (i16 visible-to-player bits), + 6 to + 0x13 (i16 progress values of players 0 to 6); 0x571d9e end of the unit records (a loop limit only, not read); 0x499184 end of the technology table (a loop limit only, not read) |
| Writes | territory + 0x20 (u8 owner, renumbered); unit + 0x8 (u8 owner, renumbered); 0x498be4-0x499184 technology table: + 0 (u16 known-by-player bits, renumbered), + 2 (u16 visible-to-player bits, renumbered), + 6 to + 0x13 (u16 progress values moved to the new slots), + 4 (u16, the research dialog's list index, overwritten with the progress 16-bit value of a saved slot that holds no colony); 0x57e874-0x57e882:u16 reached the target last turn mark per colony slot (7, set to 0); 0x57e882-0x57e890:u16 has won mark per colony slot (7, set to 0) |
| Random | none |
| Calls | 0x45f34c; 0x45f2dc |
| Called by | 0x410565 NetworkLoadSavedGameAndClaimColony |
| Data | none |
| Tests |  |

## What it does

After a network saved game is loaded and its colonies swapped into the slots that picked their race, builds a map from each saved slot to the new slot holding the same race (-1 for a saved slot with no colony) and renumbers by it every territory owner (owner -1 kept), every unit owner, and each technology's known-by and visible-to bits and per-player progress 16-bit values. Then clears the reached-the-target-last-turn marks and the has-won marks of all 7 slots.

## How it is used

Called by the network load 0x410565 after the local player claimed its colony (0x410a84) and before the turn-flow restart; the saved races 0x4b426c come from 0x4102b6.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x2c; push ebx; push esi; push edi ; 0x4103a4-0x4103ac
ptr saved_races = 0x4b426c     # race of each saved slot 0 to 6 before the swap (i32, -1 for an empty slot), from 0x4102b6 ; 0x4103ad
ptr players = 0x4ed50c     # player records, 0x25e bytes each   ; 0x4103b2
i32 slot_map[7] = local_0x1c     # new slot of each saved slot (its address is taken) ; 0x4103be
call 0x45f34c(address of slot_map, 0xff, 0x1c)     # C runtime memset: every entry -1 ; 0x4103b7-0x4103b9, 0x4103c1-0x4103c7
i32 new_slot = 0                                                 ; 0x4103ca
while new_slot < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4103f8-0x4103fb
    if u8[players + new_slot * 0x25e + 1] != 0     # player type: a colony is here (-1 unclaimed or 1) ; 0x4103cc-0x4103d7
        i32 race = sx8(i8[players + new_slot * 0x25e + 2])     # race ; 0x4103d9-0x4103df
        i32 saved_slot = 0                                       ; 0x4103e4
        while saved_slot < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4103f2-0x4103f5
            if race == i32[saved_races + saved_slot * 4]         ; 0x4103e6-0x4103e9
                slot_map[saved_slot] = new_slot                  ; 0x4103eb
                break     # first match only                     ; 0x4103ef
            end
            saved_slot = saved_slot + 1                          ; 0x4103f1
        end
    end
    new_slot = new_slot + 1                                      ; 0x4103f7
end
ptr territory = 0x4f2aec     # territory record 1 (records 0x4f241e + 0x6ce x number) ; 0x4103fd
while territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned)     # through territory number = territory count; tested first (jump at 0x410402) ; 0x410402, 0x410421-0x410436
    if u8[territory + 0x7e] != 0     # world cell count: a territory is here ; 0x410404-0x410408
        if sx8(i8[territory + 0x20]) + 1 != 0     # owner is not -1 (none) ; 0x41040a-0x41040f
            u8[territory + 0x20] = trunc8(slot_map[sx8(i8[territory + 0x20])])     # owner renumbered ; 0x410411-0x410419
        end
    end
    territory = territory + 0x6ce                                ; 0x41041c
end
ptr unit = 0x56545e     # unit records, 560 of 0x5c bytes        ; 0x410438
while unit < 0x571d9e (unsigned)     # end of the unit records; tested first (jump at 0x41043d) ; 0x41043d, 0x410453-0x410458
    if u8[unit + 6] != 0     # unit type: 0 is a free record    ; 0x41043f-0x410443
        u8[unit + 8] = trunc8(slot_map[sx8(i8[unit + 8])])     # owner renumbered; owner -1 is not tested for ; 0x410445-0x41044d
    end
    unit = unit + 0x5c                                           ; 0x410450
end
ptr technology = 0x498be4     # technology table, 40-byte records 0 to 35 ; 0x41045a
while technology < 0x499184 (unsigned)     # end of the technology table; tested first (jump at 0x41045f) ; 0x41045f, 0x4104db-0x4104e1
    i16 old_known = i16[technology + 0]     # known-by-player bits ; 0x410461
    i16 old_visible = i16[technology + 2]     # visible-to-player bits ; 0x410464
    i16 old_progress[7] = local_0x2c     # 14-byte copy of the progress 16-bit values of slots 0 to 6 ; 0x41046e
    call 0x45f2dc(address of old_progress, technology + 6, 0xe)     # C runtime memcpy ; 0x410468-0x41046d, 0x410471-0x410477
    u16[technology + 0] = 0                                          ; 0x41047a
    u16[technology + 2] = 0                                          ; 0x41047f
    i32 slot = 0                                               ; 0x410485
    while slot < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4104d3-0x4104d6
        if (1 << slot) & sx16(old_known) != 0                  ; 0x410487-0x410495
            u16[technology + 0] = u16[technology + 0] | trunc16(1 << (slot_map[slot] & 31))     # 16-bit shift; a map entry of -1 shifts by 31 and adds no bit ; 0x410497-0x4104a2
        end
        if (1 << slot) & sx16(old_visible) != 0                ; 0x4104a5-0x4104b3
            u16[technology + 2] = u16[technology + 2] | trunc16(1 << (slot_map[slot] & 31))     # 16-bit shift, as above ; 0x4104b5-0x4104c0
        end
        u16[technology + 6 + slot_map[slot] * 2] = old_progress[slot]     # progress 16-bit value moved; a map entry of -1 writes technology + 4 ; 0x4104c4-0x4104cd
        slot = slot + 1                                  ; 0x4104d2
    end
    technology = technology + 0x28                                   ; 0x4104d8
end
call 0x45f34c(0x57e874, 0, 0xe)     # C runtime memset: reached-the-target-last-turn marks of slots 0 to 6 ; 0x4104e7-0x4104f5
call 0x45f34c(0x57e882, 0, 0xe)     # C runtime memset: has-won marks of slots 0 to 6 ; 0x4104f8-0x410506
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret      ; 0x410509-0x41050f
```
