# 0x41e9c2 ComputerTaskForceOwnSeasEnemyTransportTargetPick
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41e9c2 |
| Name | ComputerTaskForceOwnSeasEnemyTransportTargetPick |
| Range | 0x41e9c2-0x41eaf4 306 sha256:cca6aec335061ceb52c07160244c85231dc1fecde7a2fef02ab13209dc27307c |
| System | 12 |
| File | 12_computer_players/0x41e9c2_ComputerTaskForceOwnSeasEnemyTransportTargetPick.md |
| Status | written |
| Build order | 2 |
| Tracker | 692 |
| Rules | F33.15 |
| Arguments | stdcall ret 0xc; task_force:ptr@[ebp+8] (OwnSeas task-force record); enemy:i32@[ebp+0xc] (player number of the enemy, task force + 0x8); lead:ptr@[ebp+0x10] (the task force's lead unit record) |
| Returns | ptr@eax an ocean territory record picked at random at an enemy Sea Transport, or 0 when there is none |
| Reads | 0x56545e:unit records, 560 of 0x5c bytes, to 0x571d9e (the addresses are used as numbers): unit + 0x7 (i8 class, 4 = Sea Transport), + 0x8 (i8 owner); lead + 0x7 (i8 class, 3 = aircraft), + 0x38 (ptr territory where it started the turn); task force + 0xa (i16 player); 0x4f241e:territory records, 0x6ce bytes each (territory n at 0x4f241e + n x 0x6ce; the address is used as a number): territory + 0x1d (u8, bit 0x2 = flag 0x200, unreachable for OwnSeas), + 0x21 (u8 terrain, 0 ocean), + 0x22 (u8 continent), + 0x5c0 (u16 x 7 neighbor bits, bit n of value w = territory 16 x w + n) |
| Writes | territory + 0x1c (u32 flags, \| 0x400: enemy units seen there) of each ocean territory where the player sees an enemy unit, for the units walked up to the pick |
| Random | first generator xN @0x41eac5 loop |
| Calls | 0x41ff97 TerritoryWherePlayerSeesUnit; 0x440696 FirstGeneratorNext |
| Called by | 0x41eaf4 ComputerTaskForceOwnSeasAction |
| Data | none |
| Tests | T3-0x41e9c2-01 |

## What it does

Walks the unit records in order: for each enemy unit the task force's player sees (TerritoryWherePlayerSeesUnit 0x41ff97) in an ocean territory on the continent of the lead's start territory (any continent when the lead is an aircraft), it marks that territory 0x400. At such a unit of class 4 (Sea Transport) it lists that territory unless marked 0x200 and each ocean neighbor not marked 0x200 (in territory number order), and when the list is not empty returns the entry at FirstGeneratorNext() mod count (unsigned remainder); an empty list goes on with the walk; 0 when the walk ends.

## How it is used

Called by the OwnSeas task force 0x41eaf4 in its target search, with the task force's enemy (+0x8) as it stood before 0x41eaf4 chose it again (read at 0x41eb00, before 0x41e2a8) and lead unit; it draws at most one number per call (it returns right after the draw), and TerritoryWherePlayerSeesUnit draws none.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, 0xfffffe34; push ebx; push esi     # 0x1cc bytes of locals: candidates at [ebp - 0x1cc] (room for 112 four-byte values; no test bounds the count at [ebp - 0xc], 0x41ea67 and 0x41eaa8, so a 113th candidate would be written over the count) ; 0x41e9c2-0x41e9cc
ptr unit = 0x56545e     # unit records, 560 of 0x5c bytes      ; 0x41e9cd
go to walk_test     # the bound is tested before the first record ; 0x41e9d4
walk_next: if sx8(i8[unit + 0x8]) == argument 2     # the unit belongs to the enemy ; 0x41e9d9-0x41e9e3
    ptr task_force = argument 1                                ; 0x41e9e9
    i32 player = sx16(i16[task_force + 0xa])     # the task force's player, the viewer ; 0x41e9ec
    ptr seen_territory = TerritoryWherePlayerSeesUnit 0x41ff97(unit, player) ; 0x41e9f0-0x41e9f9
    if seen_territory == 0, go to skip     # the player does not see the unit ; 0x41e9fc-0x41e9fe
    if u8[seen_territory + 0x21] != 0, go to skip     # not an ocean territory ; 0x41ea04-0x41ea0b
    ptr lead = argument 3                                      ; 0x41ea11
    if sx8(i8[lead + 0x7]) != 3     # the lead is not an aircraft: the same continent is needed ; 0x41ea14-0x41ea1b
        ptr lead_start_territory = u32[lead + 0x38]     # where the lead started the turn ; 0x41ea1d-0x41ea20
        u8 lead_continent = u8[lead_start_territory + 0x22]    ; 0x41ea23
        if lead_continent != u8[seen_territory + 0x22], go to skip ; 0x41ea26-0x41ea2c
    end
    u32[seen_territory + 0x1c] = u32[seen_territory + 0x1c] | 0x400     # mark: enemy units seen here ; 0x41ea32-0x41ea35
    if sx8(i8[unit + 0x7]) != 4, go to skip     # not a Sea Transport (class 4) ; 0x41ea3c-0x41ea46
    i32 candidate_count = 0                                    ; 0x41ea4c-0x41ea4e
    if (u8[seen_territory + 0x1d] & 2) == 0     # flag 0x200 (unreachable) not set ; 0x41ea51-0x41ea58
        ptr[ebp - 0x1cc + candidate_count * 4] = seen_territory     # candidates[candidate_count] ; 0x41ea5a-0x41ea60
        candidate_count = candidate_count + 1                  ; 0x41ea67
    end
    i32 word_index = 0                                         ; 0x41ea6a
    while word_index < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41eaba-0x41eabd
        u16 neighbor_bits = u16[seen_territory + 0x5c0 + word_index * 2]     # bit n = territory 16 x word_index + n is a neighbor ; 0x41ea6c-0x41ea6f
        i32 bit_index = 0                                      ; 0x41ea77
        go to bits_test                                        ; 0x41ea79
        bits_next: if (trunc8(neighbor_bits) & 1) != 0    ; 0x41ea7b-0x41ea7d
            ptr neighbor = word_index << 4     # wraps        ; 0x41ea7f-0x41ea81
            neighbor = neighbor + bit_index                  ; 0x41ea84
            neighbor = neighbor * 0x6ce     # signed multiply, lower 32 bits kept ; 0x41ea86
            neighbor = neighbor + 0x4f241e     # territory records ; 0x41ea8c
            if u8[neighbor + 0x21] == 0 and (u8[neighbor + 0x1d] & 2) == 0     # ocean, flag 0x200 not set ; 0x41ea92-0x41ea9c
                i32 store_index = candidate_count              ; 0x41ea9e
                ptr[ebp - 0x1cc + store_index * 4] = neighbor     # candidates[candidate_count] ; 0x41eaa1
                candidate_count = candidate_count + 1          ; 0x41eaa8
            end
        end
        bit_index = bit_index + 1                              ; 0x41eaab
        neighbor_bits = trunc16(sx16(neighbor_bits) >> 1)     # sar: signed, rounds toward minus infinity ; 0x41eaac
        bits_test: if neighbor_bits != 0 and bit_index < 16 (signed), go to bits_next ; 0x41eaaf-0x41eab7
        word_index = word_index + 1                            ; 0x41eab9
    end
    if candidate_count > 0 (signed)     # else this transport gives no target and the walk goes on ; 0x41eabf-0x41eac3
        u32 draw = FirstGeneratorNext 0x440696()               ; 0x41eac5
        u32 pick = draw mod candidate_count     # unsigned division, the remainder is kept ; 0x41eaca-0x41eacc
        return ptr[ebp - 0x1cc + pick * 4]     # candidates[pick] ; 0x41eacf-0x41ead6
    end
end
skip: unit = unit + 0x5c                                       ; 0x41ead8
walk_test: if 0x571d9e > unit (unsigned), go to walk_next     # end of the unit records ; 0x41eadc-0x41eae4
return 0                                                       ; 0x41eaea
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc         ; 0x41eaec-0x41eaf1
```
