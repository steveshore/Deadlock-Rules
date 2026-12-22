# 0x42b876 BattleFortificationCoverLayerFill
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42b876 |
| Name | BattleFortificationCoverLayerFill |
| Range | 0x42b876-0x42b985 271 sha256:e9d939b859bea4a0dda1c67f6ef8351e45f58ad498e86db6f88a2f3fdc137db3 |
| System | 9 |
| File | 09_battles/0x42b876_BattleFortificationCoverLayerFill.md |
| Status | written |
| Build order | 2 |
| Tracker | 968 |
| Rules | F20.2 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x4d10c4:ptr current battle record (+ 0x58 first battle unit record); battle unit + 0x4 (u32 unit type), + 0x17 (u8 alive), + 0x19 (i8 column), + 0x1a (i8 row), + 0x30 (ptr next battle unit record); 0x49854b:i8 unit table byte 11 class (24-byte records from 0x498540); 0x4d12b2:u8 fortification cover layer (read back by each add) |
| Writes | 0x4d12b2-0x4d1498 fortification cover layer, 27 columns x 18 rows of 1 byte, + 27 x row + column (the address is also used as a number): all 0, then + 10 for each living fortification whose range covers the cell |
| Random | none |
| Calls | 0x45f34c; 0x423f6e RangeSquaredOfBattleUnit |
| Called by | 0x42cf85 BattleUnitDamageAddAndDestroy; 0x42f3cd TerritoryMainBattleSetUpAndRun; 0x42f7fc BattleReplayFieldAndUnitsReset |
| Data | units.csv |
| Tests | T3-0x42b876-01 |

## What it does

Rebuilds the battle's fortification cover layer 0x4d12b2 (spec F20.2 .238600, G7 .155319): clears it, then for each living battle unit of class 10 (fortification) adds 10 to every field cell (columns 0 to 26, rows 0 to 17) whose dx x dx + dy x dy from the fort is below its squared range 0x423f6e. The cell cost 0x42dd0c adds the layer for attacking ground units.

## How it is used

The unit damage routine 0x42cf85 rebuilds it when the unit it handles is a fortification (class 10; 0x42d0c7, 0x42d115); 0x42f3cd and 0x42f7fc call it too (0x42f5db, 0x42f9e0).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x20; push ebx; push esi ; 0x42b876-0x42b87d
call 0x45f34c(0x4d12b2, 0, 0x1e6)     # memset (cdecl): fortification cover layer, 27 x 18 cells, to 0 ; 0x42b87e-0x42b88f
ptr battle = u32[0x4d10c4]     # current battle record           ; 0x42b892
ptr unit = u32[battle + 0x58]     # first battle unit record     ; 0x42b897-0x42b89a
while unit != 0     # tested once before the first pass and at the end of each pass ; 0x42b89d-0x42b8a1, 0x42b975-0x42b979
    if u8[unit + 0x17] != 0     # alive                          ; 0x42b8a7-0x42b8ae
        i32 class = sx8(i8[0x49854b + u32[unit + 0x4] * 24])     # unit table byte 11 class (index type x 3, then x 8) ; 0x42b8b4-0x42b8bd
        if class == 10     # a fortification                     ; 0x42b8c5-0x42b8c8
            i32 range_squared = RangeSquaredOfBattleUnit 0x423f6e(unit)     # the squared range is also used as the half-width of the box searched ; 0x42b8ce-0x42b8d6
            i32 first_column = sx8(i8[unit + 0x19]) - range_squared     # column ; 0x42b8d9-0x42b8e3
            i32 end_column = sx8(i8[unit + 0x19]) + range_squared     # not included ; 0x42b8e6-0x42b8f0
            i32 row = sx8(i8[unit + 0x1a]) - range_squared     # first row ; 0x42b8f3-0x42b8fa
            i32 end_row = sx8(i8[unit + 0x1a]) + range_squared     # not included ; 0x42b8fd-0x42b907
            while row < end_row (signed)     # tested once before the first pass and at the end of each pass ; 0x42b90a-0x42b90f, 0x42b967-0x42b96a
                i32 column = first_column                        ; 0x42b911
                while column < end_column (signed)     # tested once before the first pass and at the end of each pass ; 0x42b914-0x42b917, 0x42b961-0x42b964
                    if column < 27 (unsigned) and row < 18 (unsigned)     # on the field; a negative value counts as large ; 0x42b919-0x42b921
                        i32 dx = sx8(i8[unit + 0x19]) - column     # the copies of row and column at [ebp-0x18] and [ebp-0x1c] are used ; 0x42b923-0x42b930
                        i32 dy = sx8(i8[unit + 0x1a]) - row       ; 0x42b933-0x42b93a
                        if dx * dx + dy * dy < range_squared (signed)     # products signed, lower 32 bits kept ; 0x42b93d-0x42b94e
                            u8[0x4d12b2 + row * 27 + column] = trunc8(u8[0x4d12b2 + row * 27 + column] + 10)     # cover byte + 10, wraps at 256 ; 0x42b950-0x42b95c
                        end
                    end
                    column = column + 1                          ; 0x42b960
                end
                row = row + 1                                    ; 0x42b966
            end
        end
    end
    unit = u32[unit + 0x30]     # next battle unit record        ; 0x42b96c-0x42b972
end
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret                ; 0x42b97f-0x42b984
```
