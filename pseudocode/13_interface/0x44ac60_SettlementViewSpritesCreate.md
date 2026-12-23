# 0x44ac60 SettlementViewSpritesCreate
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44ac60 |
| Name | SettlementViewSpritesCreate |
| Range | 0x44ac60-0x44aea1 577 sha256:408738618ba6ec3a0f3176c5dd467255b7fd9dfd3c8c2b637bd7a183897f9411 |
| System | 13 |
| File | 13_interface/0x44ac60_SettlementViewSpritesCreate.md |
| Status | written |
| Build order | 7 |
| Tracker | 1647 |
| Rules | P5; P11 |
| Arguments | cdecl, no arguments read |
| Returns | none |
| Reads | 0x577f7c:ptr territory of the settlement view; 0x4dd920:i32 local player; territory+0x66+player:i8 seen level per player (4: own_view); territory+0x36:i8 unhappy colonists stored at end-of-turn step 7 (below seen level 4); territory+0x30:u16 population (colonists); territory+0x1a:u16 territory number; 0x480b54:i32 settlement drawing order (36 entries: square index at each place); 0x480a80:i32 place of each square in the settlement view's drawing order (36 entries); square record = territory+0x140+32 x square: +0x10:u8 road links, +0x14:ptr building (anchor square), +0x19:u8 remembered race, +0x1a:u8 remembered type, +0x1b:i8 remembered labor, +0x1d:u8 remembered workers; 0x480b10:u32 Show Flat Buildings option; 0x4979a8:i16 building table value +4 picture group (40-byte records from 0x4979a4); 0x4979ab:u8 building table byte 7 family; 0x4979ad:i8 building table byte 9 size (2 = 2 x 2 squares); building+0x2:u8 flags (bit 0x4 switched on); building+0x4:i8 type; building+0x5:i8 family; building+0x6:i8 race; building+0x14:u16 labor left |
| Writes | 0x57e4b0:u32 road traffic mover count (0, then +1 per mover through 0x451f0a); a building record on the stack (local, 0x134 bytes: +0x2 flags 2, +0x4 type, +0x5 family, +0x6 race, +0x8 territory number, +0x14 labor, +0x18 workers) below seen level 4; the moving-sprite list through 0x4216fb, 0x421790, 0x4213ef, 0x44ab43, 0x451f0a, 0x451fcb and 0x421ac3 |
| Random | none |
| Calls | 0x4216fb SpriteListFreeAllAndSlotsReset; 0x440114 HappyAndUnhappyColonistIcons; 0x449b13 SettlementViewSquareToWindowPoint; 0x449ed5 ConstructionSitePictureGroup; 0x421790 SpriteCreateFromGroup; 0x4213ef SpriteDepthSetAndMoveInList; 0x44ab43 SettlementViewBuildingColonistFiguresPlace; 0x451f0a SettlementRoadTrafficMoverAdd; 0x451fcb SettlementRoadTrafficMoversStep; 0x421ac3 SpriteScriptsAndMovesStep |
| Called by | 0x425168 MapAreaRedraw; 0x44aea1 FlatBuildingsToggle; 0x44af56; 0x44b0d5 SettlementViewSetUpAtWorldCell; 0x457318 BuildingProductionDialogCommand |
| Data | buildings.csv |
| Tests |  |

## What it does

Remakes the settlement view's moving sprites (P5, P11, W4, UI U5.4): empties the sprite list and the road traffic, then for each of the 36 squares in drawing order makes the building's animation sprite (only when Show Flat Buildings is off and the building is switched on; group from 0x449ed5 for a construction site, else picture group + race; depth 100 x place + 76, 100 more for a 2 x 2 building) and its colonist figures (0x44ab43, depth + 99; a Housing-family building also takes the territory's unhappy colonists still left), and at seen level 4 a road traffic mover on each square with road links when the territory has colonists. At seen level 4 the buildings are the live records and the unhappy count comes from 0x440114; below it each square's remembered copy is made into a building record on the stack (never switched on, x 100 to the left for a 2 x 2 building) and the unhappy count is territory +0x36; last the movers take one step (seen level 4 only) and every sprite one animation step.

## How it is used

Called before the settlement view is drawn (0x44a66f): by the map-area redraw 0x425168 in the settlement view (0x4251ab), by the view's opening 0x44b0d5 (0x44b307), by the Show Flat Buildings key 0x44aea1 in the settlement view (0x44aeb4, followed by 0x425168, which runs it a second time), by 0x44af56 (no caller found) and by OK of a building's orders box 0x457318 when its territory is the shown one. Draw order: no draw of its own; for each mover added, in drawing order, 0x451eb0 draws its speed (0x451ee5) and then 0x451d7e its first way (0x451dea) (none when 32 movers exist or no sprite slot is free); 0x451fcb then draws nothing here, as every new mover's countdown starts at 8 to 15; last 0x421ac3(1) draws once for each random 16-bit value the sprites' scripts reach (0x421d17), in list order; 0x440114, 0x449b13, 0x449ed5, 0x421790, 0x4213ef, 0x44ab43 and 0x4216fb draw none.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x134; push ebx; push esi; push edi ; 0x44ac60-0x44ac6b
ptr territory = u32[0x577f7c]     # territory of the settlement view ; 0x44ac6c-0x44ac74
u32 own_view = (sx8(i8[territory + u32[0x4dd920] + 0x66]) == 4) & 1     # 0x4dd920 local player; its seen level of the territory is 4 ; 0x44ac77-0x44ac8b
SpriteListFreeAllAndSlotsReset 0x4216fb()                    ; 0x44ac8e
u32[0x57e4b0] = 0     # road traffic mover count             ; 0x44ac93-0x44ac95
if own_view != 0                                             ; 0x44ac9a-0x44ac9e
    # happy_count (local_0xc) is filled but never read
    HappyAndUnhappyColonistIcons 0x440114(territory, address of i32 happy_count, address of i32 unhappy_left) ; 0x44aca0-0x44acb0
else
    i32 unhappy_left = sx8(i8[territory + 0x36])     # unhappy colonists stored at end-of-turn step 7 ; 0x44acb2-0x44acb9
i32 place = 0                                                ; 0x44acbc-0x44acbe
while place < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x44ae7e-0x44ae82
    i32 square = i32[0x480b54 + place * 4]     # settlement drawing order ; 0x44acc1-0x44acc4
    ptr square_record = territory + 0x140 + (square << 5)     # 32-byte square records ; 0x44accb-0x44acd3
    i32 depth_base = i32[0x480a80 + square * 4] * 100     # place of the square in the drawing order; signed, lower 32 bits kept ; 0x44acd9-0x44ace1
    ptr building = u32[square_record + 0x14]     # building held by this (anchor) square ; 0x44ace4
    # column = square mod 6 (signed remainder), row = square / 6 (signed, rounds toward zero)
    SettlementViewSquareToWindowPoint 0x449b13(square mod 6, square / 6, address of i32 x, address of i32 y) ; 0x44ace7-0x44ad05
    if own_view == 0                                         ; 0x44ad0a-0x44ad0e
        if u8[square_record + 0x1a] != 0     # remembered building type ; 0x44ad10-0x44ad14
            # a building record made on the stack from the square's remembered copy (seen_building: local_0x134); its other bytes are not set
            u16[address of seen_building + 0x2] = 2     # flags: materials in only, never switched on (bit 0x4) ; 0x44ad16
            u8[address of seen_building + 0x4] = u8[square_record + 0x1a]     # type ; 0x44ad1f-0x44ad22
            u8[address of seen_building + 0x5] = u8[0x4979ab + sx8(i8[address of seen_building + 0x4]) * 40]     # building table byte 7 family ; 0x44ad28-0x44ad39
            u8[address of seen_building + 0x6] = u8[square_record + 0x19]     # remembered race ; 0x44ad3f-0x44ad42
            u16[address of seen_building + 0x8] = u16[territory + 0x1a]     # territory number ; 0x44ad48-0x44ad4f
            u16[address of seen_building + 0x14] = trunc16(sx8(i8[square_record + 0x1b]))     # remembered labor (low byte of labor left) ; 0x44ad56-0x44ad5a
            u8[address of seen_building + 0x18] = u8[square_record + 0x1d]     # remembered workers ; 0x44ad61-0x44ad64
            building = address of seen_building              ; 0x44ad6a
            if sx8(i8[0x4979ad + sx8(i8[building + 0x4]) * 40]) == 2     # building table byte 9 size: 2 x 2 ; 0x44ad70-0x44ad82
                x = x - 100                                  ; 0x44ad84-0x44ad88
        else
            building = 0                                     ; 0x44ad8a
    if building != 0 and u8[building + 0x4] != 0     # a building with a type ; 0x44ad8c-0x44ad98
        if sx8(i8[0x4979ad + sx8(i8[building + 0x4]) * 40]) == 2     # 2 x 2 building ; 0x44ad9e-0x44adb0
            depth_base = depth_base + 100                    ; 0x44adb2
        if u32[0x480b10] == 0 and (u8[building + 0x2] & 4) != 0     # Show Flat Buildings off and the building switched on ; 0x44adb6-0x44adc3
            if u16[building + 0x14] != 0     # labor left: a construction site ; 0x44adc5-0x44adca
                i32 group = ConstructionSitePictureGroup 0x449ed5(building) ; 0x44adcc-0x44add2
            else
                group = sx16(i16[0x4979a8 + sx8(i8[building + 0x4]) * 40]) + sx8(i8[building + 0x6])     # building table 16-bit value +4 picture group + race ; 0x44add4-0x44ade7
            ptr sprite = SpriteCreateFromGroup 0x421790(group, x + 50, y + 50, 0) ; 0x44ade9-0x44adfa
            if sprite != 0                                   ; 0x44adff-0x44ae01
                SpriteDepthSetAndMoveInList 0x4213ef(sprite, depth_base + 76) ; 0x44ae03-0x44ae0b
        if unhappy_left != 0 and sx8(i8[building + 0x5]) == 13     # a Housing-family building takes unhappy colonists ; 0x44ae10-0x44ae1d
            unhappy_left = unhappy_left - SettlementViewBuildingColonistFiguresPlace 0x44ab43(building, depth_base + 99, x + 50, y + 46, unhappy_left) ; 0x44ae1f-0x44ae40
        else
            SettlementViewBuildingColonistFiguresPlace 0x44ab43(building, depth_base + 99, x + 50, y + 46, 0) ; 0x44ae42-0x44ae5a
    if u8[square_record + 0x10] != 0 and own_view != 0 and u16[territory + 0x30] != 0     # road links, seen level 4, colonists ; 0x44ae5f-0x44ae73
        SettlementRoadTrafficMoverAdd 0x451f0a(square)       ; 0x44ae75-0x44ae76
    place = place + 1                                        ; 0x44ae7b
if own_view != 0                                             ; 0x44ae88-0x44ae8c
    SettlementRoadTrafficMoversStep 0x451fcb()               ; 0x44ae8e
SpriteScriptsAndMovesStep 0x421ac3(1)                        ; 0x44ae93-0x44ae95
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret  ; 0x44ae9a-0x44aea0
```
