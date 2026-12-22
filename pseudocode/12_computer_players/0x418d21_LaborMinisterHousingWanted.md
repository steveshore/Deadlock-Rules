# 0x418d21 LaborMinisterHousingWanted
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x418d21 |
| Name | LaborMinisterHousingWanted |
| Range | 0x418d21-0x418e08 231 sha256:0e750ab7905b866679e1378502a54dafce9b8f5ee678edde9de0de45489f9ce4 |
| System | 12 |
| File | 12_computer_players/0x418d21_LaborMinisterHousingWanted.md |
| Status | written |
| Build order | 3 |
| Tracker | 594 |
| Rules | F33.13 |
| Arguments | stdcall ret 0xc; player:i32@[ebp+8] (player number); slot:ptr@[ebp+0xc] (Labor's minister slot); list:ptr@[ebp+0x10] (first entry of the territory list ring; the caller passes 0x4b4d60) |
| Returns | none |
| Reads | list entries: + 0 (ptr territory), + 4 (ptr next entry); territory+0x154:ptr building anchored on the square (square records territory + 0x140 + 32 x square, + 0x14); building+5:i8 family; territory+0x21:i8 terrain; territory+0x30:i16 population; 0x47f960:i32 overpopulation limit by terrain (5 x 32-bit: 0, 2000, 1500, 1000, 1000); 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4b8726:u16 race table row 21 riot threshold (working table 0x4b8600 + 14 x 21, 16-bit value per race); 0x4b58c4:u32 count of Labor's wanted-building list |
| Writes | 0x4b587c:u8 Labor's wanted-building list, building type of an entry (6-byte entries, + 0); 0x4b587e:u32 Labor's wanted-building list, territory of an entry (+ 2); 0x4b58c4:u32 count of Labor's wanted-building list (one more); slot through ComputerPlayerMinisterRequestBuildingCostAdd 0x4125bb |
| Random | none |
| Calls | 0x428d9a FinishedBuildingOfFamilyFind; 0x4125bb ComputerPlayerMinisterRequestBuildingCostAdd |
| Called by | 0x41956e LaborMinisterScore |
| Data | formula_tables.json#tables.overpopulation_limit; races.csv |
| Tests |  |

## What it does

Labor's Housing wish (spec F33.13 .309569): the first listed territory that has a defense (family 14) and fewer housing buildings (family 13) than population / 400, and that either has an overpopulation limit of 1,500 or more (plains, forest) with fewer than 2 housing buildings, or has fewer than 4 housing buildings and a finished culture building (family 6; not needed when the race's riot threshold is 0, Cyth), gets a Housing (type 1) entry in Labor's list, and the Housing's cost is added to Labor's request. Buildings are counted finished or not; the division rounds toward zero.

## How it is used

Called by Labor's score step 0x41956e only when its list is still empty after the Farm, Museum and tax steps.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x418d21-0x418d29
ptr entry = argument 3     # first entry of the territory list ring (+ 0 territory, + 4 next entry) (edi) ; 0x418d2a
ptr first_entry = entry     # local_0x4                          ; 0x418d2d
while entry != first_entry     # tested at the end of each pass; the first pass always runs ; 0x418df6-0x418df9
    ptr territory = u32[entry + 0]     # ebx                     ; 0x418d30
    i32 housing_count = 0     # esi                              ; 0x418d32
    i32 defense_count = 0     # local_0x8                        ; 0x418d34-0x418d36
    i32 square = 0     # eax                                     ; 0x418d39
    while square < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x418d62-0x418d65
        ptr building = u32[territory + 0x154 + square * 32]     # building anchored on the square (square record + 0x14), finished or not ; 0x418d3b-0x418d40
        if building != 0                                         ; 0x418d47-0x418d49
            if sx8(i8[building + 5]) == 13, housing_count = housing_count + 1     # family 13 Housing ; 0x418d4b-0x418d54
            if sx8(i8[building + 5]) == 14, defense_count = defense_count + 1     # family 14 defense ; 0x418d55-0x418d5e
        end
        square = square + 1                                      ; 0x418d61
    end
    # pass when (terrain limit >= 1500 and housing_count < 2) or (housing_count < 4 and (riot threshold 0 or a finished culture building))
    if i32[0x47f960 + sx8(i8[territory + 0x21]) * 4] >= 1500 (signed) and housing_count < 2 (signed), go to room     # overpopulation limit by terrain: 2000 plains, 1500 forest ; 0x418d67-0x418d7b
    if u16[0x4b8726 + sx8(i8[0x4ed50e + argument 1 * 0x25e]) * 2] != 0     # race table row 21 riot threshold of the player's race (player records + 2 race); 0 for Cyth ; 0x418d7d-0x418d95
        if FinishedBuildingOfFamilyFind 0x428d9a(territory, 6, 0) == -1, go to next     # no finished culture building (family 6) ; 0x418d97-0x418da2
    end
    if housing_count >= 4 (signed), go to next                   ; 0x418da4-0x418da7
    room: if housing_count >= sx16(i16[territory + 0x30]) / 400, go to next     # population / 400, signed, rounds toward zero ; 0x418da9-0x418db7
    if defense_count == 0, go to next                            ; 0x418db9-0x418dbd
    u8[0x4b587c + u32[0x4b58c4] * 6] = 1     # Labor's wanted-building list entry: + 0 building type 1 Housing ; 0x418dbf-0x418dc7
    u32[0x4b587e + u32[0x4b58c4] * 6] = territory     # + 2 the territory ; 0x418dcf-0x418dd7
    u32[0x4b58c4] = u32[0x4b58c4] + 1     # count of the list's entries ; 0x418dde
    ComputerPlayerMinisterRequestBuildingCostAdd 0x4125bb(argument 1, argument 2, 1)     # adds the Housing's cost to the minister's request ; 0x418de4-0x418dec
    return     # only the first territory that passes ; 0x418df1
    next: entry = u32[entry + 4]     # next entry                ; 0x418df3
end
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 0xc ; 0x418dff-0x418e05
```
