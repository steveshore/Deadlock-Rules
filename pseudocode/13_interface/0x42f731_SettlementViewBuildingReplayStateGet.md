# 0x42f731 SettlementViewBuildingReplayStateGet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42f731 |
| Name | SettlementViewBuildingReplayStateGet |
| Range | 0x42f731-0x42f7fc 203 sha256:d0b719640c2879e284ad5256dd8fab3e3590550071ff48e23c27778a179eac22 |
| System | 13 |
| File | 13_interface/0x42f731_SettlementViewBuildingReplayStateGet.md |
| Status | written |
| Build order | 0 |
| Tracker | 1010 |
| Rules | UI U5.3 |
| Arguments | stdcall ret 4; square:ptr@[ebp+8] (territory square record, territory + 0x140 + 32 x square) |
| Returns | i32@eax -2 with no battle or when nothing of the battle stands on the square; for a battle building its 16-bit value + 0xa, made odd while it stands; for a defense unit 1 alive, 0 destroyed |
| Reads | 0x4d10c4:ptr current battle record: + 0x58 (ptr first battle unit), + 0x60 (ptr first battle building); square + 0x0 (i8 column), + 0x1 (i8 row), + 0x18 (i8 battle copy: building type); 0x4979ad:i8 building table byte 9 size, 1 or 2 (40-byte records from 0x4979a4); battle building + 0x6 (u8 column), + 0x7 (u8 row), + 0x8 (i16 battle damage), + 0xa (i16 twice the construction site picture group), + 0xe (i16 battle hit points), + 0x10 (ptr next battle building); battle unit + 0x4 (u32 unit type), + 0x17 (u8 alive), + 0x19 (i8 column), + 0x1a (i8 row), + 0x30 (ptr next battle unit); 0x49854b:i8 unit table byte 11 class (24-byte records from 0x498540, by unit type) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x44a494 SettlementViewBuildingReplayDraw |
| Data | buildings.csv; units.csv |
| Tests |  |

## What it does

Gives the state, in the battle being replayed, of the building on a settlement square. It looks at battle field cell (3 x (column - size + 1) + 1, 3 x row + 1): a battle building there gives its 16-bit value + 0xa, made odd while its damage is below its hit points; else a defense unit (class 10) there gives 1 alive or 0 destroyed; else, or with no battle, -2.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x42f731-0x42f734
ptr square = argument 1     # territory square record (territory + 0x140 + 32 x square) ; 0x42f735
if u32[0x4d10c4] battle_record == 0, return -2     # no battle; jumps to the frame exit ; 0x42f738-0x42f746
i32 size = sx8(i8[0x4979ad + sx8(i8[square + 0x18]) * 40])     # square + 0x18: battle copy of the building type; building table byte 9 size, 1 or 2 ; 0x42f74b-0x42f752
i32 field_column = (sx8(i8[square]) - (size - 1)) * 3 + 1     # square + 0 column; the battle field has 3 cells to a square ; 0x42f75a-0x42f763
i32 field_row = sx8(i8[square + 1]) * 3 + 1     # square + 1 row ; 0x42f764-0x42f76b
ptr building = u32[u32[0x4d10c4] + 0x60]     # battle record + 0x60 first battle building ; 0x42f76c-0x42f771
while building != 0     # tested before the first pass and at the end of each pass ; 0x42f774-0x42f776, 0x42f7a8-0x42f7aa
    if field_column == zx8(u8[building + 6]) and field_row == zx8(u8[building + 7])     # battle building + 6 column, + 7 row ; 0x42f778-0x42f788
        if i16[building + 8] < i16[building + 0xe] (signed)     # battle damage below the battle hit points: still standing ; 0x42f78a-0x42f792
            i32 state = sx16(i16[building + 0xa]) | 1     # twice the construction site picture group, made odd ; 0x42f794-0x42f79b
        else
            state = sx16(i16[building + 0xa])     # destroyed: the value as it is ; 0x42f79d
        end
        return state     # jumps to the frame exit           ; 0x42f7a1-0x42f7a3
    end
    building = u32[building + 0x10]     # next battle building ; 0x42f7a5
end
ptr unit = u32[u32[0x4d10c4] + 0x58]     # battle record + 0x58 first battle unit ; 0x42f7ac-0x42f7b1
while unit != 0     # tested before the first pass and at the end of each pass ; 0x42f7b4-0x42f7b6, 0x42f7ee-0x42f7f0
    if field_column == sx8(i8[unit + 0x19]) and field_row == sx8(i8[unit + 0x1a])     # battle unit + 0x19 column, + 0x1a row ; 0x42f7b8-0x42f7c6
        if sx8(i8[0x49854b + u32[unit + 4] * 24]) == 10     # unit table byte 11 class of the unit's type: 10 a defense ; 0x42f7c8-0x42f7d9
            i32 alive = 1                                    ; 0x42f7db
            if u8[unit + 0x17] == 0, alive = alive - 1     # battle unit + 0x17 alive ; 0x42f7e0-0x42f7e6
            return alive     # jumps to the frame exit       ; 0x42f7e7-0x42f7e9
        end
    end
    unit = u32[unit + 0x30]     # next battle unit           ; 0x42f7eb
end
return -2     # nothing of the battle stands on the square   ; 0x42f7f2
frame pop ebx; pop ebp; ret 4                                ; 0x42f7f7-0x42f7f9
```
