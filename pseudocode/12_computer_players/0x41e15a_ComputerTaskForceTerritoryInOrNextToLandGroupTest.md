# 0x41e15a ComputerTaskForceTerritoryInOrNextToLandGroupTest
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41e15a |
| Name | ComputerTaskForceTerritoryInOrNextToLandGroupTest |
| Range | 0x41e15a-0x41e1c4 106 sha256:8f74294390e624ef3fd6236bbe4d8ec620b0309a2abbf0bac3e55f0d166ac3a1 |
| System | 12 |
| File | 12_computer_players/0x41e15a_ComputerTaskForceTerritoryInOrNextToLandGroupTest.md |
| Status | written |
| Build order | 0 |
| Tracker | 682 |
| Rules | F33.15 |
| Arguments | stdcall ret 8; territory:ptr@[ebp+8] (territory record); land_group:i32@[ebp+0xc] (land group number 0 to 31, -1 none; the one caller passes the lead member's start territory + 0x5d8) |
| Returns | i32@eax 1 when the territory is in the land group or borders it, else 0 (0 when land_group is -1) |
| Reads | territory+0x5d8:i8 land group number (-1 none); territory+0x1a:i16 territory number; 0x4bb95a:i16 region records + 0x22 (record r at 0x4bb938 + 0x6a x r): 7 x 16-bit values, bit b of value w = territory 16 x w + b borders a territory of the land group (filled by 0x41f7ee) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x4506ff ComputerTaskForceAttackTargetChoose |
| Data | none |
| Tests | T3-0x41e15a-01 |

## What it does

Tells whether a territory is in a land group (its + 0x5d8 equals the group) or is marked in that group's neighbor bits (region record + 0x22, indexed by the territory number + 0x1a split into 16-bit value and bit with signed division by 16). A land group of -1 gives 0.

## How it is used

The Attack and Ghosts target choice 0x4506ff (0x450899) uses it to mark a candidate territory reachable from the lead member's land group (spec .323992).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x41e15a-0x41e15d
i32 land_group = argument 2     # land group (region) number, -1 none ; 0x41e15e
ptr territory = argument 1                                       ; 0x41e161
if land_group == -1                                              ; 0x41e164-0x41e167
    return 0     # jumps to the frame exit                       ; 0x41e169-0x41e16b
end
if land_group == sx8(i8[territory + 0x5d8])     # the territory's own land group ; 0x41e16d-0x41e176
    return 1     # jumps to the frame exit                       ; 0x41e178-0x41e17d
end
i32 word_index = sx16(i16[territory + 0x1a]) / 16     # territory number; signed, rounds toward zero (add 15 when negative, then sar 4) ; 0x41e17f-0x41e18a
i32 bit_index = sx16(i16[territory + 0x1a]) mod 16     # signed remainder, sign of the dividend (and 0x8000000f, then the fix-up for a negative value) ; 0x41e18d-0x41e19d
i32 bit = 1 << bit_index     # shift count is the low byte    ; 0x41e19e-0x41e1a3
i32 result = 1                                                   ; 0x41e1a5
i32 mask_word = sx16(i16[0x4bb95a + land_group * 0x6a + word_index * 2])     # region record + 0x22: bits of every territory bordering the land group ; 0x41e1aa-0x41e1b4
if (mask_word & bit) == 0, result = result - 1     # 0: neither in nor next to the land group ; 0x41e1b8-0x41e1bc
return result                                                    ; 0x41e1bd
frame pop ebx; pop ebp; ret 8                                    ; 0x41e1bf-0x41e1c1
```
