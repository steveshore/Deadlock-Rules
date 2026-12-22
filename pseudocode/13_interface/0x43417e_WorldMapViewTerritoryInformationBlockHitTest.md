# 0x43417e WorldMapViewTerritoryInformationBlockHitTest
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43417e |
| Name | WorldMapViewTerritoryInformationBlockHitTest |
| Range | 0x43417e-0x434387 521 sha256:93490ee1ad71c839a8523ed20809efd4d146a4ac2af4ecc73efec095e2e34b6e |
| System | 13 |
| File | 13_interface/0x43417e_WorldMapViewTerritoryInformationBlockHitTest.md |
| Status | written |
| Build order | 2 |
| Tracker | 1108 |
| Rules | UI U4.4 + F37.13; F37.7 |
| Arguments | stdcall ret 0xc; column:i32@[ebp+8] (world map column of the cell under the point); row:i32@[ebp+0xc] (world map row of that cell); any_owner:i32@[ebp+0x10] (0 = only the local player's territories and units count; not 0 = any owner) |
| Returns | i32@eax -1 when nothing is hit; the territory number (slot 10, the settlement); 0xF000 + stockpile slot 0 to 9 (stockpile display on); or a unit's number (unit word + 0, read unsigned, 0x2000 or more, F12.3) |
| Reads | 0x4ee5a0:i16 world cell + 2 territory number (cells 0x4ee59e, 10 bytes each, block (x, y) at + 400 x y + 10 x x); 0x4f241e:territory records, 0x6ce bytes each, territory n at 0x4f241e + 0x6ce x n (the address is used as a number); territory + 0x1a (i16 territory number), + 0x20 (i8 owner), + 0x30 (u16 population, tested against 0), + 0x75 (i8 name cell: index in the cell list), + 0x80 (ptr cell list, 4 bytes per entry); cell + 0 (i8 column), + 1 (i8 row); unit + 0 (u16 unit number), + 8 (i8 owner); 0x47a724:u32 last hit slot of the world map hit test; 0x478014:i32 current territory number; 0x47a720:u32 unit position counter of the world map hit test; 0x47fa98:u32 stockpile display switch (0 units mode); 0x4dd920:u32 local player number |
| Writes | 0x47a720:u32 unit position counter of the world map hit test (set to 0 when the slot differs from 0x47a724 or the cell's territory differs from the current territory 0x478014); 0x47a724:u32 last hit slot of the world map hit test (written together with the reset) |
| Random | none |
| Calls | 0x434158 WorldMapViewStockpileSlotHasStock; 0x430e4c UnitOfCategoryLocalPlayerSeesInTerritoryAtPosition |
| Called by | 0x425b7d MapAreaPointerRightButtonDown; 0x434bed WorldMapViewPointerLeftButtonDown; 0x434fc5 WorldMapViewPointerDoubleClick |
| Data | none |
| Tests |  |

## What it does

Finds what a world map cell hits on its territory's 4 x 3 info block: the cell's territory (world cell + 2) and the cell's offset from the territory's name cell (cell list entry + 0x75) give slot = column + 4 x row, 0 to 11, and a cell outside the block gives -1. With the stockpile display on, slots 0 to 8 and 11 (as slot 9) give 0xF000 + slot when that stock is not 0 (0x434158); with it off, slots 0 to 3 give the n-th unit of category slot of other colonies and slots 4 to 7 of the territory's owner (0x430e4c, n = 0x47a720, reset to 0 whenever the slot differs from the last call's or the territory is not the current one); slot 10 gives the territory number when its population is not 0, in both modes; slot 9 always gives -1; with any_owner 0 a territory or unit not the local player's gives -1.

## How it is used

The press 0x434bed and the double-click 0x434fc5 pass any_owner 0, the right-click help 0x425b7d passes 1. The Shift press on the selected unit 0x434b45 adds 1 to the counter 0x47a720 (0x434b9c), so the next call on the same slot of the current territory gives the next unit of that category.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi        ; 0x43417e-0x434183
i32 row = argument 2     # world map row of the cell under the point ; 0x434184
i32 column = argument 1     # world map column of that cell     ; 0x434187
i32 territory_number = sx16(i16[0x4ee5a0 + row * 400 + column * 10])     # world cell + 2 territory number: column * 5 (lea), row * 0x32 (imul, signed, lower 32 bits kept) then * 8 (lea), the word at + column * 5 * 2 ; 0x43418a-0x434197
ptr territory = 0x4f241e + territory_number * 0x6ce     # the cell's territory record; imul signed, lower 32 bits kept ; 0x43419b-0x4341a1
i32 block_column = column - sx8(i8[u32[territory + 0x80 + sx8(i8[territory + 0x75]) * 4] + 0])     # offset from the name cell (cell list entry + 0x75), its column byte ; 0x4341a7-0x4341b5
i32 block_row = row - sx8(i8[u32[territory + 0x80 + sx8(i8[territory + 0x75]) * 4] + 1])     # the same entry read again, its row byte ; 0x4341b7-0x4341c6
if block_column < 0 (signed), return -1     # left of the 4 x 3 info block; jumps to 0x43437d ; 0x4341c8-0x4341ca
if block_column >= 4 (signed), return -1     # right of the block   ; 0x4341d0-0x4341d3
if block_row < 0 (signed), return -1     # above the block           ; 0x4341d9-0x4341db
if block_row >= 3 (signed), return -1     # below the block          ; 0x4341e1-0x4341e4
u32 slot = block_column + block_row * 4     # 0 to 11            ; 0x4341ea
if slot != u32[0x47a724] last_hit_slot or sx16(i16[territory + 0x1a]) != u32[0x478014] current_territory_number     # territory + 0x1a number; this routine never writes 0x478014 ; 0x4341ed-0x4341ff
    u32[0x47a720] unit_position_counter = 0                      ; 0x434201-0x434203
    u32[0x47a724] last_hit_slot = slot                           ; 0x434208
end
switch slot (table 0x434220)     # cases in the order of their code below; a slot above 11 (unsigned) would go to 0x43437d, and none occurs ; 0x43420e-0x434219
# table 0x434220, 48 bytes (jump)
case 0, 1, 2, 3: if u32[0x47fa98] stockpile_display_switch != 0     # top row ; 0x434250-0x434257
        if sx8(i8[territory + 0x20]) != u32[0x4dd920] local_player and argument 3 == 0, return -1     # territory + 0x20 owner; jumps to 0x43437d ; 0x434259-0x434269
        if WorldMapViewStockpileSlotHasStock 0x434158(territory, slot) == 0, return -1     # that stock is 0 ; 0x43426f-0x434278
        return slot | 0xf000     # a stockpile hit; jumps to the frame exit ; 0x43427e-0x434285
    else
        ptr unit = UnitOfCategoryLocalPlayerSeesInTerritoryAtPosition 0x430e4c(territory, slot, u32[0x47a720] unit_position_counter, 1)     # category slot, other colonies' units, the n-th such unit ; 0x43428a-0x434299
        if unit == 0, return -1                                  ; 0x43429b-0x43429d
        if sx8(i8[unit + 8]) != u32[0x4dd920] local_player and argument 3 == 0, return -1     # unit + 8 owner ; 0x4342a3-0x4342b3
        return zx16(u16[unit + 0])     # the unit number; jumps to the frame exit ; 0x4342b9-0x4342bc
    end
case 4, 5, 6, 7: if u32[0x47fa98] stockpile_display_switch != 0     # middle row ; 0x4342c1-0x4342c8
        if sx8(i8[territory + 0x20]) != u32[0x4dd920] local_player and argument 3 == 0, return -1 ; 0x4342ca-0x4342da
        if WorldMapViewStockpileSlotHasStock 0x434158(territory, slot) == 0, return -1 ; 0x4342e0-0x4342e9
        return slot | 0xf000                                     ; 0x4342ef-0x4342f6
    else
        ptr unit = UnitOfCategoryLocalPlayerSeesInTerritoryAtPosition 0x430e4c(territory, slot - 4, u32[0x47a720] unit_position_counter, 0)     # category slot - 4, the territory owner's units ; 0x4342fb-0x43430d
        if unit == 0, return -1                                  ; 0x43430f-0x434311
        if sx8(i8[unit + 8]) != u32[0x4dd920] local_player and argument 3 == 0, return -1 ; 0x434313-0x434323
        return zx16(u16[unit + 0])                               ; 0x434325-0x434328
    end
case 8, 11: if slot == 11, slot = 9     # the bottom row's last cell stands for stockpile slot 9; the jump table sends 11 here and 8 past it ; 0x43432a
    if u32[0x47fa98] stockpile_display_switch == 0, return -1     # stockpiles mode only ; 0x43432f-0x434336
    if sx8(i8[territory + 0x20]) != u32[0x4dd920] local_player and argument 3 == 0, return -1 ; 0x434338-0x434348
    if WorldMapViewStockpileSlotHasStock 0x434158(territory, slot) == 0, return -1 ; 0x43434a-0x434353
    return slot | 0xf000                                         ; 0x434355-0x43435c
case 10: if sx8(i8[territory + 0x20]) != u32[0x4dd920] local_player and argument 3 == 0, return -1     # the settlement, in both modes ; 0x43435e-0x43436e
    if u16[territory + 0x30] == 0, return -1     # population 0   ; 0x434370-0x434375
    return sx16(i16[territory + 0x1a])     # the territory number; jumps to the frame exit ; 0x434377-0x43437b
case 9: return -1     # the table sends slot 9 straight here; every "return -1" above jumps here too (or eax, -1) ; 0x43437d
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 0xc                  ; 0x434380-0x434384
```
