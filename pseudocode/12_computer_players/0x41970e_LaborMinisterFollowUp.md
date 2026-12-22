# 0x41970e LaborMinisterFollowUp
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41970e |
| Name | LaborMinisterFollowUp |
| Range | 0x41970e-0x4197d1 195 sha256:d366945cdefebae74947ca3d204e28cdb8a8fdd0aaf43561996f2bf27294a873 |
| System | 12 |
| File | 12_computer_players/0x41970e_LaborMinisterFollowUp.md |
| Status | written |
| Build order | 26 |
| Tracker | 602 |
| Rules | F33.13 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number 0 to 6, also the index of the short-of-food mark); slot:ptr@[ebp+0xc] (the Labor minister's slot, player record + 0x5a + 0x56 x position) |
| Returns | none (eax holds the mark just written) |
| Reads | 0x4ed50c:player records, 0x25e bytes each, slots 0 to 6 (the address is used as a number); 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4b8726:u16 race table row 21 riot threshold (working table 0x4b8600 + 14 x 21, 16-bit value per race); 0x4b4d60:the colony's territory list ring, first entry (the address is passed as a number); 0x4b5878:i32 Labor's food need (read back after it is set) |
| Writes | 0x4b5870:ptr Labor's current player record; 0x4b5874:ptr Labor's current minister slot (this slot); 0x4b5878:i32 Labor's food need (the colony's colonists / 100 summed per territory; 0 for a race whose riot threshold is 0); 0x4b58c8:u32 Labor's short-of-food mark by player (7 x 4 bytes; 1 or 0, read by the next turn's score 0x41956e and orders 0x418e72); through callees: workers and colonist moves (0x418f43), bar shares (0x4192ff) |
| Random | none |
| Calls | 0x418a68 LaborMinisterFoodNeedOfColony; 0x418f43 LaborMinisterBuildingsStaff; 0x4192ff LaborMinisterBarSharesSet; 0x418a96 LaborMinisterFoodOutputOfFarms |
| Called by | ptr@0x470be4 |
| Data | races.csv |
| Tests |  |

## What it does

The Labor minister's follow-up step (spec F33.13): it works out the food need again (0 for a race whose riot threshold is 0: Cyth in the standard table), staffs its buildings again (0x418f43), sets the bars of its buildings (0x4192ff), then sets the player's short-of-food mark to 1 when its farms' food (finished farms at actual output, unfinished ones at potential) is below half the need, the half signed and rounded toward zero, and the farms' food is the same whether unfinished farms count at potential or actual output; else to 0. The mark is not saved, and neither a load nor a new game clears it: until the next follow-up it keeps the value from the game played before.

## How it is used

Reached through the minister table 0x470b88 (Labor, + 0x5c entry, follow-up routine at 0x470be4), which ComputerPlayerMinisterSlotsSet 0x412de5 copies into the minister's slot (+ 0xa); ComputerPlayerMinistersPhaseRun 0x412eef calls it in phase 2 of the personality's turn (after the worker share-out 0x416fcd, before the last staffing 0x416b34).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi                        ; 0x41970e-0x419713
ptr slot = argument 2     # the Labor minister's slot in the player record (esi)  ; 0x419714
i32 player = argument 1     # player number 0 to 6 (ebx)                          ; 0x419717
u32[0x4b5870] = 0x4ed50c + player * 0x25e     # Labor's current player record; signed product, lower 32 bits kept ; 0x41971a-0x419726
u32[0x4b5874] = slot     # Labor's current minister slot                          ; 0x41972b
u32[0x4b5878] = LaborMinisterFoodNeedOfColony 0x418a68(player, 0x4b4d60)     # Labor's food need; 0x4b4d60 the colony's territory list ring, first entry ; 0x419731-0x41973c
i32 race = sx8(i8[0x4ed50e + player * 0x25e])     # player record + 2 race (index player * 0x12f, times 2) ; 0x419741-0x419747
if u16[0x4b8726 + race * 2] == 0     # race table row 21 riot threshold is 0 (Cyth) ; 0x41974f-0x419758
    u32[0x4b5878] = 0     # no food need                                           ; 0x41975a-0x41975c
LaborMinisterBuildingsStaff 0x418f43(player, slot, 0x4b4d60)                     ; 0x419761-0x419768
LaborMinisterBarSharesSet 0x4192ff()     # no arguments                           ; 0x41976d
i32 food_now = LaborMinisterFoodOutputOfFarms 0x418a96(player, slot, 0x4b4d60, 0, 1)     # actual output of finished farms, potential of unfinished ones ; 0x419772-0x419782
i32 half_need = i32[0x4b5878] / 2     # sar by 1, then plus 1 when negative: signed, rounds toward zero ; 0x419784-0x41978d
if food_now < half_need (signed)                                                 ; 0x419790-0x419792
    i32 food_all_potential = LaborMinisterFoodOutputOfFarms 0x418a96(player, slot, 0x4b4d60, 1, 1)     # potential output of every farm ; 0x419794-0x4197a4
    i32 food_unfinished_actual = LaborMinisterFoodOutputOfFarms 0x418a96(player, slot, 0x4b4d60, 1, 0)     # potential of finished farms, actual of unfinished ones ; 0x4197a6-0x4197b1
    if food_all_potential == food_unfinished_actual     # the unfinished farms' potential equals their actual output ; 0x4197b6-0x4197b8
        u32 short_of_food = 1                                                      ; 0x4197be
    else
        short_of_food = 0     # then jumps to the store                          ; 0x4197ba-0x4197bc
else
    short_of_food = 0     # the jump at 0x419792 lands on the same instruction   ; 0x4197ba
u32[0x4b58c8 + player * 4] = short_of_food     # Labor's short-of-food mark of the player ; 0x4197c3
frame pop edi; pop esi; pop ebx; pop ebp; ret 8                                  ; 0x4197ca-0x4197ce
```
