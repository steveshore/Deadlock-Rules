# 0x412f75 ComputerPlayerBuildingSiteScore
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x412f75 |
| Name | ComputerPlayerBuildingSiteScore |
| Range | 0x412f75-0x413583 1550 sha256:31ac4f52b52f765e46ff509400b24da23bc09e41fbc16ad10296ff735cf73a08 |
| System | 12 |
| File | 12_computer_players/0x412f75_ComputerPlayerBuildingSiteScore.md |
| Status | written |
| Build order | 2 |
| Tracker | 494 |
| Rules | F33.8 |
| Arguments | stdcall ret 0x14; territory:ptr@[ebp+8] (territory record); type:i32@[ebp+0xc] (building type); purpose:i32@[ebp+0x10] (bar code the building is wanted for: 13 wood picks the wood formula of a farm, 4 endurium the endurium formula of a mine; for a Shipyard or Hydroport the bit tested in the coast mask; -1 or any other value otherwise); square_out:ptr@[ebp+0x14] (32-bit number that receives the best square 0 to 35, or -1 when no square is free); value_out:ptr@[ebp+0x18] (32-bit number that receives the site value of the best square) |
| Returns | i32@eax the territory's score for the building: the best square's score, plus 100 x (happy colonists - worker room of the non-housing buildings) when that score is not -10,000; -10,000 when no square is free or every free square is unusable |
| Reads | 0x4979ab:i8 building table byte 7 family (40-byte records from 0x4979a4); 0x4979ad:i8 building table byte 9 size (40-byte records from 0x4979a4); 0x478418:i32 placement order (36 entries, rank 0 to 35 -> square 6 x row + column); 0x470c4c:i32 site distances (36 entries by square 6 x row + column); territory+0x21:i8 terrain (3 swamp, 4 mountains); territory+0x5d4:u32 coast mask (bit c = borders continent c); territory+0x5de:i16 family 2 (mine) count; territory+0x5e0:i16 family 3 (power plant) count; territory+0x5e4:i16 family 5 (research building) count; territory+0x5e6:i16 family 6 (culture building) count; territory+0x5ee:i16 family 10 (Missile Base) count (counts at + 0x5da + 2 x family); territory+0x154+32 x square:ptr building anchored on the square (square record + 0x14); building+4:i8 type; building+5:i8 family |
| Writes | square_out (argument 4):u32 best square; value_out (argument 5):u32 site value |
| Random | none |
| Calls | 0x428f5b BuildingPlacementCheck; 0x429c1e YieldOfBuildingSquares; 0x440114 HappyAndUnhappyColonistIcons; 0x4280c8 WorkerLimitOfBuilding |
| Called by | 0x413583 ComputerPlayerMinisterBuildingSiteFind; 0x4176bd ComputerPlayerBuildingSiteChoose; 0x41dedd ComputerTaskForceExpandTerritoryValue |
| Data | buildings.csv; formula_tables.json#tables.placement_order; computer_players.json#tables.site_distances |
| Tests |  |

## What it does

Scores a territory as the site of a building type for a computer player (spec F33.8 .312915): every free square, in the placement order, gets the food, wood, energy, iron and 4 x endurium yields the building would have there, and a score by the building's family (farm, mine, power plant, factory, research building, culture building, Shipyard, Airport, Missile Base, defense, others), -10,000 when unusable; the first square scoring above the best so far (or the first free square) wins and goes out with its site value. When the best score is not -10,000 it adds 100 x (happy colonists - worker room of the territory's buildings other than housing) and returns it; every product keeps its lower 32 bits and the halves of the farm, mine and power plant formulas round toward zero.

## How it is used

The site finder 0x413583 compares the returned score across the colony's territories; the race opening script 0x4176bd passes its purpose; the Expand target value 0x41dedd uses only value_out and drops the score.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x34; push ebx; push esi; push edi ; 0x412f75-0x412f7d
ptr territory = argument 1     # territory record (ebx)          ; 0x412f7e
i32 best_score = -10000     # local_0xc                          ; 0x412f81
i32 best_square = -1     # none yet (local_0x10)                 ; 0x412f88
i32 family = sx8(i8[0x4979ab + argument 2 * 40])     # building table byte 7 family of the type (local_0x14) ; 0x412f8f-0x412f9d
i32 size = sx8(i8[0x4979ad + argument 2 * 40])     # building table byte 9 size, 1 or 2 (edi) ; 0x412fa0-0x412fa6
i32 best_value = 0     # local_0x1c                              ; 0x412fae-0x412fb0
i32 rank = 0     # local_0x4                                     ; 0x412fb3-0x412fb5
# value (local_0x18) is not set here: only the farm, mine and power plant cases write it, so for the other families it keeps whatever the stack slot held
# in the searches of nine recorded turns (orders of turns 2 to 5 and 74 to 78, run in an emulator) the slot never held a negative number. Called for a wanted building (0x413583, types outside families 1 to 3) it held an address: of a minister slot, a building record or a place on the stack. Called for an Expand target (0x41dedd, housing) it held a stack address in the Labor minister's orders and 9 in the Government minister's
while rank < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x413503-0x413507
    i32 square = i32[0x478418 + rank * 4]     # placement order: square 6 x row + column (esi) ; 0x412fb8-0x412fbb
    if BuildingPlacementCheck 0x428f5b(territory, argument 2 type, square) == 0     # the building may be placed here; else the square is skipped ; 0x412fc2-0x412fce
        i32 food = YieldOfBuildingSquares 0x429c1e(territory, territory + 0x140 + square * 32, 12, 100, size)     # bar 12 food at output 100; the square record address wraps (local_0x20) ; 0x412fd4-0x412fec
        i32 wood = YieldOfBuildingSquares 0x429c1e(territory, territory + 0x140 + square * 32, 13, 100, size)     # bar 13 wood (local_0x24) ; 0x412fef-0x413007
        i32 energy = YieldOfBuildingSquares 0x429c1e(territory, territory + 0x140 + square * 32, 15, 100, size)     # bar 15 energy (local_0x28) ; 0x41300a-0x413022
        i32 iron = YieldOfBuildingSquares 0x429c1e(territory, territory + 0x140 + square * 32, 3, 100, size)     # bar 3 iron (local_0x2c) ; 0x413025-0x41303d
        i32 endurium4 = YieldOfBuildingSquares 0x429c1e(territory, territory + 0x140 + square * 32, 4, 100, size) << 2     # n = 4 x endurium yield, wraps (eax) ; 0x413040-0x413058
        # below, every product is signed with the lower 32 bits kept, and every sum and difference wraps
        switch family through jump table 0x41306e; above 14 (unsigned) takes the default     # cases from d.sh func ; 0x41305b-0x413067
        # table 0x41306e, 60 bytes (jump)
        case 1: if argument 3 == 13     # farm wanted for wood ; 0x4130aa-0x4130ae
                i32 half = (energy * energy + iron * iron + endurium4 * endurium4) / 2     # sar 1 with the sign fix-up: rounds toward zero (edx) ; 0x4130b0-0x4130cb
                i32 score = wood * wood + food - half     # local_0x8 ; 0x4130ce-0x4130da
                i32 value = wood     # site value (local_0x18) ; 0x4130dd-0x4130e0
                break                                            ; 0x4130e3
            else
                half = (energy * energy + iron * iron + endurium4 * endurium4) / 2     # rounds toward zero ; 0x4130e8-0x413103
                score = food * food + wood - half                ; 0x413106-0x413112
                value = food                                     ; 0x413115-0x413118
                break                                            ; 0x41311b
            end
        case 2: if argument 3 == 4     # mine wanted for endurium ; 0x413120-0x413124
                half = (energy * energy + food * food + wood * wood) / 2     # rounds toward zero ; 0x413126-0x413143
                score = endurium4 * endurium4 + iron - half      ; 0x413146-0x413150
                value = endurium4                                ; 0x413153
                break                                            ; 0x413156
            else
                half = (energy * energy + food * food + wood * wood) / 2     # rounds toward zero ; 0x41315b-0x413178
                score = iron * iron + endurium4 - half           ; 0x41317b-0x413186
                value = iron                                     ; 0x413189-0x41318c
                break                                            ; 0x41318f
            end
        case 3: half = (food * food + wood * wood + iron * iron + endurium4 * endurium4) / 2     # power plant; rounds toward zero ; 0x413194-0x4131b8
            score = energy * energy - half                       ; 0x4131bb-0x4131c4
            score = score + sx16(i16[territory + 0x5e4]) * 100     # family 5 (research building) count there ; 0x4131c7-0x4131d1
            value = energy                                       ; 0x4131d4-0x4131d7
            break                                                ; 0x4131da
        case 5: if sx16(i16[territory + 0x5e4]) >= 2 (signed)     # research building: 2 already there ; 0x4131df-0x4131e7
                score = -10000                                   ; 0x4131e9
                break                                            ; 0x4131f0
            end
            if i16[territory + 0x5e0] != 0     # family 3 (power plant) count ; 0x4131f5-0x4131fd
                i32 base = ((sx16(i16[territory + 0x5e0]) * 1000) >> (u8 of i16[territory + 0x5e4], masked to 0 to 31)) + 5000     # sar: rounds toward minus infinity; halved when one research building is there (edx) ; 0x4131ff-0x41321b
            else
                base = 0                                         ; 0x41321d
            end
            score = base                                         ; 0x41321f
            if sx8(i8[territory + 0x21]) == 3, score = score + 500     # swamp ; 0x413222-0x41322b
            score = score - (energy * energy + food * food + wood * wood + iron * iron + endurium4 * endurium4)     # - Q ; 0x413232-0x41325b
            score = score - i32[0x470c4c + square * 4] * 50     # site distance d ; 0x41325e-0x413266
            break                                                ; 0x413269
        case 4: score = sx16(i16[territory + 0x5de]) * 1000 + 5000     # factory: family 2 (mine) count there ; 0x41326e-0x413281
            if sx8(i8[territory + 0x21]) == 4, score = score + 500     # mountains ; 0x413284-0x41328d
            score = score - (energy * energy + food * food + wood * wood + iron * iron + endurium4 * endurium4)     # - Q ; 0x413294-0x4132bd
            score = score - i32[0x470c4c + square * 4] * 50     # - 50 d ; 0x4132c0-0x4132c8
            break                                                ; 0x4132cb
        case 14: score = 0 - (energy * energy + food * food + wood * wood + iron * iron + endurium4 * endurium4)     # defense: - Q ; 0x4132d0-0x4132fb
            score = score + i32[0x470c4c + square * 4] * 100     # + 100 d ; 0x4132fe-0x413306
            break                                                ; 0x413309
        case 7: if (1 << (argument 3 & 31)) & u32[territory + 0x5d4] != 0     # Shipyard, Hydroport: the purpose's bit of the coast mask ; 0x41330e-0x41331e
                score = 5000 - (energy * energy + food * food + wood * wood + iron * iron + endurium4 * endurium4)     # 5000 - Q ; 0x413320-0x413350
                score = score - i32[0x470c4c + square * 4] * 50     # - 50 d ; 0x413353-0x41335b
                if sx8(i8[territory + 0x21]) == 3, score = score - 500     # swamp ; 0x41335e-0x413367
                if sx8(i8[territory + 0x21]) == 4, score = score - 250     # mountains ; 0x41336e-0x41337b
                break                                            ; 0x413382
            else
                score = -10000                                   ; 0x413387
                break                                            ; 0x41338e
            end
        case 10: if i16[territory + 0x5ee] != 0     # Missile Base: family 10 count ; 0x413393-0x41339b
                score = -10000                                   ; 0x41339d
                break                                            ; 0x4133a4
            end
            score = 5000 - (energy * energy + food * food + wood * wood + iron * iron + endurium4 * endurium4)     # 5000 - Q ; 0x4133a9-0x4133d9
            score = score - i32[0x470c4c + square * 4] * 50     # - 50 d ; 0x4133dc-0x4133e4
            break                                                ; 0x4133e7
        case 6: if i16[territory + 0x5e6] != 0     # culture building: family 6 count ; 0x4133ec-0x4133f4
                score = -10000                                   ; 0x4133f6
                break                                            ; 0x4133fd
            end
            score = 5000 - (energy * energy + food * food + wood * wood + iron * iron + endurium4 * endurium4)     # 5000 - Q ; 0x413402-0x413432
            score = score - i32[0x470c4c + square * 4] * 50     # - 50 d ; 0x413435-0x41343d
            break                                                ; 0x413440
        case 8: score = 5000 - (energy * energy + food * food + wood * wood + iron * iron + endurium4 * endurium4)     # airport: 5000 - Q ; 0x413445-0x413475
            score = score - i32[0x470c4c + square * 4] * 50     # - 50 d ; 0x413478-0x413480
            if sx8(i8[territory + 0x21]) == 3, score = score - 500     # swamp ; 0x413483-0x41348c
            if sx8(i8[territory + 0x21]) == 4, score = score - 250     # mountains ; 0x413493-0x41349c
            break                                                ; 0x4134a3
        default: score = 5000 - (energy * energy + food * food + wood * wood + iron * iron + endurium4 * endurium4)     # cases 0, 9, 11, 12, 13 and above 14: 5000 - Q ; 0x4134a5-0x4134d5
            score = score - i32[0x470c4c + square * 4] * 50     # - 50 d ; 0x4134d8-0x4134e0
        end
        if score > best_score (signed) or best_square == -1     # the first free square is always taken ; 0x4134e3-0x4134ef
            best_score = score                                   ; 0x4134f1-0x4134f4
            best_square = square                                 ; 0x4134f7
            best_value = value     # for families other than 1, 2, 3 the unset stack slot ; 0x4134fa-0x4134fd
        end
    end
    rank = rank + 1                                              ; 0x413500
end
u32[argument 4] = best_square     # square out: -1 when no square was free ; 0x41350d-0x413513
u32[argument 5] = best_value     # site value out                ; 0x413515-0x41351b
if best_score != -10000                                          ; 0x41351d-0x413524
    i32 room = 0     # worker room of the buildings (edi)        ; 0x413526
    HappyAndUnhappyColonistIcons 0x440114(territory, address of happy, address of unhappy)     # i32 happy (local_0x30); i32 unhappy (local_0x34) is not used ; 0x413528-0x413531
    i32 slot = 0     # local_0x4                                 ; 0x413536-0x413538
    while slot < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x413566-0x41356a
        ptr building = ptr[territory + 0x154 + slot * 32]     # square record + 0x14: the building anchored there (esi) ; 0x41353b-0x413541
        if building != 0 and u8[building + 4] != 0 and sx8(i8[building + 5]) != 13     # a building of some type, not housing (family 13) ; 0x413548-0x413559
            room = room + WorkerLimitOfBuilding 0x4280c8(building)     ; 0x41355b-0x413561
        end
        slot = slot + 1                                          ; 0x413563
    end
    best_score = best_score + (happy - room) * 100     # lower 32 bits kept ; 0x41356c-0x413574
end
return best_score                                                ; 0x413577
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x14 ; 0x41357a-0x413580
```
