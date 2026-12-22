# 0x43fa10 UnitUpkeepPay
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43fa10 |
| Name | UnitUpkeepPay |
| Range | 0x43fa10-0x43fa9a 138 sha256:ca9c07e516bbba2adcacfec5a38fa9efe84324c9d0ae879cc3d9f8d9dbd16bc4 |
| System | 4 |
| File | 04_economy/0x43fa10_UnitUpkeepPay.md |
| Status | written |
| Build order | 7 |
| Tracker | 1353;213 |
| Rules | Formulas 32 |
| Arguments | cdecl, no arguments read |
| Returns | none |
| Reads | 0x4ed50c:player records of 0x25e bytes (the address is used as a number); 0x4de8e8:i32 unit order list, 560 record numbers (rebuilt by 0x442be2); 0x56545e:unit records, 560 of 0x5c bytes, to 0x571d9e (the address is used as a number); 0x49854e:i8 unit table upkeep (table 0x498540 + 0xe, 24-byte records); unit + 6 (i8 type, 0 = free), + 8 (i8 owner); player + 9 (u8 unpaid flag), + 0xc (i32 treasury) |
| Writes | player + 9 (u8 unpaid flag: set to 0 for players 0 to 6, then bit 0 set), + 0xc (i32 treasury) |
| Random | none |
| Calls | 0x442be2 UnitOrderListBuild; 0x437021 EventMessagePost |
| Called by | 0x442dd1 MainRoutineAndTurnLoop |
| Data | units.csv |
| Tests |  |

## What it does

Unit upkeep (spec Formulas 32 .85858, U5): clears the unpaid flag of players 0 to 6, rebuilds the unit order list (0x442be2), then for each unit record in use takes its type's upkeep from its owner's treasury. When the treasury goes below 0 (signed) it is set to 0, and the first time in this step the owner gets message 1 and the unpaid flag (bit 0) is set.

## How it is used

Called once a turn by the main routine at 0x4433a6 (turn step '18').

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x43fa10-0x43fa15
ptr players = 0x4ed50c     # player records of 0x25e bytes       ; 0x43fa16
i32 slot = 0                                                     ; 0x43fa1b
clear: u8[players + slot * 0x25e + 9] = 0     # unpaid flag      ; 0x43fa1d-0x43fa23
slot = slot + 1                                                  ; 0x43fa28
if slot < 7 (signed), go to clear                                ; 0x43fa29-0x43fa2c
call 0x442be2()     # rebuild the unit order list 0x4de8e8       ; 0x43fa2e
i32 index = 0                                                    ; 0x43fa33
loop: ptr unit = 0x56545e + i32[0x4de8e8 + index * 4] * 0x5c     # unit record of list entry index ; 0x43fa35-0x43fa3d
if u8[unit + 6] != 0     # type: the record is in use            ; 0x43fa43-0x43fa47
    ptr player = players + sx8(i8[unit + 8]) * 0x25e     # owner's player record ; 0x43fa49-0x43fa53
    i32[player + 0xc] = i32[player + 0xc] - sx8(i8[0x49854e + sx8(i8[unit + 6]) * 24])     # treasury -= unit table upkeep of the type; wraps ; 0x43fa55-0x43fa64
    if i32[player + 0xc] < 0 (signed: the sign bit of the result)     ; 0x43fa67
        i32[player + 0xc] = 0                                    ; 0x43fa69-0x43fa6b
        if u8[player + 9] == 0     # not yet flagged unpaid this step ; 0x43fa6e-0x43fa72
            EventMessagePost 0x437021(sx8(i8[unit + 8]), 1, 0, 0, 0, 0)     # post message 1 (upkeep not paid) to the owner ; 0x43fa74-0x43fa83
            u8[player + 9] = u8[player + 9] | 1     # unpaid flag    ; 0x43fa88
        end
    end
end
index = index + 1                                                ; 0x43fa8c
if index < 560 (signed), go to loop                              ; 0x43fa8d-0x43fa93
frame pop edi; pop esi; pop ebx; pop ebp; ret                    ; 0x43fa95-0x43fa99
```
