# 0x42b985 BattleUnitStartCellChoose
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42b985 |
| Name | BattleUnitStartCellChoose |
| Range | 0x42b985-0x42bb67 482 sha256:d81f69b31bed7426a69ab50729c2599d42c32b47e1af43a39e6c54f4c3e1bf19 |
| System | 9 |
| File | 09_battles/0x42b985_BattleUnitStartCellChoose.md |
| Status | written |
| Build order | 1 |
| Tracker | 969 |
| Rules | F20.1 |
| Arguments | stdcall ret 4; unit:ptr@[ebp+8] (battle unit record being added) |
| Returns | none |
| Reads | 0x49854b:i8 unit table byte 11 class (24-byte records from 0x498540; 9 warhead, 3 aircraft); 0x498551:i8 unit table byte 17 movement type (24-byte records from 0x498540; 1 ground, 2 sea, 3 air); 0x4d10c4:ptr current battle record; battle record + 0x8 (i16 attacking player), + 0xb (u8 settlement field flag: not 0 when the field is the territory's settlement); 0x4bfdcc:u32 attackers alive (attacker units added so far); 0x4bfdd0:u32 defenders alive (defender units added so far); 0x4d186c:u32 movement type of the unit acting (read back after it is set); 0x47914c:u8 start cell columns, land attackers (54 bytes; the address is also used as a number); 0x479182:u8 start cell rows, land attackers (54 bytes; the address is also used as a number); 0x4791b8:u8 start cell columns, land defenders (72 bytes; the address is also used as a number); 0x479200:u8 start cell rows, land defenders, also used for both sea lists (72 bytes; the address is also used as a number); 0x479248:u8 start cell columns, sea attackers (72 bytes; the address is also used as a number); 0x479290:u8 start cell columns, sea defenders (72 bytes; the address is also used as a number); unit + 0 (ptr map unit record), + 0x4 (u32 unit type), + 0x18 (u8 side: player number), + 0xc (u8 start column, read back for the aircraft shift); map unit + 0 (u16 unit number) |
| Writes | unit + 0xc (u8 start column), + 0xd (u8 start row); 0x4d186c:u32 movement type of the unit acting (the unit's movement type, air changed to ground); 0x478f48:u32 attacker-moving flag = 0 |
| Random | none |
| Calls | 0x42dd0c BattleCellMoveCost |
| Called by | 0x42bcbc BattleUnitAddFromMapUnit |
| Data | battle_tables.json#tables.start_cells; units.csv |
| Tests | T3-0x42b985-01 |

## What it does

Gives a battle unit its start cell (spec F20.1 .232483): a warhead goes to column 127, row 9; any other unit takes the list of its side and field (settlement field: land attackers 54 cells or land defenders 72 cells; any other field: the sea lists of 72 cells), starts at the number of its side's units already added plus its unit number remainder 4, and walks on while BattleCellMoveCost 0x42dd0c gives 19 or more (an aircraft is tested as a ground unit, a ship as a ship, with no fortification cover); when the list runs out it takes the number already added remainder the list length, with no test. An attacking aircraft on a settlement field is then moved 5 columns further east.

## How it is used

Called once by the add-unit routine 0x42bcbc at 0x42beaa, after the unit record + 0 is set and before the side's count (0x4bfdcc or 0x4bfdd0) is raised; 0x42bcbc skips it for unit type 22 and for class 10 (0x42be9e-0x42bea7). It leaves 0x4d186c and 0x478f48 set as above.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x42b985-0x42b98d
ptr unit = argument 1     # battle unit record                   ; 0x42b98e
u32 unit_type = u32[unit + 0x4]                                  ; 0x42b991-0x42b994
if sx8(i8[0x49854b + unit_type * 24]) == 9     # unit table byte 11 class: 9 warhead ; 0x42b997-0x42b9aa
    u8[unit + 0xc] = 0x7f     # column 127, far off the field    ; 0x42b9ac
    u8[unit + 0xd] = 9     # row 9                               ; 0x42b9b0
    go to done                                                   ; 0x42b9b4
end
# pick the start list (column table, row table, its length) by the kind of field and the side
if u8[u32[0x4d10c4] + 0xb] != 0     # battle record: the field is the territory's settlement ; 0x42b9b9-0x42b9c2
    if zx8(u8[unit + 0x18]) == sx16(i16[u32[0x4d10c4] + 0x8])     # the unit's side is the attacking player ; 0x42b9c4-0x42b9dd
        ptr column_table = 0x47914c     # land attackers, columns ; 0x42b9df
        ptr row_table = 0x479182     # land attackers, rows      ; 0x42b9e6
        i32 list_length = 0x36     # 54 cells                    ; 0x42b9ed-0x42b9f2
    else
        column_table = 0x4791b8     # land defenders, columns    ; 0x42b9f4
        row_table = 0x479200     # land defenders, rows          ; 0x42b9fb
        list_length = 0x48     # 72 cells                        ; 0x42ba02-0x42ba07
    end
else
    if zx8(u8[unit + 0x18]) == sx16(i16[u32[0x4d10c4] + 0x8])     # the unit's side is the attacking player ; 0x42ba09-0x42ba22
        column_table = 0x479248     # sea attackers, columns     ; 0x42ba24
        row_table = 0x479200     # the land defenders' rows      ; 0x42ba2b
        list_length = 0x48     # 72 cells                        ; 0x42ba32-0x42ba37
    else
        column_table = 0x479290     # sea defenders, columns     ; 0x42ba39
        row_table = 0x479200     # the land defenders' rows      ; 0x42ba40
        list_length = 0x48     # 72 cells                        ; 0x42ba47
    end
end
# the cell costs below are those of the unit's own movement type, aircraft counted as ground, with no fortification cover
u32[0x4d186c] = sx8(i8[0x498551 + u32[unit + 0x4] * 24])     # movement type of the unit acting = unit table byte 17 ; 0x42ba4c-0x42ba5a
if u32[0x4d186c] == 3, u32[0x4d186c] = 1     # air counts as ground ; 0x42ba5f-0x42ba68
u32[0x478f48] = 0     # attacker-moving flag off                 ; 0x42ba72-0x42ba74
if zx8(u8[unit + 0x18]) == sx16(i16[u32[0x4d10c4] + 0x8])     # the unit's side is the attacking player ; 0x42ba79-0x42ba92
    i32 place = i32[0x4bfdcc]     # attackers added so far       ; 0x42ba94-0x42ba9a
else
    place = i32[0x4bfdd0]     # defenders added so far           ; 0x42ba9c
end
i32 number_part = zx16(u16[u32[unit + 0]]) remainder 4     # map unit record + 0 unit number; signed remainder (and 0x80000003, then the sign fix-up), 0 to 3 ; 0x42baa2-0x42bab2
place = place + number_part                                      ; 0x42bab3
while list_length > place (signed)                               ; 0x42bab5-0x42bab7, 0x42bad4-0x42bad6
    i32 cost = BattleCellMoveCost 0x42dd0c(zx8(u8[column_table + place]), zx8(u8[row_table + place])) ; 0x42bab9-0x42bac9
    if cost < 0x13 (unsigned), break     # below 19: the cell is free ; 0x42bace-0x42bad1
    place = place + 1                                            ; 0x42bad3
end
if list_length <= place (signed)     # the list ran out          ; 0x42bad8-0x42bada
    if zx8(u8[unit + 0x18]) == sx16(i16[u32[0x4d10c4] + 0x8])     # the unit's side is the attacking player ; 0x42badc-0x42baf5
        place = u32[0x4bfdcc] remainder list_length     # unsigned; no cost check ; 0x42baf7-0x42bb02
    else
        place = u32[0x4bfdd0] remainder list_length     # unsigned; no cost check ; 0x42bb04-0x42bb0d
    end
end
u8[unit + 0xc] = u8[column_table + place]     # start column     ; 0x42bb0f-0x42bb15
u8[unit + 0xd] = u8[row_table + place]     # start row           ; 0x42bb18-0x42bb1e
if sx8(i8[0x49854b + u32[unit + 0x4] * 24]) == 3     # class 3 aircraft ; 0x42bb21-0x42bb32
    if u8[u32[0x4d10c4] + 0xb] != 0     # settlement field       ; 0x42bb34-0x42bb3d
        if zx8(u8[unit + 0x18]) == sx16(i16[u32[0x4d10c4] + 0x8])     # the unit's side is the attacking player ; 0x42bb3f-0x42bb58
            u8[unit + 0xc] = trunc8(u8[unit + 0xc] + 5)     # 5 columns further east, off the field ; 0x42bb5a
        end
    end
end
done: frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 4 ; 0x42bb5e-0x42bb64
```
